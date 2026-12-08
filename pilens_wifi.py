"""Authenticated Wi-Fi setup with an explicit trusted-LAN HTTP opt-in."""
import ipaddress
import json
import os
import subprocess
import threading
from pathlib import Path

from flask import abort, flash, redirect, render_template_string, request, session, url_for
from pilens_ui import WIFI_TEMPLATE

HELPER = "/usr/local/sbin/pilens-wifi"
LAN_NETS = tuple(ipaddress.ip_network(x) for x in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16",
                                                   "169.254.0.0/16", "fc00::/7", "fe80::/10"))


class WifiSetup:
    def __init__(self):
        self.lock = threading.Lock()
        self.queued = False
        self.error = None

    def call(self, action, data=None):
        try:
            st = os.stat(HELPER)
            if st.st_uid or st.st_mode & 0o022 or Path(HELPER).is_symlink():
                return {"error":"设备没有安装可信的无线配置工具"}
            result = subprocess.run(["/usr/bin/sudo", "-n", "--", HELPER, action],
                                    input=json.dumps(data or {}), text=True, capture_output=True, timeout=25)
            if result.returncode == 0:
                return json.loads(result.stdout)
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
        return {"error":"设备未启用 Wi-Fi 设置，或无线服务暂不可用"}

    def status(self):
        with self.lock:
            if self.queued:
                return {"state":"queued"}
            error = self.error
        result = self.call("status")
        if error:
            result["last_error"] = error
        return result

    def begin(self, fields):
        with self.lock:
            if self.queued:
                return False
            self.error, self.queued = None, True

        def switch():
            try:
                response = self.call("start", fields)
                with self.lock:
                    self.error = response.get("error")
            finally:
                with self.lock:
                    self.queued = False

        task = threading.Timer(3, switch)
        task.daemon = True
        task.start()
        return True


def secure_credentials():
    if request.is_secure:
        return True
    try:
        peer = ipaddress.ip_address(request.remote_addr)
        if isinstance(peer, ipaddress.IPv6Address) and peer.ipv4_mapped:
            peer = peer.ipv4_mapped
        if peer.is_loopback and request.host.split(":")[0].lower() in {"localhost", "127.0.0.1"}:
            return True
        return os.environ.get("CAMERA_WIFI_ALLOW_LAN_HTTP") == "1" and any(peer in net for net in LAN_NETS)
    except (ValueError, TypeError):
        return False


def add_wifi_routes(app, setup, logged_in, csrf):
    @app.get("/wifi")
    def wifi():
        if not logged_in():
            return redirect("/login")
        return render_template_string(WIFI_TEMPLATE, active="wifi", status=setup.status(),
                                      safe=secure_credentials(), plain_http=not request.is_secure, csrf_token=session["csrf_token"])

    @app.post("/wifi/<action>")
    def wifi_action(action):
        if not logged_in():
            abort(401)
        if not csrf():
            abort(403)
        if action == "start":
            if not secure_credentials():
                abort(403)
            data = {key:request.form.get(key, "") for key in ("ssid","password","security")}
            data["hidden"] = request.form.get("hidden") == "on"
            if not data["ssid"] or not setup.begin(data):
                flash("请填写网络名称，或等待当前试连结束")
        elif action in {"confirm","rollback"}:
            result = setup.call(action)
            flash(result.get("error") or ("新网络已保存" if action=="confirm" else "已请求恢复原网络"))
        else:
            abort(404)
        return redirect(url_for("wifi"), 303)
