"""Local, dependency-free interface templates for PiLens."""

_BASE = """
<style>
:root{color-scheme:dark;--bg:#0a111a;--panel:#111c29;--edge:#28384a;--ink:#edf5fc;--muted:#a1b4c8;--mint:#89e5cc;--warn:#ffd597;--bad:#ffb5b5}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(ellipse at 22% 0,#162b3b 0,var(--bg) 56%) fixed;color:var(--ink);font:15px/1.55 system-ui,sans-serif;min-height:100vh}
button,input,a{font:inherit}
button,.button{min-height:42px;display:inline-flex;align-items:center;justify-content:center;gap:.45rem;padding:.5rem .84rem;border:1px solid var(--edge);border-radius:.6rem;background:#18293a;color:var(--ink);text-decoration:none;cursor:pointer}
button:hover,.button:hover{background:#243d50}
button[aria-pressed=true]{color:var(--mint);border-color:#53a88f}
:focus-visible{outline:2px solid var(--mint);outline-offset:3px}
h1,h2,p{margin:0}
h1{font-size:clamp(1.5rem,4vw,2.05rem);line-height:1.2}
h2{font-size:1.03rem}
small,.muted{color:var(--muted)}
.identity{display:flex;align-items:center;gap:.8rem}
.mark{width:42px;height:42px;display:grid;place-items:center;border-radius:13px;background:#163b40;color:var(--mint);border:1px solid #2c6663;flex:none}
.mark svg{width:24px;height:24px}
.panel{border:1px solid var(--edge);border-radius:1rem;background:var(--panel);overflow:hidden;box-shadow:0 14px 36px #0003}
</style>
"""

_HEAD = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
"""

_MARK = """<div class="mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="2.5" y="5" width="19" height="14" rx="4"/><circle cx="12" cy="12" r="3.4"/><path d="M16 8.5h2"/></svg></div>"""

_CSRF = """{% if csrf_token is defined and csrf_token %}<input type="hidden" name="csrf_token" value="{{ csrf_token }}">{% endif %}"""

LOGIN_TEMPLATE = _HEAD + "<title>登录 · PiLens</title>" + _BASE + """
<style>
body{display:grid;place-items:center;padding:1.25rem}
main{width:min(100%,410px);padding:clamp(1.3rem,6vw,2rem)}
form{display:grid;gap:.82rem;margin-top:1.45rem}
input[type=password]{width:100%;color:var(--ink);background:var(--bg);border:1px solid #3b5268;border-radius:.6rem;padding:.75rem .85rem}
button.primary{background:var(--mint);color:#102a2a;font-weight:700}
button.primary:hover{background:#a9f7e3}
.error{color:var(--bad);margin-bottom:.2rem}
</style></head><body><main class="panel"><header class="identity">
""" + _MARK + """
<div><h1>PiLens</h1><p class="muted">树莓派摄像头管理</p></div></header>
<form method="post" action="/login">
""" + _CSRF + """
{% if error %}<p class="error" role="alert" id="login-error">{{ error }}</p>{% endif %}
<label for="password">访问密码</label>
<input id="password" name="password" type="password" autocomplete="current-password" required autofocus{% if error %} aria-invalid="true" aria-describedby="login-error"{% endif %}>
<button class="primary" type="submit">登录</button>
</form></main></body></html>
"""

