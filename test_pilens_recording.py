import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

from camera_stream import FrameHub, create_app
from pilens_recording import Recorder


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        sample = self.root / "fixture.h264"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "lavfi",
                        "-i", "testsrc2=size=96x64:rate=25", "-t", "1", "-threads", "1",
                        "-c:v", "libx264", "-f", "h264", str(sample)], check=True)
        self.rec = Recorder(self.root / "records", 25,
                            capture=lambda path: (path.write_bytes(sample.read_bytes()), lambda: None)[1],
                            reserve=0)
        self.hub = FrameHub()
        self.hub.write(b"\xff\xd8test\xff\xd9")
        self.app = create_app(self.hub, password="fixture-test-password", recorder=self.rec)
        self.client = self.app.test_client()

    def sign_in(self):
        token = re.search(rb'name="csrf_token" value="([a-f0-9]+)"', self.client.get("/login").data)[1].decode()
        self.assertEqual(self.client.post("/login", data={"password": "fixture-test-password",
                                                        "csrf_token": token}).status_code, 303)
        with self.client.session_transaction() as s:
            return {"csrf_token": s["csrf_token"]}

    def state(self, expected):
        for _ in range(150):
            if self.rec.current()[0] == expected:
                return
            time.sleep(.02)
        self.fail(f"Expected {expected}; have {self.rec.current()}")

    def test_record_preview_download_and_delete(self):
        self.assertEqual(self.client.post("/recordings/start").status_code, 401)
        self.assertEqual(self.client.get("/api/recordings/status").status_code, 401)
        token = self.sign_in()
        empty = self.client.get("/api/recordings/library").json
        self.assertEqual(empty["count"], 0)
        self.assertEqual(self.client.get("/api/recordings/library?rev="+empty["revision"]).status_code, 304)
        self.assertIn("recControl", self.client.get("/").get_data(as_text=True))
        self.assertIn("还没有可回看的录像", self.client.get("/recordings").get_data(as_text=True))
        self.assertIn('id="recordingsDock"', self.client.get("/").get_data(as_text=True))
        self.assertEqual(self.client.get("/recordings").headers["X-Frame-Options"], "DENY")
        dock = self.client.get("/recordings?embed=1")
        self.assertEqual(dock.headers["X-Frame-Options"], "SAMEORIGIN")
        self.assertEqual(dock.headers["Content-Security-Policy"], "frame-ancestors 'self'")
        self.assertIn('class="mac-embed"', dock.get_data(as_text=True))
        self.assertEqual(self.client.post("/recordings/start").status_code, 403)
        self.assertEqual(self.client.post("/recordings/start", data=token).status_code, 303)
        self.state("recording")
        self.assertTrue(self.rec.start())
        self.assertEqual(self.client.get("/snapshot.jpg").status_code, 200)
        self.assertEqual(self.rec.files()[0], [])
        self.assertEqual(self.client.post("/recordings/stop", data=token).status_code, 303)
        self.state("idle")
        name = self.rec.files()[0][0][0]
        fresh = self.client.get("/api/recordings/library?rev="+empty["revision"]).json
        self.assertEqual(fresh["entries"][0][0], name)
        self.assertNotEqual(fresh["revision"], empty["revision"])
        self.assertTrue(self.client.get("/api/recordings/library?selected="+name).json["selected_exists"])
        dock = self.client.get("/recordings?embed=1").get_data(as_text=True)
        self.assertIn("data-file=", dock)
        path = self.rec.file(name)
        probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name",
                                         "-of", "default=nw=1:nk=1", str(path)], text=True)
        self.assertEqual(probe.strip(), "h264")
        url = "/recordings/media/" + name
        self.assertEqual(self.app.test_client().get(url).status_code, 401)
        with self.client.get(url, headers={"Range":"bytes=0-31"}) as response:
            self.assertEqual(response.status_code, 206)
            self.assertEqual(len(response.data), 32)
            self.assertIn("ftyp", response.data.decode("latin1"))
        with self.client.get(url + "?download=1") as response:
            self.assertIn("attachment", response.headers["Content-Disposition"])
        self.assertEqual(self.client.get("/recordings/media/not-a-recording.mp4").status_code, 404)
        self.assertEqual(self.client.post("/recordings/delete/" + name).status_code, 403)
        self.assertEqual(self.client.get("/recordings/delete/" + name).status_code, 405)
        self.assertEqual(self.client.post("/recordings/delete/" + name, data=token).status_code, 303)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get("/api/recordings/library?rev="+fresh["revision"]).json["count"], 0)

    def test_low_space_rejects_recording(self):
        self.rec.reserve = 2**60
        self.assertIn("空间不足", self.rec.start())
        self.assertEqual(self.rec.current()[0], "idle")
