"""Local recordings: one optional hardware H.264 encoder alongside the live MJPEG."""
import logging
import os
import re
import secrets
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

from flask import abort, redirect, render_template_string, send_from_directory
from pilens_ui import RECORDINGS_TEMPLATE
from pilens_timeline import parse_day, ranges

NAME = re.compile(r"\d{8}-\d{6}-[a-f0-9]{8}(?:-motion)?\.mp4", re.ASCII)
RESERVE = 512 * 1024 * 1024


def start_h264(camera, profile, path):
    from picamera2.encoders import H264Encoder, Quality
    from picamera2.outputs import FileOutput

    encoder = H264Encoder(bitrate=5_000_000, repeat=True, iperiod=profile.fps,
                          framerate=profile.fps, enable_sps_framerate=True)
    camera.start_encoder(encoder, FileOutput(str(path)), name="main")
    return lambda: camera.stop_encoder(encoder)


def mux(raw, partial, fps):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                    "-fflags", "+genpts", "-r", str(fps), "-f", "h264", "-i", str(raw),
                    "-map", "0:v:0", "-c:v", "copy", "-movflags", "+faststart",
                    "-f", "mp4", str(partial)], check=True, timeout=180)


class Recorder:
    def __init__(self, directory, fps, capture=None, max_seconds=1800, reserve=RESERVE,
                 muxer=mux, supported=None):
        self.directory = Path(directory).absolute()
        self.fps = fps
        self.capture = capture
        self.max_seconds = max_seconds
        self.reserve = reserve
        self.muxer = muxer
        self.supported = supported or (lambda: shutil.which("ffmpeg") is not None)
        self.lock = threading.RLock()
        self.state = "idle"
        self.message = ""
        self.started = None
        self.source = None
        self.stop_event = None
        self.revision = secrets.token_hex(6)

    def _directory(self):
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        if self.directory.is_symlink() or not self.directory.is_dir():
            raise OSError("Invalid recordings directory")

    def current(self):
        with self.lock:
            return self.state, self.message, int(time.monotonic() - self.started) if self.started else 0

    def activity(self):
        with self.lock:
            return self.state, self.source

    def start(self, source="manual"):
        if source not in {"manual", "motion"}:
            raise ValueError("Unknown recording source")
        with self.lock:
            if self.state != "idle":
                return "已有录制任务正在进行"
            if self.capture is None or not self.supported():
                return "录制不可用：请检查摄像头和 FFmpeg"
            try:
                self._directory()
                if shutil.disk_usage(self.directory).free < self.reserve + 32 * 1024 * 1024:
                    return "设备剩余空间不足，无法开始录制"
            except OSError:
                return "无法写入设备上的录制目录"
            name = datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(4) + ("-motion" if source == "motion" else "")
            self.stop_event = threading.Event()
            self.source = source
            self.state, self.message, self.started = "starting", "", time.monotonic()
            threading.Thread(target=self._run, args=(name, self.stop_event), daemon=True,
                             name="pilens-recorder").start()
            return None

    def stop(self, source=None):
        with self.lock:
            if source is not None and source != self.source:
                return
            if self.state in {"starting", "recording"}:
                self.state = "finalizing"
                self.stop_event.set()

    def _run(self, name, event):
        raw = self.directory / ("." + name + ".h264")
        partial = self.directory / ("." + name + ".mp4.partial")
        final = self.directory / (name + ".mp4")
        stop_capture = None
        reason = "录制已保存"
        try:
            # Create the device file with owner-only permissions, never in web static files.
            fd = os.open(raw, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
            stop_capture = self.capture(raw)
            with self.lock:
                if not event.is_set():
                    self.state = "recording"
            while not event.wait(0.5):
                size = raw.stat().st_size
                if time.monotonic() - self.started >= self.max_seconds:
                    reason = "已达到单段时长上限，录制已保存"
                    break
                if shutil.disk_usage(self.directory).free <= self.reserve + size + 32 * 1024 * 1024:
                    reason = "为保留设备空间，已停止并保存录制"
                    break
            with self.lock:
                self.state = "finalizing"
            finish, stop_capture = stop_capture, None
            finish()
            if raw.stat().st_size == 0:
                reason = "没有收到视频帧，未生成录制"
            else:
                fd = os.open(partial, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                os.close(fd)
                self.muxer(raw, partial, self.fps)
                if partial.stat().st_size <= 0:
                    raise OSError("Empty MP4")
                os.replace(partial, final)
                self.bump_revision()
                raw.unlink()
        except Exception:
            logging.getLogger(__name__).exception("PiLens recording failed")
            reason = "录制未能完成。请检查设备日志"
            if stop_capture:
                try:
                    stop_capture()
                except Exception:
                    logging.getLogger(__name__).exception("Stopping PiLens recording failed")
        finally:
            try:
                partial.unlink(missing_ok=True)
                if raw.exists() and raw.stat().st_size == 0:
                    raw.unlink()
            except OSError:
                logging.getLogger(__name__).warning("Could not clean temporary recording")
            with self.lock:
                self.state, self.message, self.started, self.source = "idle", reason, None, None

    def bump_revision(self):
        with self.lock:
            self.revision = secrets.token_hex(6)

    def files(self):
        try:
            self._directory()
            entries = []
            for path in self.directory.iterdir():
                if NAME.fullmatch(path.name) and not path.is_symlink() and path.is_file():
                    try:
                        info = path.stat()
                    except FileNotFoundError:
                        continue
                    try:
                        recorded_at = datetime.strptime(path.name[:15], "%Y%m%d-%H%M%S")
                    except ValueError:
                        recorded_at = datetime.fromtimestamp(info.st_mtime)
                    size = f"{info.st_size / 1024:.0f} KB" if info.st_size < 1048576 else f"{info.st_size / 1048576:.1f} MB"
                    entries.append((path.name, recorded_at.strftime("%Y-%m-%d %H:%M:%S"), size))
            return sorted(entries, reverse=True), round(shutil.disk_usage(self.directory).free / 1073741824, 1)
        except OSError:
            return [], None

    def file(self, name):
        if not NAME.fullmatch(name):
            return None
        path = self.directory / name
        if self.directory.is_symlink() or path.is_symlink() or not path.is_file():
            return None
        return path


def add_recording_routes(app, recorder, logged_in, csrf):
    from flask import flash, request, session, url_for

    def guard():
        if not logged_in():
            return False
        if request.method == "POST" and not csrf():
            abort(403)
        return True

    @app.get("/recordings")
    def recordings():
        if not guard():
            return redirect("/login")
        revision = recorder.revision
        entries, free = recorder.files()
        page = max(1, min(request.args.get("page", 1, type=int), (len(entries)+29)//30))
        prev = page > 1
        more = page * 30 < len(entries)
        rows = entries[(page-1)*30:page*30]
        chosen = request.args.get("clip")
        selected = next((entry for entry in rows if entry[0] == chosen), rows[0] if rows else None)
        return render_template_string(RECORDINGS_TEMPLATE, entries=rows, selected=selected, count=len(entries),
                                      active="clips", revision=revision, timeline_day=selected[1][:10] if selected else datetime.now().date().isoformat(), embed=request.args.get("embed")=="1", free=free, page=page, prev=prev, more=more,
                                      csrf_token=session["csrf_token"])

    @app.get("/api/recordings/library")
    def recording_library():
        if not logged_in():
            abort(401)
        revision = recorder.revision
        if request.args.get("rev") == revision:
            return "", 304
        entries, free = recorder.files()
        page = max(1, min(request.args.get("page", 1, type=int), (len(entries)+29)//30))
        selected = request.args.get("selected")
        return {"entries": entries[(page-1)*30:page*30], "revision":revision, "page":page,
                "count":len(entries), "free":free, "prev":page>1, "more":page*30<len(entries),
                "selected_exists":bool(selected and recorder.file(selected))}

    @app.get("/api/recordings/timeline")
    def recording_timeline():
        if not logged_in():
            abort(401)
        try:
            day = parse_day(request.args.get("day"))
        except ValueError:
            return {"error": "日期无效"}, 400
        revision = recorder.revision
        if request.args.get("rev") == revision:
            return "", 304
        return {"day":day.isoformat(), "revision":revision, "clips":ranges(recorder, day)}

    @app.get("/api/recordings/status")
    def recording_status():
        if not logged_in():
            abort(401)
        state, message, elapsed = recorder.current()
        return {"state": state, "message": message, "elapsed": elapsed}

    @app.post("/recordings/start")
    def recording_start():
        if not guard():
            abort(401)
        error = recorder.start()
        if request.accept_mimetypes.best == "application/json":
            if error:
                return {"error": error}, 409
            return recording_status(), 202
        if error:
            flash(error)
        return redirect(url_for("recordings"), 303)

    @app.post("/recordings/stop")
    def recording_stop():
        if not guard():
            abort(401)
        recorder.stop()
        if request.accept_mimetypes.best == "application/json":
            return recording_status(), 202
        return redirect(url_for("recordings"), 303)

    @app.get("/recordings/media/<name>")
    def recording_media(name):
        if not guard():
            abort(401)
        if recorder.file(name) is None:
            abort(404)
        return send_from_directory(recorder.directory, name, mimetype="video/mp4", conditional=True,
                                   as_attachment=request.args.get("download") == "1")

    @app.post("/recordings/delete/<name>")
    def recording_delete(name):
        if not guard():
            abort(401)
        path = recorder.file(name)
        if path is None:
            abort(404)
        try:
            path.unlink()
        except FileNotFoundError:
            abort(404)
        except OSError:
            if request.accept_mimetypes.best == "application/json":
                return {"error":"删除失败"}, 500
            flash("删除失败，请检查设备权限")
        else:
            recorder.bump_revision()
            if request.accept_mimetypes.best == "application/json":
                return {"ok":True}
            flash("已删除这段录制")
        return redirect(url_for("recordings", embed=1 if request.args.get("embed")=="1" else None), 303)
