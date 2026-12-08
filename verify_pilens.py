"""Live smoke/metrics on the Pi. Uses the existing password without logging it."""
import http.cookiejar
import json
import os
import re
import statistics
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request


def env_and_pid():
    pid = int(subprocess.check_output(["systemctl", "show", "camera-stream", "-p", "MainPID", "--value"]))
    if pid <= 0:
        raise RuntimeError("camera-stream is not running")
    with open(f"/proc/{pid}/environ", "rb") as f:
        return pid, dict(v.split(b"=", 1) for v in f.read().split(b"\0") if b"=" in v)


def signin():
    end = time.monotonic() + 22
    latest = "starting"
    while time.monotonic() < end:
        try:
            pid, env = env_and_pid()
            url = "http://127.0.0.1:" + env.get(b"CAMERA_PORT", b"9000").decode()
            for path in ("/api/status", "/snapshot.jpg", "/stream"):
                try:
                    urllib.request.urlopen(url + path, timeout=3).close()
                except urllib.error.HTTPError as e:
                    if e.code != 401:
                        raise
                else:
                    raise RuntimeError("Authentication missing")
            browser = urllib.request.build_opener(
                urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
            with browser.open(url + "/login", timeout=3) as login:
                t = re.search(rb'name="csrf_token" value="([a-f0-9]+)"', login.read())
            assert t is not None
            data = urllib.parse.urlencode({"csrf_token": t[1].decode(),
                                          "password": env.get(b"CAMERA_PASSWORD", b"password").decode()}).encode()
            with browser.open(url + "/login", data, timeout=3) as response:
                assert b"/api/status" in response.read()
            with browser.open(url + "/api/status", timeout=3) as response:
                status = json.load(response)
            if status["ready"]:
                return browser, url, pid, status
            latest = "camera not ready"
        except (ValueError, OSError, RuntimeError, AssertionError) as e:
            latest = type(e).__name__
        time.sleep(0.5)
    raise RuntimeError("camera health check failed: " + latest)


def process_cpu(pid):
    with open(f"/proc/{pid}/stat") as f:
        nums = f.read().rsplit(")", 1)[1].split()
    return sum(map(int, nums[11:13]))


def main():
    browser, url, pid, status = signin()
    with browser.open(url + "/snapshot.jpg", timeout=5) as snap:
        blob = snap.read()
        assert blob.startswith(b"\xff\xd8") and blob.endswith(b"\xff\xd9")
        assert snap.getheader("Cache-Control").startswith("no-store")
    t0 = time.monotonic()
    cpu = process_cpu(pid)
    rows = []
    with browser.open(url + "/stream", timeout=6) as stream:
        assert stream.getheader("X-Accel-Buffering") == "no"
        while len(rows) < 70 and time.monotonic() - t0 < 15:
            boundary = stream.readline(100)
            if boundary.rstrip() != b"--frame":
                raise RuntimeError("Invalid stream frame boundary")
            fields = {}
            while True:
                row = stream.readline(256)
                if row == b"\r\n":
                    break
                if not row or b":" not in row:
                    raise RuntimeError("Invalid stream frame header")
                k, v = row.split(b":", 1)
                fields[k.lower()] = v.strip()
            size = int(fields[b"content-length"])
            n = int(fields[b"x-frame-sequence"])
            payload = stream.read(size)
            assert payload.startswith(b"\xff\xd8") and payload.endswith(b"\xff\xd9")
            assert stream.read(2) == b"\r\n"
            if rows and n <= rows[-1][2]:
                raise RuntimeError("Non-increasing frame sequence")
            rows.append((time.monotonic(), size, n))
    assert len(rows) >= 60
    dt = [(b[0] - a[0]) * 1000 for a,b in zip(rows, rows[1:])]
    metrics = dict(
        configuration={k: status[k] for k in ("mode", "width", "height", "fps")},
        first_complete_ms=round((rows[0][0]-t0)*1000),
        fps=round((len(rows)-1)/(rows[-1][0]-rows[0][0]),2),
        p95_interframe_ms=round(statistics.quantiles(dt,n=20)[18],1),
        jpeg_kib=round(statistics.mean(n for _,n,_ in rows)/1024,1),
        cpu_one_core_pct=round(100*(process_cpu(pid)-cpu)/os.sysconf("SC_CLK_TCK")/(time.monotonic()-t0),1),
        frames=len(rows),
    )
    assert metrics["fps"] >= 18, metrics
    print(json.dumps(metrics,ensure_ascii=False))


if __name__ == "__main__":
    main()
