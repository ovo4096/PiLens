"""Sample existing live JPEGs. No second camera stream or always-on encoder."""
import io
import logging
import os
import tempfile
import threading
import time
from statistics import median

SIZE = (64, 48)
PIXELS = SIZE[0] * SIZE[1]
MIN_AREA = 0.16
TAIL = 12.0
COOLDOWN = 8.0


def decode(jpeg):
    from PIL import Image
    with Image.open(io.BytesIO(jpeg), formats=("JPEG",)) as frame:
        if frame.width * frame.height > 13_000_000:
            raise ValueError("JPEG exceeds the camera profile")
        frame.draft("L", SIZE)
        return frame.convert("L").resize(SIZE, Image.Resampling.BOX).tobytes()


def changed(before, after):
    if len(before) != PIXELS or len(after) != PIXELS:
        raise ValueError("Unexpected motion sample size")
    deltas = [b - a for a, b in zip(before, after)]
    offset = median(deltas)
    return sum(abs(d - offset) >= 22 for d in deltas) >= PIXELS * MIN_AREA


class MotionWatch:
    def __init__(self, hub, recorder, sampler=decode, clock=time.monotonic, state_path=None):
        self.hub = hub
        self.recorder = recorder
        self.sampler = sampler
        self.clock = clock
        self.state_path = state_path
        self.lock = threading.Lock()
        self.enabled = False
        self.available = True
        self.message = ""
        self._wake = threading.Event()
        self._reset()

    def _reset(self):
        self.reference = self.previous = None
        self.seq = self.hits = 0
        self.last_change = self.resume = 0
        self.owned = False

    def set_enabled(self, enabled):
        with self.lock:
            if enabled and (not self.available or self.recorder.capture is None or not self.recorder.supported()):
                return "安防录制不可用，请检查摄像头、FFmpeg 和 Pillow"
            if self.enabled != enabled:
                if self.state_path is not None:
                    try:
                        self._save_setting(enabled)
                    except OSError:
                        logging.getLogger(__name__).exception("Could not save motion preference")
                        return "无法保存看家设置，请检查设备存储"
                if not enabled:
                    self.recorder.stop(source="motion")
                self.enabled = enabled
                self._reset()
                self.message = ""
                if enabled:
                    self._wake.set()
                else:
                    self._wake.clear()
            return None

    def _save_setting(self, enabled):
        self.recorder._directory()
        with tempfile.NamedTemporaryFile(dir=self.state_path.parent, prefix=".motion-", delete=False) as f:
            name = f.name
            try:
                f.write(b"1\n" if enabled else b"0\n")
                f.flush()
                os.fsync(f.fileno())
                os.replace(name, self.state_path)
            finally:
                if os.path.exists(name):
                    os.unlink(name)

    def status(self):
        with self.lock:
            state, source = self.recorder.activity()
            active = source == "motion" and state != "idle"
            return {"enabled": self.enabled, "recording": active,
                    "available": self.available, "message": self.message}

    def step(self, frame):
        with self.lock:
            if not self.enabled:
                return
            now = self.clock()
            state, source = self.recorder.activity()
            active = source == "motion" and state != "idle"
            if self.owned and not active:
                self.owned = False
                self.resume = now + COOLDOWN
                self.reference = self.previous = None
                self.hits = 0
            if not frame:
                self.reference = self.previous = None
                self.hits = 0
                self.message = "等待摄像头恢复"
                # A dead stream must not sustain an unattended recording indefinitely.
                if active and now - self.last_change >= TAIL:
                    self.recorder.stop(source="motion")
                return
            if frame.seq == self.seq:
                return
            self.seq = frame.seq
            try:
                sample = self.sampler(frame.jpeg)
                if len(sample) != PIXELS:
                    raise ValueError("Unexpected motion sample size")
            except Exception:
                if not self.message.startswith("无法分析"):
                    logging.getLogger(__name__).warning("Motion sample decode failed", exc_info=True)
                self.message = "无法分析画面，正在重试"
                self.reference = self.previous = None
                self.hits = 0
                if active and now - self.last_change >= TAIL:
                    self.recorder.stop(source="motion")
                return

            if active:
                if state in ("starting", "recording"):
                    if self.previous is None or changed(self.previous, sample):
                        self.last_change = now
                    elif now - self.last_change >= TAIL:
                        self.recorder.stop(source="motion")
                self.previous = sample
                return

            if state != "idle" or now < self.resume:
                self.reference = self.previous = sample
                self.hits = 0
                return

            if self.reference is None or not changed(self.reference, sample):
                self.reference = sample
                self.hits = 0
                self.message = ""
            else:
                self.hits += 1
                if self.hits >= 2:
                    self.message = self.recorder.start(source="motion") or ""
                    if self.message:
                        self.resume = now + 30.0
                    else:
                        self.owned = True
                        self.last_change = now
                    self.reference = sample
                    self.hits = 0
            self.previous = sample

    def start(self):
        try:
            import PIL.Image  # Optional when running tests or preview without motion.
        except ImportError:
            self.available = False
            return
        if self.state_path is not None and not self.recorder.directory.is_symlink() and not self.state_path.is_symlink():
            try:
                with self.state_path.open("rb") as f:
                    self.enabled = f.read(3) == b"1\n"
            except FileNotFoundError:
                pass
            except OSError:
                logging.getLogger(__name__).exception("Could not read motion preference")
            if self.enabled:
                self._wake.set()

        def run():
            while True:
                self._wake.wait()
                self.step(self.hub.fresh())
                time.sleep(0.65)
        threading.Thread(target=run, daemon=True, name="pilens-motion").start()


def add_motion_routes(app, watch, logged_in, csrf):
    from flask import abort, request

    @app.get("/api/security")
    def motion_status():
        if not logged_in():
            abort(401)
        return watch.status()

    @app.post("/api/security")
    def motion_settings():
        if not logged_in():
            abort(401)
        if not csrf():
            abort(403)
        value = request.form.get("enabled")
        if value not in ("0", "1"):
            return {"error": "无效的开关状态"}, 400
        error = watch.set_enabled(value == "1")
        if error:
            return {"error": error}, 409
        return watch.status()
