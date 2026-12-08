"""PiLens: one hardware encoder, a latest-frame buffer, and a browser UI."""
import hmac
import io
import logging
import os
import secrets
import threading
import time
from collections import deque
from dataclasses import dataclass
from datetime import timedelta
from logging.handlers import RotatingFileHandler

from flask import Flask, Response, jsonify, redirect, render_template_string, request, session

from pilens_ui import DASHBOARD_TEMPLATE, LOGIN_TEMPLATE
from pilens_recording import Recorder, add_recording_routes, start_h264
from pilens_wifi import WifiSetup, add_wifi_routes
from pilens_motion import MotionWatch, add_motion_routes


@dataclass(frozen=True)
class Profile:
    width: int
    height: int
    fps: int
    bitrate: int


# IMX219 2x2 binned 4:3 sensor mode, with no field-of-view crop.
PROFILES = {
    "low-latency": Profile(1280, 960, 30, 16_000_000),
    "balanced": Profile(1640, 1232, 25, 24_000_000),
    "detail": Profile(1640, 1232, 20, 32_000_000),
}
MAX_FRAME_AGE_S = 2.0


@dataclass(frozen=True)
class Frame:
    seq: int
    at: float
    jpeg: bytes


class FrameHub(io.BufferedIOBase):
    def __init__(self, clock=time.monotonic, max_viewers=8):
        self.clock = clock
        self.condition = threading.Condition()
        self.latest = None
        self.history = deque(maxlen=121)
        self.seq = 0
        self.viewers = 0
        self.max_viewers = max_viewers
        self.camera_error = False

    def writable(self):
        return True

    def write(self, buf):
        jpeg = bytes(buf)
        # The hardware encoder sends complete MJPEG frames through FileOutput.
        if len(jpeg) >= 4 and jpeg[:2] == b"\xff\xd8" and jpeg[-2:] == b"\xff\xd9":
            with self.condition:
                at = self.clock()
                self.seq += 1
                self.latest = Frame(self.seq, at, jpeg)
                self.history.append(at)
                self.camera_error = False
                self.condition.notify_all()
        return len(buf)

    def fresh(self):
        with self.condition:
            if self.latest and self.clock() - self.latest.at <= MAX_FRAME_AGE_S:
                return self.latest
            return None

    def next_after(self, seq):
        with self.condition:
            def ready():
                return self.camera_error or (
                    self.latest is not None and self.latest.seq > seq
                    and self.clock() - self.latest.at <= MAX_FRAME_AGE_S
                )

            self.condition.wait_for(ready, timeout=MAX_FRAME_AGE_S)
            if not ready() or self.camera_error:
                return None
            return self.latest

    def failed(self):
        with self.condition:
            self.camera_error = True
            self.condition.notify_all()

    def acquire_viewer(self):
        with self.condition:
            if self.viewers >= self.max_viewers:
                return False
            self.viewers += 1
            return True

    def release_viewer(self):
        with self.condition:
            self.viewers -= 1

    def status(self):
        with self.condition:
            age = self.clock() - self.latest.at if self.latest else None
            recent = [t for t in self.history if self.clock() - t <= 3.0]
            seconds = recent[-1] - recent[0] if len(recent) > 1 else 0
            return dict(
                ready=age is not None and age <= MAX_FRAME_AGE_S and not self.camera_error,
                frame_age_ms=round(age * 1000) if age is not None else None,
                measured_fps=round((len(recent) - 1) / seconds, 1) if seconds > 0 else None,
                viewers=self.viewers, jpeg_bytes=len(self.latest.jpeg) if self.latest else None,
                camera_error=self.camera_error,
            )


def setup_logging(app):
    path = os.environ.get("CAMERA_LOG", "camera_access.log")
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    app.logger.setLevel(logging.INFO)
    if path:
        try:
            handler = RotatingFileHandler(path, maxBytes=512_000, backupCount=3, encoding="utf-8")
        except OSError:
            app.logger.warning("无法打开访问日志；继续使用系统日志")
        else:
            handler.setFormatter(fmt)
            app.logger.addHandler(handler)


