#!/usr/bin/python3 -I
"""Root-owned, narrowly scoped NetworkManager helper. Input only via stdin."""
import fcntl
import json
import os
import re
import sys
import time
from pathlib import Path

NM = "org.freedesktop.NetworkManager"
PROP = "org.freedesktop.DBus.Properties"
STATE = Path("/run/pilens-wifi")
TIMEOUT = 180


def validate(payload):
    ssid = payload.get("ssid")
    password = payload.get("password", "")
    security = payload.get("security")
    hidden = payload.get("hidden", False)
    if (not isinstance(ssid, str) or not 1 <= len(ssid.encode()) <= 32 or
            any(ord(c) < 32 or ord(c) == 127 for c in ssid)):
        raise ValueError("网络名称需为 1 到 32 字节，不得含控制字符")
    if security not in ("wpa-psk", "sae", "open") or not isinstance(hidden, bool):
        raise ValueError("不支持这种安全类型")
    if not isinstance(password, str) or any(ord(c) < 32 for c in password):
        raise ValueError("密码格式不正确")
    if security == "wpa-psk":
        if not (8 <= len(password.encode()) <= 63 or re.fullmatch("[0-9a-fA-F]{64}", password)):
            raise ValueError("WPA2 密码应为 8–63 字节，或 64 位十六进制")
    elif security == "sae":
        if not 1 <= len(password.encode()) <= 63:
            raise ValueError("WPA3 密码应为 1–63 字节")
    elif password:
        raise ValueError("开放网络不需要密码")
    return ssid, password, security, hidden


class Network:
    def __init__(self):
        import dbus
        self.d = dbus
        self.bus = dbus.SystemBus()
        self.root = "/org/freedesktop/NetworkManager"
        self.manager = self.obj(self.root, NM)
        self.dev = self.manager.GetDeviceByIpIface("wlan0", timeout=5)
        if int(self.get(self.dev, NM + ".Device", "DeviceType")) != 2:
            raise ValueError("wlan0 不是受管理的无线设备")

    def obj(self, path, interface):
        return self.d.Interface(self.bus.get_object(NM, path, introspect=False), interface)

    def get(self, path, interface, key):
        return self.obj(path, PROP).Get(interface, key, signature="ss", timeout=4)

    def checkpoint(self):
        if int(self.get(self.dev, NM + ".Device", "State")) != 100:
            raise ValueError("当前 Wi-Fi 未连接，无法安全试切")
        return self.manager.CheckpointCreate([self.dev], TIMEOUT, 2, signature="aouu", timeout=5)

    def exists(self, cp):
        return cp in self.get(self.root, NM, "Checkpoints")

    def rollback(self, cp):
        result = self.manager.CheckpointRollback(cp, signature="o", timeout=8)
        if int(result.get(self.dev, 3)) != 0:
            raise ValueError("NetworkManager 未确认恢复旧网络")

    def activate(self, ssid, password, security, hidden):
        d = self.d
        settings = {
            "connection": {"id": "PiLens " + ssid, "type": "802-11-wireless",
                           "interface-name": "wlan0", "autoconnect": True},
            "802-11-wireless": {"mode": "infrastructure", "ssid": d.ByteArray(ssid.encode()),
                                 "hidden": hidden},
            "ipv4": {"method": "auto"}, "ipv6": {"method": "auto"},
        }
        if security != "open":
            settings["802-11-wireless-security"] = {"key-mgmt": security, "psk": password,
                                                    "psk-flags": d.UInt32(0)}
        profile, active, _ = self.manager.AddAndActivateConnection2(
            settings, self.dev, "/", {"persist": "memory"}, signature="a{sa{sv}}ooa{sv}", timeout=10)
        return profile, active

    def ready(self, active):
        if self.get(self.dev, NM+".Device", "ActiveConnection") != active:
            return False
        state = self.get(active, NM+".Connection.Active", "State")
        ip4 = self.get(active, NM+".Connection.Active", "Ip4Config")
        return int(state) == 2 and ip4 != "/"

    def confirm(self, p):
        if not self.ready(p["active"]):
            raise ValueError("新网络尚未取得地址，不能保存")
        # Leave enough time for Save + Destroy so they cannot race auto-rollback.
        if p["deadline"] - time.monotonic() < 12:
            raise ValueError("试连即将超时，请等设备返回原网后再试")
        self.obj(p["profile"], NM+".Settings.Connection").Save(signature="", timeout=5)
        self.manager.CheckpointDestroy(p["checkpoint"], signature="o", timeout=5)


def transact(net, action, data, state_path):
    try:
        pending = json.loads(state_path.read_text())
    except FileNotFoundError:
        pending = None
    if pending and not net.exists(pending["checkpoint"]):
        state_path.unlink(missing_ok=True)
        pending = None
    if action == "status":
        if not pending:
            return {"state": "idle"}
        ready = net.ready(pending["active"])
        return {"state":"ready" if ready else "connecting", "ssid":pending["ssid"],
                "remaining":max(0,int(pending["deadline"] - time.monotonic()))}
    if action == "start":
        if pending:
            raise ValueError("已在试连另一个网络")
        fields = validate(data)
        deadline = time.monotonic() + TIMEOUT
        cp = net.checkpoint()
        try:
            profile, active = net.activate(*fields)
            pending = {"profile":str(profile), "active":str(active), "checkpoint":str(cp),
                       "ssid":fields[0], "deadline":deadline}
            state_path.write_text(json.dumps(pending))
        except BaseException:
            net.rollback(cp)
            raise
        return {"ok":True}
    if not pending:
        raise ValueError("没有待确认的试连，或已超时返回")
    if action == "confirm":
        net.confirm(pending)
    elif action == "rollback":
        net.rollback(pending["checkpoint"])
    else:
        raise ValueError("不支持的操作")
    state_path.unlink(missing_ok=True)
    return {"ok":True}


def main():
    if os.geteuid() != 0 or len(sys.argv) != 2 or sys.argv[1] not in {"status", "start", "confirm", "rollback"}:
        raise SystemExit(2)
    action = sys.argv[1]
    raw = sys.stdin.buffer.read(4097) if action == "start" else b"{}"
    if len(raw) > 4096:
        raise SystemExit(2)
    os.umask(0o077)
    STATE.mkdir(mode=0o700, exist_ok=True)
    if STATE.is_symlink() or STATE.stat().st_uid != 0 or STATE.stat().st_mode & 0o077:
        raise SystemExit(2)
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("请求格式无效")
        with (STATE / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            result = transact(Network(), action, data, STATE / "pending.json")
    except ValueError as err:
        result = {"error":str(err)}
    except Exception:
        # Never print D-Bus exceptions: peer error text can include sensitive inputs.
        result = {"error":"无线管理暂不可用，请检查设备的 NetworkManager"}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
