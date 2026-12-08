import os
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from camera_stream import create_app
from pilens_recording import MUX_BUFFER, Recorder


class LoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.directory = self.root / "clips"
        self.rec = Recorder(self.directory, 25, reserve=0,
                            supported=lambda: True, capture=self.capture, muxer=self.mux)
        self.rec._directory()

    @staticmethod
    def capture(path):
        path.write_bytes(b"synthetic")
        return lambda: None

    @staticmethod
    def mux(raw, partial, fps):
        partial.write_bytes(raw.read_bytes())

    def clip(self, name, size=20):
        path = self.directory / name
        path.write_bytes(b"x"*size)
        return path

    def wait(self,state):
        for _ in range(100):
            if self.rec.current()[0]==state:return
            time.sleep(.02)
        self.fail(self.rec.current())

    def test_default_and_enabling_do_not_delete_existing_files(self):
        a=self.clip("20261120-001001-01234567.mp4")
        self.assertFalse(self.rec.loop_status()["enabled"])
        self.assertEqual(self.rec._loop_trim(quota=0),0)
        self.rec.set_loop(True,2)
        self.assertTrue(a.exists())
        second=Recorder(self.directory,25)
        self.assertEqual(second.loop_status(),{"enabled":True,"limit_gib":2})
        self.rec.set_loop(False,2)
        self.assertEqual(self.rec._loop_trim(quota=0),0)
        self.assertTrue(a.exists())

    def test_oldest_finalized_only_and_preserve_latest(self):
        self.rec.set_loop(True,4)
        oldest=self.clip("20261020-001001-01234567-motion.mp4")
        middle=self.clip("20261120-001001-01234567.mp4")
        newest=self.clip("20261220-001001-01234567.mp4")
        raw=self.clip(".20261120-001001-11234567.h264")
        partial=self.clip(".20261119-001001-01234567.mp4.partial")
        arbitrary=self.clip("keep.mp4")
        bogus=self.clip("20269920-001001-01234567.mp4")
        outside=self.root/"outside";outside.write_bytes(b"outside")
        link=self.directory/"20260920-001001-01234567.mp4";link.symlink_to(outside)
        hard=self.directory/"20260820-001001-01234567.mp4";os.link(outside,hard)
        rev=self.rec.revision
        self.assertEqual(self.rec._loop_trim(quota=40,preserve=newest.name),1)
        self.assertFalse(oldest.exists())
        self.assertTrue(all(p.exists() for p in (middle,newest,raw,partial,arbitrary,bogus,link,hard,outside)))
        self.assertNotEqual(self.rec.revision,rev)
        self.assertEqual(self.rec._loop_trim(quota=0,preserve=newest.name),1)
        self.assertTrue(newest.exists())

    def test_normal_recording_finalizes_then_trims_under_quota(self):
        old=self.clip("20261120-001001-01234567.mp4",125)
        self.rec.set_loop(True,1)
        with patch("pilens_recording.GIB",100):
            self.assertIsNone(self.rec.start("motion"))
            self.wait("recording")
            self.assertTrue(old.exists(), "must not prune for configured quota before successful save")
            self.rec.stop()
            self.wait("idle")
        entries=self.rec.files()[0]
        self.assertEqual(len(entries),1)
        self.assertTrue(entries[0][0].endswith("-motion.mp4"))
        self.assertIn("清理 1 段",self.rec.current()[1])

    def test_low_space_frees_old_files_only_when_enabled(self):
        first=self.clip("20261020-001001-01234567.mp4",100)
        second=self.clip("20261120-001001-01234567.mp4",120)
        newest=self.clip("20261220-001001-01234567.mp4",200)
        def fake_usage(_):
            return SimpleNamespace(free=MUX_BUFFER+80-sum(p.stat().st_size for p in (first,second) if p.exists()))
        with patch("pilens_recording.shutil.disk_usage",side_effect=fake_usage):
            self.assertIsNotNone(self.rec.start())
            self.assertTrue(first.exists())
            self.rec.set_loop(True,1)
            self.assertIsNone(self.rec.start())
            self.wait("recording")
            self.assertTrue(newest.exists())
            self.assertFalse(first.exists());self.assertFalse(second.exists())
            self.rec.stop()
            self.wait("idle")

    def test_corrupt_setting_defaults_off_and_post_requires_confirmation(self):
        self.rec._loop_path().write_text('{"enabled":true,"limit_gib":1234567}')
        self.assertFalse(Recorder(self.directory,25).loop_status()["enabled"])
        app=create_app(password="isolated-fixture",recorder=self.rec)
        c=app.test_client()
        path="/api/recordings/loop"
        self.assertEqual(c.post(path).status_code,401)
        with c.session_transaction() as session:
            session.update(authorized=True, csrf_token="csrf-test")
        self.assertEqual(c.post(path).status_code,403)
        fields={"csrf_token":"csrf-test","enabled":"1","limit_gib":"1"}
        self.assertEqual(c.post(path,data=fields).status_code,400)
        self.assertFalse(self.rec.loop_status()["enabled"])
        self.assertEqual(c.post(path,data={**fields,"ack":"yes"}).json,{"enabled":True,"limit_gib":1})
        self.assertIn("循环 · 1 GiB", c.get("/recordings?embed=1").get_data(as_text=True))
        self.assertEqual(c.post(path,data={**fields,"enabled":"0"}).json,{"enabled":False,"limit_gib":1})
