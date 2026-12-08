import re
import unittest
from camera_stream import FrameHub, PROFILES, create_app

JPEG = b"\xff\xd8payload\xff\xd9"


class AppTests(unittest.TestCase):
    def setUp(self):
        self.time = 100
        self.hub = FrameHub(clock=lambda: self.time, max_viewers=1)
        self.app = create_app(self.hub, password="private-test-password", mode="balanced")
        self.app.testing = True
        self.client = self.app.test_client()

    def csrf(self, response):
        return re.search(rb'name="csrf_token" value="([a-f0-9]+)"', response.data)[1].decode()

    def signin(self):
        t = self.csrf(self.client.get("/login"))
        return self.client.post("/login", data={"password": "private-test-password", "csrf_token": t})

    def test_requires_auth(self):
        for path in ("/stream", "/snapshot.jpg", "/api/status"):
            r = self.client.get(path)
            self.assertEqual(r.status_code, 401)
            self.assertIn("no-store", r.headers["Cache-Control"])
        self.assertEqual(self.client.post("/login", data={"password": "private-test-password"}).status_code, 403)

    def test_login_and_logout(self):
        r = self.signin()
        self.assertEqual(r.status_code, 303)
        self.assertIn("HttpOnly", r.headers["Set-Cookie"])
        t = self.csrf(self.client.get("/"))
        self.assertEqual(self.client.post("/logout").status_code, 403)
        self.assertEqual(self.client.post("/logout", data={"csrf_token": t}).status_code, 303)
        self.assertEqual(self.client.get("/snapshot.jpg").status_code, 401)

    def test_retain_latest_and_stale(self):
        self.hub.write(b"invalid")
        self.assertIsNone(self.hub.fresh())
        self.hub.write(JPEG)
        self.hub.write(bytearray(JPEG))
        self.assertEqual(self.hub.next_after(0).seq, 2)
        self.signin()
        s = self.client.get("/snapshot.jpg")
        self.assertEqual(s.data, JPEG)
        self.assertEqual(s.headers["X-Frame-Sequence"], "2")
        self.time += 3
        self.assertEqual(self.client.get("/snapshot.jpg").status_code, 503)
        self.assertFalse(self.client.get("/api/status").json["ready"])

    def test_stream_immediate_sends_valid_multipart_and_releases_capacity(self):
        self.hub.write(JPEG)
        self.signin()
        r = self.client.get("/stream", buffered=False)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["X-Accel-Buffering"], "no")
        it = iter(r.response)
        self.assertIn(b"Content-Length: 11", next(it))
        self.assertEqual(next(it), JPEG)
        self.assertEqual(self.client.get("/stream").status_code, 503)
        r.close()
        self.assertEqual(self.hub.viewers, 0)
        self.assertEqual(PROFILES["balanced"].fps, 25)

    def test_status_is_honest(self):
        self.signin()
        self.assertIsNone(self.client.get("/api/status").json["measured_fps"])
        self.hub.write(JPEG)
        self.time += .04
        self.hub.write(JPEG)
        v = self.client.get("/api/status").json
        self.assertTrue(v["ready"])
        self.assertEqual(v["measured_fps"], 25.0)
        self.hub.failed()
        self.assertTrue(self.client.get("/api/status").json["camera_error"])
        self.assertFalse(self.client.get("/api/status").json["ready"])


if __name__ == "__main__":
    unittest.main()
