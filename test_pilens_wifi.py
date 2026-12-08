import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from camera_stream import create_app
from pilens_wifi_helper import transact, validate


class NetworkFixture:
    def __init__(self):
        self.checkpoints = set()
        self.activated = False
        self.committed = False
        self.restored = False

    def checkpoint(self):
        self.checkpoints.add("/checkpoint")
        return "/checkpoint"

    def exists(self, cp):
        return cp in self.checkpoints

    def activate(self, ssid, password, security, hidden):
        if ssid == "invalid-test":
            raise RuntimeError("Fixture rejected")
        return "/profile", "/active"

    def ready(self, active):
        return self.activated

    def confirm(self, pending):
        if not self.activated:
            raise ValueError("Not ready")
        self.checkpoints.remove(pending["checkpoint"])
        self.committed = True

    def rollback(self, cp):
        self.checkpoints.remove(cp)
        self.restored = True


class WifiTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pending = Path(temp.name) / "pending.json"
        self.net = NetworkFixture()
        self.fields = {"ssid":"test-network", "password":"fixture-key", "security":"wpa-psk"}

    def run_action(self, action, fields=None):
        return transact(self.net, action, fields or {}, self.pending)

    def test_confirm_while_connected(self):
        self.assertTrue(self.run_action("start", self.fields)["ok"])
        self.assertNotIn("fixture-key", self.pending.read_text())
        self.assertEqual(self.run_action("status")["state"], "connecting")
        with self.assertRaises(ValueError):
            self.run_action("confirm")
        self.net.activated = True
        self.assertEqual(self.run_action("status")["state"], "ready")
        self.run_action("confirm")
        self.assertTrue(self.net.committed)
        self.assertFalse(self.pending.exists())

    def test_failed_and_expired_attempts(self):
        with self.assertRaises(RuntimeError):
            self.run_action("start", {**self.fields, "ssid":"invalid-test"})
        self.assertTrue(self.net.restored)
        self.run_action("start", self.fields)
        self.net.checkpoints.clear()  # Real NM rolls back independently of the web app.
        self.assertEqual(self.run_action("status")["state"], "idle")
        self.assertFalse(self.pending.exists())

    def test_refuses_invalid_inputs(self):
        for fields in ({"ssid":"\n"}, {"ssid":"é"*17}, {"password":"short"}, {"security":"enterprise"}):
            with self.assertRaises(ValueError):
                validate({**self.fields, **fields})

    def test_http_policy_and_csrf(self):
        fields = self.fields
        class Fixture:
            def __init__(self): self.started = []
            def status(self): return {"state":"idle"}
            def begin(self, data): self.started.append(data); return True

        f=Fixture()
        client=create_app(password="fixture-test-password", wifi=f).test_client()
        self.assertEqual(client.post("/wifi/start").status_code,401)
        with client.session_transaction() as s:
            s["authorized"]=True
            s["csrf_token"]="token"
        self.assertEqual(client.post("/wifi/start").status_code,403)
        self.assertEqual(client.post("/wifi/start",data={**fields,"csrf_token":"token"},
                                     environ_overrides={"REMOTE_ADDR":"192.0.2.25"}).status_code,403)
        self.assertEqual(client.post("/wifi/start",data={**fields,"csrf_token":"token"}).status_code,303)
        self.assertEqual(f.started[0]["ssid"],fields["ssid"])
        net = {"REMOTE_ADDR":"192.168.10.25"}
        self.assertEqual(client.post("/wifi/start",data={**fields,"csrf_token":"token"},environ_overrides=net).status_code,403)
        with patch.dict("os.environ",{"CAMERA_WIFI_ALLOW_LAN_HTTP":"1"}):
            self.assertIn(b'id="wifiChange"',client.get("/wifi",environ_overrides=net).data)
            self.assertEqual(client.post("/wifi/start",data={**fields,"csrf_token":"token"},environ_overrides=net).status_code,303)
            self.assertEqual(client.post("/wifi/start",data={**fields,"csrf_token":"token"},
                                         environ_overrides={"REMOTE_ADDR":"198.51.100.3"}).status_code,403)

    def test_local_https_proxy_trust_is_explicit(self):
        class Fixture:
            def status(self): return {"state":"idle"}
            def begin(self, data): return True

        client=create_app(password="fixture-test-password", wifi=Fixture()).test_client()
        with client.session_transaction() as s:
            s["authorized"]=True
            s["csrf_token"]="token"
        form={"ssid":"fixture","password":"fixture-key","security":"wpa-psk","csrf_token":"token"}
        host="https-proxy.example.test"
        sid=client.get_cookie("pilens_session")
        client.set_cookie("pilens_session",sid.value,domain=host,origin_only=False)
        client.set_cookie("pilens_session",sid.value,domain="other.example.test")
        hdr={"Host":host,"X-Forwarded-Proto":"https"}
        with patch.dict("os.environ",{"CAMERA_WIFI_LOCAL_HTTPS_HOST":host,"CAMERA_WIFI_ALLOW_LAN_HTTP":"1"}):
            page=client.get("/wifi",headers=hdr)
            self.assertIn(b'id="wifiChange"',page.data)
            self.assertEqual(client.post("/wifi/start",data=form,headers=hdr).status_code,303)
            self.assertEqual(client.post("/wifi/start",data=form,headers={**hdr,"X-Forwarded-Proto":"http"}).status_code,403)
            self.assertEqual(client.post("/wifi/start",data=form,headers={**hdr,"X-Forwarded-Proto":"https,http"}).status_code,403)
            self.assertEqual(client.post("/wifi/start",data=form,headers={**hdr,"Host":"other.example.test"}).status_code,403)
            self.assertEqual(client.post("/wifi/start",data=form,headers=hdr,
                                         environ_overrides={"REMOTE_ADDR":"192.168.10.22"}).status_code,403)
