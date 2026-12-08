import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from camera_stream import FrameHub, create_app
from pilens_motion import MotionWatch, PIXELS, TAIL
from pilens_recording import Recorder
import test_pilens_recording


class MotionRecorder:
    capture = object()
    supported = staticmethod(lambda: True)

    def __init__(self):
        self.state, self.source = "idle", None
        self.started = []

    def activity(self):
        return self.state, self.source

    def start(self, source="manual"):
        assert self.state == "idle"
        self.started.append(source)
        self.state, self.source = "recording", source

    def stop(self, source=None):
        if source is None or source == self.source:
            self.state, self.source = "idle", None


class MotionTests(unittest.TestCase):
    def setUp(self):
        self.rec = MotionRecorder()
        self.sequence = 0
        self.now = 0
        self.watch = MotionWatch(None, self.rec, sampler=lambda x: x, clock=lambda: self.now)
        self.normal = bytes([70])*PIXELS
        self.small = bytes([130])*20 + self.normal[20:]
        self.large = bytes([130])*960 + self.normal[960:]

    def tick(self, value, advance=1):
        self.now += advance
        self.sequence += 1
        self.watch.step(SimpleNamespace(seq=self.sequence, jpeg=value))

    def test_off_small_exposure_and_one_frame_flash_do_not_start(self):
        self.tick(self.normal)
        self.tick(self.large)
        self.tick(self.large)
        self.assertEqual(self.rec.started, [])
        self.watch.set_enabled(True)
        self.tick(self.normal)
        self.tick(self.small)
        self.tick(self.small)
        self.tick(bytes([110])*PIXELS)
        self.tick(bytes([115])*PIXELS)
        self.tick(self.large)
        self.tick(self.normal)
        self.assertEqual(self.rec.started, [])

    def test_burst_starts_once_and_quiet_stops_after_tail(self):
        self.watch.set_enabled(True)
        self.tick(self.normal)
        self.tick(self.large)
        self.assertEqual(self.rec.started, [])
        self.tick(self.large)
        self.assertEqual(self.rec.started, ["motion"])
        self.tick(self.large, TAIL-1)
        self.assertTrue(self.watch.status()["recording"])
        self.tick(self.large)
        self.assertFalse(self.watch.status()["recording"])
        self.tick(self.large)
        self.tick(self.normal)
        self.tick(self.normal)
        self.assertEqual(self.rec.started, ["motion"])

    def test_manual_not_stopped_and_bad_camera_ends_auto(self):
        self.watch.set_enabled(True)
        self.rec.start()
        self.tick(self.normal)
        self.tick(self.large)
        self.tick(self.large)
        self.watch.set_enabled(False)
        self.assertEqual(self.rec.activity(), ("recording", "manual"))
        self.rec.stop()
        self.watch.set_enabled(True)
        self.tick(self.normal)
        self.tick(self.large)
        self.tick(self.large)
        self.assertTrue(self.watch.status()["recording"])
        self.now += TAIL
        self.watch.step(None)
        self.assertFalse(self.watch.status()["recording"])

    def test_security_api_requires_login_and_csrf(self):
        app = create_app(hub=FrameHub(), password="synthetic", motion=self.watch)
        client = app.test_client()
        self.assertEqual(client.get("/api/security").status_code, 401)
        self.assertEqual(client.post("/api/security").status_code, 401)
        with client.session_transaction() as session:
            session.update(authorized=True,csrf_token="csrf-test")
        self.assertFalse(client.get("/api/security").json["enabled"])
        self.assertEqual(client.post("/api/security",data={"enabled":"1"}).status_code, 403)
        self.assertEqual(client.post("/api/security",data={"enabled":"true","csrf_token":"csrf-test"}).status_code, 400)
        self.assertTrue(client.post("/api/security",data={"enabled":"1","csrf_token":"csrf-test"}).json["enabled"])


class TimelineTests(unittest.TestCase):
    setUp = test_pilens_recording.RecordingTests.setUp
    sign_in = test_pilens_recording.RecordingTests.sign_in
    state = test_pilens_recording.RecordingTests.state
    def test_timed_file_and_overnight_tail(self):
        self.assertEqual(self.client.get("/api/recordings/timeline?day=2026-12-08").status_code, 401)
        token = self.sign_in()
        self.assertEqual(self.client.get("/api/recordings/timeline?day=not-a-day").status_code, 400)
        self.assertIsNone(self.rec.start(source="motion"))
        self.state("recording")
        self.rec.stop(source="manual")
        self.assertEqual(self.rec.current()[0], "recording")
        self.rec.stop(source="motion")
        self.state("idle")
        name = self.rec.files()[0][0][0]
        mp4=self.rec.file(name)
        self.assertTrue(name.endswith("-motion.mp4"))
        self.assertIn("安防录制", self.client.get("/recordings?embed=1").get_data(as_text=True))
        # Extend the fixture's movie header by one second to check a cross-midnight clip.
        fixture=mp4.with_name("20261208-235959-deadbeef-motion.mp4")
        data=bytearray(mp4.read_bytes())
        i=data.index(b"mvhd")+4
        self.assertEqual(data[i],0)
        scale=int.from_bytes(data[i+12:i+16],"big")
        data[i+16:i+20]=(scale*2).to_bytes(4,"big")
        fixture.write_bytes(data)
        d=self.client.get("/api/recordings/timeline?day=2026-12-08").json
        self.assertIn({"name":fixture.name,"date":"2026-12-08 23:59:59","size":f"{fixture.stat().st_size / 1024:.0f} KB","kind":"motion","start":86399.0,"end":86400},d["clips"])
        self.assertEqual(self.client.get("/api/recordings/timeline?day=2026-12-08&rev="+d["revision"]).status_code,304)
        next_day=self.client.get("/api/recordings/timeline?day=2026-12-09").json
        self.assertIn((-1.0,1),[(c["start"],c["end"]) for c in next_day["clips"]])
        with self.client.get("/recordings/media/"+fixture.name) as response:
            self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.post("/recordings/delete/"+fixture.name,data=token).status_code,303)
        self.assertFalse(self.client.get("/api/recordings/timeline?day=2026-12-08").json["clips"])