def create_app(hub=None, password=None, mode=None, recorder=None, wifi=None, motion=None):
    app = Flask(__name__)
    mode = mode or os.environ.get("CAMERA_MODE", "balanced")
    if mode not in PROFILES:
        raise ValueError("CAMERA_MODE must be low-latency, balanced or detail")
    profile = PROFILES[mode]
    hub = hub or FrameHub()
    password = os.environ.get("CAMERA_PASSWORD") if password is None else password
    if not password:
        raise ValueError("Set CAMERA_PASSWORD before starting PiLens")
    app.config.update(
        PILENS_WIFI_UI=wifi is not None,
        PILENS_RECORDING_UI=recorder is not None,
        SECRET_KEY=os.environ.get("CAMERA_SECRET") or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=8192,
        SESSION_COOKIE_NAME="pilens_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("CAMERA_COOKIE_SECURE") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(days=30),
        SESSION_REFRESH_EACH_REQUEST=False,
    )

    @app.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.endpoint == "recordings" and request.args.get("embed") == "1" and response.status_code == 200:
            response.headers["X-Frame-Options"] = "SAMEORIGIN"
            response.headers["Content-Security-Policy"] = "frame-ancestors 'self'"
        else:
            response.headers["X-Frame-Options"] = "DENY"
        if request.path == "/stream":
            response.headers["X-Accel-Buffering"] = "no"
        return response

    def logged_in():
        return session.get("authorized") is True

    def csrf():
        supplied = request.form.get("csrf_token", "")
        wanted = session.get("csrf_token")
        return bool(wanted and hmac.compare_digest(supplied.encode(), wanted.encode()))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if not csrf():
                return render_template_string(LOGIN_TEMPLATE, error="页面已过期，请刷新后重新登录。",
                                              csrf_token=session.get("csrf_token")), 403
            if hmac.compare_digest(request.form.get("password", "").encode(), password.encode()):
                session.clear()
                session.update(authorized=True, csrf_token=secrets.token_hex(24))
                session.permanent = True
                app.logger.info("%s 登录成功", request.remote_addr)
                return redirect("/", code=303)
            app.logger.warning("%s 登录失败", request.remote_addr)
            return render_template_string(LOGIN_TEMPLATE, error="密码不正确。",
                                          csrf_token=session["csrf_token"]), 401
        if logged_in():
            return redirect("/")
        session.setdefault("csrf_token", secrets.token_hex(24))
        return render_template_string(LOGIN_TEMPLATE, error=None, csrf_token=session["csrf_token"])

    @app.post("/logout")
    def logout():
        if not csrf():
            return Response("Forbidden", status=403)
        session.clear()
        return redirect("/login", code=303)

    @app.get("/")
    def index():
        if not logged_in():
            return redirect("/login")
        return render_template_string(DASHBOARD_TEMPLATE, csrf_token=session["csrf_token"], recording_enabled=recorder is not None, wifi_enabled=wifi is not None, motion_enabled=motion is not None)

    @app.get("/api/status")
    def status():
        if not logged_in():
            return jsonify(error="unauthorized"), 401
        return jsonify(mode=mode, width=profile.width, height=profile.height, fps=profile.fps, **hub.status())

    @app.get("/snapshot.jpg")
    def snapshot():
        if not logged_in():
            return Response("Unauthorized", status=401)
        frame = hub.fresh()
        if frame is None:
            return Response("Camera not ready", status=503)
        return Response(frame.jpeg, mimetype="image/jpeg", headers={"X-Frame-Sequence": str(frame.seq)})

    @app.get("/stream")
    def stream():
        if not logged_in():
            return Response("Unauthorized", status=401)
        first = hub.fresh()
        if first is None:
            return Response("Camera not ready", status=503)
        if not hub.acquire_viewer():
            return Response("Too many viewers", status=503, headers={"Retry-After": "3"})
        app.logger.info("%s 开始实时预览", request.remote_addr)

        def generate():
            frame = first
            while frame is not None:
                meta = (f"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: {len(frame.jpeg)}\r\n"
                        f"X-Frame-Sequence: {frame.seq}\r\n\r\n").encode("ascii")
                yield meta
                yield frame.jpeg
                yield b"\r\n"
                # Slow clients skip versions instead of accumulating an application queue.
                frame = hub.next_after(frame.seq)
        response = Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")
        response.call_on_close(hub.release_viewer)
        return response

    if recorder is not None:
        add_recording_routes(app, recorder, logged_in, csrf)
    if wifi is not None:
        add_wifi_routes(app, wifi, logged_in, csrf)
    if motion is not None:
        add_motion_routes(app, motion, logged_in, csrf)
    return app


def start_camera(hub, profile, log):
    try:
        from picamera2 import Picamera2
        from picamera2.encoders import MJPEGEncoder
        from picamera2.outputs import FileOutput

        camera = Picamera2()
        configuration = camera.create_video_configuration(
            main={"size": (profile.width, profile.height), "format": "YUV420"},
            sensor={"output_size": (1640, 1232), "bit_depth": 10},
            controls={"FrameRate": float(profile.fps), "NoiseReductionMode": 1,
                      "Sharpness": 1.6, "AwbEnable": True, "AeEnable": True,
                      "AeMeteringMode": 0, "Saturation": 1.1},
            buffer_count=3, queue=False,
        )
        camera.configure(configuration)
        camera.start_recording(MJPEGEncoder(bitrate=profile.bitrate), FileOutput(hub))
        log.info("相机启动：%sx%s @ %s fps，编码目标 %s Mbps",
                 profile.width, profile.height, profile.fps, profile.bitrate // 1_000_000)
        return camera
    except Exception:
        log.exception("摄像头启动失败")
        hub.failed()
        return None


if __name__ == "__main__":
    mode = os.environ.get("CAMERA_MODE", "balanced")
    hub = FrameHub()
    profile = PROFILES[mode]
    recorder = Recorder(os.environ.get("CAMERA_RECORDINGS_DIR", "recordings"), profile.fps)
    wifi = WifiSetup() if os.path.isfile("/usr/local/sbin/pilens-wifi") else None
    motion = MotionWatch(hub, recorder, state_path=recorder.directory / '.motion-mode')
    app = create_app(hub=hub, mode=mode, recorder=recorder, wifi=wifi, motion=motion)
    setup_logging(app)
    camera = start_camera(hub, PROFILES[mode], app.logger)
    if camera is None:
        raise SystemExit(1)
    recorder.capture = lambda path: start_h264(camera, profile, path)
    motion.start()
    app.run(host=os.environ.get("CAMERA_HOST", "0.0.0.0"),
            port=int(os.environ.get("CAMERA_PORT", "9000")),
            debug=False, use_reloader=False, threaded=True)