DASHBOARD_TEMPLATE = _HEAD + "<title>实时监看 · PiLens</title>" + _BASE + """
<style>
.shell{max-width:1280px;margin:auto;padding:clamp(.85rem,3.5vw,2.2rem)}
.top{display:flex;align-items:center;justify-content:space-between;gap:.8rem;margin-bottom:1.2rem}
.grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,280px);gap:1rem;align-items:start}
.panel-title{min-height:57px;padding:.85rem 1rem;display:flex;gap:.8rem;align-items:center;justify-content:space-between;flex-wrap:wrap}
.badge{display:flex;gap:.45rem;align-items:center;color:var(--muted);font-size:.83rem}
.dot{width:.5rem;height:.5rem;border-radius:50%;background:currentColor}
.badge[data-state=live]{color:var(--mint)}
.badge[data-state=warn]{color:var(--warn)}
.badge[data-state=error]{color:var(--bad)}
.viewport{width:100%;aspect-ratio:16/9;background:#05090e;position:relative;overflow:hidden;display:grid;place-items:center}
.viewport:fullscreen{width:100%;height:100%;aspect-ratio:auto}
.exit-fullscreen{display:none;position:absolute;top:1rem;right:1rem;z-index:1}
.viewport:fullscreen .exit-fullscreen{display:inline-flex}
.viewport .feed{position:absolute;inset:50% auto auto 50%;width:100%;height:100%;object-fit:contain;transform:translate(-50%,-50%) rotate(var(--angle,0deg)) scaleX(var(--mirror,1))}
.overlay{position:relative;max-width:min(90%,28rem);background:#101d2aed;border:1px solid #324559;color:var(--ink);padding:.7rem 1rem;border-radius:.7rem;text-align:center}
[hidden]{display:none!important}
.controls{display:flex;gap:.55rem;flex-wrap:wrap;padding:.85rem 1rem}
.hint{padding:0 1rem .9rem;font-size:.82rem}
dl{margin:0;padding:.14rem 1rem .45rem}
.metric{display:flex;justify-content:space-between;gap:.75rem;align-items:baseline;padding:.7rem 0;border-top:1px solid var(--edge)}
dt{color:var(--muted)}
dd{margin:0;text-align:right;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.side-note{padding:0 1rem .9rem;font-size:.82rem}
#signIn{margin:0 .9rem .9rem}
@media(max-width:860px){.grid{grid-template-columns:minmax(0,1fr)}}
@media(max-width:440px){.controls > *{flex:1 1 40%}}
</style></head><body><main class="shell">
<header class="top"><div class="identity">
""" + _MARK + """
<div><h1>PiLens</h1><p class="muted">实时监看</p></div></div>
<form method="post" action="/logout">""" + _CSRF + """<button type="submit">退出登录</button></form></header>
<div class="grid"><section class="panel" aria-labelledby="preview-title">
<div class="panel-title"><h2 id="preview-title">摄像头预览</h2><div class="badge" id="feedState" role="status"><span class="dot" aria-hidden="true"></span><span id="feedLabel">正在连接</span></div></div>
<div class="viewport" id="viewport">
<img class="feed" id="feed" alt="" aria-label="摄像头实时画面">
<div class="overlay" id="overlay" hidden></div>
<button class="exit-fullscreen" id="exitFullscreen" type="button">退出全屏</button>
</div>
<div class="controls" aria-label="预览操作">
<button id="rotate" type="button">旋转 90°</button>
<button id="mirror" type="button" aria-pressed="false">镜像</button>
<a class="button" href="/snapshot.jpg" target="_blank" rel="noopener">打开快照</a>
<button id="fullscreen" type="button">全屏</button>
<button id="reconnect" type="button">重新连接</button>
</div>
<p class="hint muted" id="hint" role="status">旋转和镜像仅影响当前预览，不改变快照和其他设备的画面。</p>
<noscript><p class="hint">预览操作需要 JavaScript。<a class="button" href="/stream">直接打开视频流</a></p></noscript>
</section>
<aside class="panel" aria-labelledby="status-title">
<div class="panel-title"><h2 id="status-title">设备状态</h2><small id="update">等待更新</small></div>
<dl>
<div class="metric"><dt>采集模式</dt><dd id="mode">—</dd></div>
<div class="metric"><dt>分辨率</dt><dd id="resolution">—</dd></div>
<div class="metric"><dt>采集帧率</dt><dd id="fps">—</dd></div>
<div class="metric"><dt>最新帧距今</dt><dd id="age">—</dd></div>
<div class="metric"><dt>观看连接数</dt><dd id="viewers">—</dd></div>
<div class="metric"><dt>最新帧大小</dt><dd id="bytes">—</dd></div>
</dl>
<p class="side-note muted">帧龄由设备测量，不代表端到端播放延迟。</p>
<a id="signIn" class="button" href="/login" hidden>重新登录</a>
</aside></div></main>
<script>
"use strict";
(() => {
  const el = id => document.getElementById(id);
  const feed = el("feed"), viewport = el("viewport"), overlay = el("overlay");
  const statusFields = ["mode", "resolution", "fps", "age", "viewers", "bytes"];
  const fmt = new Intl.NumberFormat("zh-CN", {maximumFractionDigits: 1});
  const viewKey = "pilens.preview.v1";
  let turns = 0, mirrored = false, broken = false, active = false;
  let lastStatus = null, connectionStarted = 0, authExpired = false;
  try {
    const preferences = JSON.parse(localStorage.getItem(viewKey) || "{}");
    if ([0, 1, 2, 3].includes(preferences.turns)) turns = preferences.turns;
    mirrored = preferences.mirrored === true;
  } catch (_) {}
  function banner(state, label, message = "") {
    el("feedState").dataset.state = state;
    if (el("feedLabel").textContent !== label) el("feedLabel").textContent = label;
    if (overlay.textContent !== message) overlay.textContent = message;
    overlay.hidden = !message;
  }
  function syncView(save = false) {
    feed.style.setProperty("--angle", `${90 * turns}deg`);
    feed.style.setProperty("--mirror", mirrored ? "-1" : "1");
    feed.style.width = turns % 2 ? viewport.clientHeight + "px" : "100%";
    feed.style.height = turns % 2 ? viewport.clientWidth + "px" : "100%";
    el("mirror").setAttribute("aria-pressed", String(mirrored));
    if (save) {
      try { localStorage.setItem(viewKey, JSON.stringify({turns, mirrored})); } catch (_) {}
      el("hint").textContent = `预览已旋转 ${90 * turns}°，镜像${mirrored ? "已开启" : "已关闭"}。快照不受影响。`;
    }
  }
  function refreshBanner() {
    if (authExpired) return banner("error", "登录已失效", "请重新登录后查看直播");
    if (broken) return banner("error", "画面断开", "视频流连接中断，可尝试重新连接");
    if (lastStatus?.camera_error === true)
      return banner("error", "摄像头异常", "设备暂时无法采集画面");
    if (lastStatus?.ready === true && active) {
      const stale = numeric(lastStatus.frame_age_ms) && lastStatus.frame_age_ms >= 3000;
      if (stale) return banner("warn", "画面未更新", "设备近期未收到新画面");
      if (feed.naturalWidth > 0) return banner("live", "直播中");
    }
    if (!lastStatus && active && feed.naturalWidth > 0)
      return banner("warn", "画面已连接 · 状态未知");
    if (active && Date.now() - connectionStarted > 8000)
      return banner("warn", "等待画面", "暂未收到画面，可尝试重新连接");
    return banner("warn", "正在连接");
  }
  function connect() {
    broken = false;
    active = true;
    connectionStarted = Date.now();
    banner("warn", "正在连接");
    feed.src = "/stream?t=" + connectionStarted;
  }
  feed.addEventListener("load", () => {
    broken = false;
    refreshBanner();
  });
  feed.addEventListener("error", () => {
    if (!active) return;
    broken = true;
    refreshBanner();
  });
  el("rotate").addEventListener("click", () => { turns = (turns + 1) % 4; syncView(true); });
  el("mirror").addEventListener("click", () => { mirrored = !mirrored; syncView(true); });
  el("reconnect").addEventListener("click", connect);
  if (!viewport.requestFullscreen || document.fullscreenEnabled === false) {
    el("fullscreen").hidden = true;
  } else {
    el("fullscreen").addEventListener("click", async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await viewport.requestFullscreen();
      } catch (_) { el("hint").textContent = "当前浏览器无法开启全屏。"; }
    });
    el("exitFullscreen").addEventListener("click", () => document.exitFullscreen());
    document.addEventListener("fullscreenchange", () => {
      syncView();
      (document.fullscreenElement ? el("exitFullscreen") : el("fullscreen")).focus();
    });
  }
  if ("ResizeObserver" in window) new ResizeObserver(() => syncView()).observe(viewport);
  else window.addEventListener("resize", () => syncView());
  const numeric = value => typeof value === "number" && Number.isFinite(value) && value >= 0;
  const format = (value, unit = "") => numeric(value) ? fmt.format(value) + unit : "—";
  async function poll() {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 4000);
    try {
      const response = await fetch("/api/status", {
        cache: "no-store", credentials: "same-origin", signal: controller.signal
      });
      if (response.status === 401 || response.status === 403 ||
          (response.redirected && new URL(response.url).pathname === "/login")) {
        authExpired = true;
        el("signIn").hidden = false;
        active = false;
        feed.removeAttribute("src");
        throw new Error("auth");
      }
      if (!response.ok) throw new Error("status");
      const s = await response.json();
      if (typeof s.ready !== "boolean") throw new Error("payload");
      authExpired = false;
      el("signIn").hidden = true;
      lastStatus = s;
      const modeLabels = {"mjpeg": "MJPEG", "hardware": "硬件编码", "software": "软件编码"};
      el("mode").textContent = typeof s.mode === "string" && s.mode ?
        (Object.hasOwn(modeLabels, s.mode) ? modeLabels[s.mode] : s.mode) : "—";
      el("resolution").textContent = numeric(s.width) && numeric(s.height) ?
        fmt.format(s.width) + " × " + fmt.format(s.height) : "—";
      el("fps").textContent = numeric(s.measured_fps) ? format(s.measured_fps, " fps") :
        (numeric(s.fps) ? format(s.fps, " fps（设定）") : "—");
      el("age").textContent = numeric(s.frame_age_ms) && s.frame_age_ms >= 1000 ?
        format(s.frame_age_ms / 1000, " 秒") : format(s.frame_age_ms, " ms");
      el("viewers").textContent = format(s.viewers);
      el("bytes").textContent = numeric(s.jpeg_bytes) ? format(s.jpeg_bytes / 1024, " KiB") : "—";
      el("update").textContent = "刚刚更新";
    } catch (_) {
      lastStatus = null;
      for (const id of statusFields) el(id).textContent = "—";
      el("update").textContent = authExpired ? "登录已失效" : "状态暂不可用";
    } finally {
      clearTimeout(timeout);
      refreshBanner();
      setTimeout(poll, 2500);
    }
  }
  syncView();
  connect();
  setTimeout(refreshBanner, 8000);
  poll();
})();
</script>
</body></html>
"""
