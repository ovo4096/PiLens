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
<div><h1>PiLens</h1><p class="muted">登录本机摄像头</p></div></header>
<form method="post" action="/login">
""" + _CSRF + """
{% if error %}<p class="error" role="alert" id="login-error">{{ error }}</p>{% endif %}
<label for="password">设备访问密码</label>
<div class="password-field"><input id="password" name="password" type="password" autocomplete="current-password" required autofocus{% if error %} aria-invalid="true" aria-describedby="login-error"{% endif %}><button type="button" data-peek-password="password" aria-label="显示或隐藏设备访问密码" aria-pressed="false" aria-controls="password">显示</button></div>
<button class="primary" type="submit">登录</button>
</form></main>
<script>
document.querySelectorAll('[data-peek-password]').forEach(button=>{
    const input=document.getElementById(button.dataset.peekPassword);
    if(!input)return;
    button.addEventListener('click',()=>{
        const show=input.type==='password';
        input.type=show?'text':'password';
        button.setAttribute('aria-pressed',String(show));
        button.textContent=show?'隐藏':'显示';
    });
});
</script>
</body></html>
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
<nav class="uc-nav" aria-label="页面" style="width:max-content;margin-bottom:1rem"><a href="/" aria-current="page">直播</a><a href="/recordings">录像</a>{% if wifi_enabled %}<a href="/wifi">无线网络</a>{% endif %}</nav>
<div class="grid"><section class="panel" aria-labelledby="preview-title">
<div class="panel-title"><h2 id="preview-title">摄像头预览</h2><div class="badge" id="feedState" role="status"><span class="dot" aria-hidden="true"></span><span id="feedLabel">正在连接</span></div></div>
<div class="viewport" id="viewport">
<img class="feed" id="feed" alt="" aria-label="摄像头实时画面">
<div class="overlay" id="overlay" hidden></div>
<button class="exit-fullscreen" id="exitFullscreen" type="button">退出全屏</button>
</div>
<div class="controls" aria-label="预览操作">
{% if recording_enabled %}<form id="liveRecord" method="post" action="/recordings/start">""" + _CSRF + """<button type="submit" class="uc-rec" id="recControl" disabled><span class="uc-rec-dot"></span><span id="recControlLabel">录制</span></button></form>{% endif %}
<button id="rotate" type="button">旋转 90°</button>
<button id="mirror" type="button" aria-pressed="false">镜像</button>
<a class="button" href="/snapshot.jpg" target="_blank" rel="noopener">打开快照</a>
<button id="fullscreen" type="button">全屏</button>
<button id="reconnect" type="button">重新连接</button>

</div>
<p class="hint" id="recLiveNote" role="status"></p>
<p class="hint muted" id="hint" role="status"></p>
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
      const modeLabels = {"mjpeg":"MJPEG","hardware":"硬件编码","software":"软件编码","balanced":"均衡","low-latency":"低延迟","detail":"清晰"};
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

_RECORD_CSS = """
<style>
.uc-shell{max-width:1180px;margin:auto;padding:clamp(16px,4vw,40px)}
.uc-nav{display:flex;gap:4px;padding:4px;border:1px solid var(--edge);background:#0d1721;border-radius:12px}
.uc-nav a{color:var(--muted);text-decoration:none;padding:.45rem .75rem;border-radius:8px;white-space:nowrap}
.uc-nav [aria-current=page]{background:#223649;color:var(--ink)}
.uc-header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:26px}
.uc-header .identity p{color:var(--muted);font-size:.78rem}
.uc-title{display:flex;align-items:end;justify-content:space-between;gap:12px;margin-bottom:16px;flex-wrap:wrap}
.uc-title p{color:var(--muted);margin-top:.32rem}
.uc-title .storage{font-size:.82rem;color:var(--muted);white-space:nowrap}
.uc-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(225px,300px);gap:16px;align-items:start}
.uc-player,.uc-list{border:1px solid var(--edge);border-radius:14px;overflow:hidden;background:var(--panel);min-width:0}
.uc-player video{width:100%;aspect-ratio:16/9;background:#060a0f;display:block}
.uc-player-head,.uc-list-head{padding:16px;border-bottom:1px solid var(--edge);display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
.uc-list-head span,.uc-actions-status,.uc-empty p{color:var(--muted);font-size:.86rem}
.uc-list ol{list-style:none;margin:0;padding:6px}
.uc-list li+li{border-top:1px solid var(--edge)}
.uc-clip{display:flex;align-items:center;gap:.8rem;padding:.75rem;text-decoration:none;color:var(--ink);border:1px solid transparent;border-radius:10px}
.uc-clip:hover,.uc-clip[aria-current=true]{background:#192b3b;border-color:#375167}
.uc-icon{width:32px;height:32px;flex:0 0 32px;display:grid;place-items:center;border-radius:8px;background:#244052;color:var(--mint)}
.uc-icon svg{width:15px;height:15px}
.uc-actions{display:flex;padding:13px 16px;gap:8px;align-items:center;flex-wrap:wrap}
.uc-actions .danger{margin-left:auto;color:var(--bad)}
.uc-actions form{margin:0}
#recLiveNote:empty{display:none}
.uc-empty{padding:42px 20px;text-align:center}
.uc-empty p{margin:.65rem auto 1rem}
.uc-dialog{width:min(calc(100% - 2rem),390px);padding:1.35rem;background:#152332;color:var(--ink);border:1px solid #395467;border-radius:14px}
.uc-dialog::backdrop{background:#04080dcc}
.uc-dialog p{color:var(--muted);margin:.6rem 0 1rem}
.uc-dialog footer{display:flex;justify-content:end;gap:8px;flex-wrap:wrap}
.uc-dialog .danger{background:#7b302f;border-color:#a74644}
.uc-rec{color:var(--ink);background:#2c2636;border-color:#5d465d;font-weight:700}
.uc-rec[data-state=recording],.uc-rec[data-state=starting]{color:#ffc1be;background:#48272e;border-color:#9c4a50}
.uc-rec-dot{width:8px;height:8px;background:#f08086;border-radius:50%;display:inline-block}
.uc-rec:disabled{opacity:.55;cursor:not-allowed}
@media(max-width:650px){.uc-layout{grid-template-columns:minmax(0,1fr)}.uc-list-head,.uc-player-head{padding:.8rem}.uc-actions{padding:.75rem}}
</style>
"""
_REC_NAV = """<nav class="uc-nav" aria-label="页面"><a href="/" {% if active == 'live' %}aria-current="page"{% endif %}>直播</a>
<a href="/recordings" {% if active == 'clips' %}aria-current="page"{% endif %}>录像</a>{% if wifi_enabled or active == "wifi" %}<a href="/wifi" {% if active == "wifi" %}aria-current="page"{% endif %}>无线网络</a>{% endif %}</nav>"""
_PLAY = """<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><path d="M5 2.5v11l8-5.5z"/></svg>"""

_LIVE_RECORD_JS = """
<script>
(() => {
  const form=document.getElementById('liveRecord');
  if (!form) return;
  const button=document.getElementById('recControl'), label=document.getElementById('recControlLabel');
  const note=document.getElementById('recLiveNote');
  let state='checking', busy=false, timer, generation=0;
  function render(value) {
    state=value.state;
    label.textContent={idle:'开始录制',starting:'停止录制',recording:'停止录制',finalizing:'正在保存'}[state] || '录制不可用';
    button.dataset.state=state;
    button.disabled=busy || !['idle','starting','recording'].includes(state);
    const sec=value.elapsed||0;
    const clock=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0');
    const message=state==='recording'?'正在录制 · '+clock:state==='starting'?'正在启动录像':state==='finalizing'?'正在保存到树莓派':value.message||'';
    note.dataset.state=state;
    if (note.textContent!==message) note.textContent=message;
  }
  async function poll(){
    clearTimeout(timer);
    const requestGeneration=++generation;
    try {
      const r=await fetch('/api/recordings/status',{cache:'no-store'});
      if(!r.ok) throw new Error();
      const result=await r.json();
      if(!busy&&requestGeneration===generation)render(result);
    } catch { if(!busy&&requestGeneration===generation)render({state:'offline'}); }
    if(requestGeneration===generation)timer=setTimeout(poll,1500);
  }
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    if(busy || !['idle','starting','recording'].includes(state)) return;
    busy=true;generation++;clearTimeout(timer);button.disabled=true;
    try {
      const action=state==='idle'?'start':'stop';
      const r=await fetch('/recordings/'+action,{method:'POST',body:new URLSearchParams(new FormData(form)),headers:{Accept:'application/json'}});
      const result=await r.json();
      if(!r.ok) throw new Error(result.error||'未提交，请重试');
      busy=false; render(result); poll();
    } catch (e) {
      busy=false;
      button.disabled=false; note.textContent=e.message || '操作失败';
      clearTimeout(timer);timer=setTimeout(poll,4500);
    }
  });
  poll();
})();
(() => {
  const form=document.getElementById('motionForm');
  if(!form)return;
  const button=document.getElementById('motionControl'), note=document.getElementById('motionNote');
  let enabled=false, busy=false, version=0;
  function render(data){
    enabled=data.enabled===true;
    button.disabled=busy||!data.available;
    button.setAttribute('aria-pressed',String(enabled));
    button.title=enabled?'关闭看家模式':'开启看家模式';
    const message=data.message||(data.recording?'正在安防录制':enabled?'看家已开启，相机在后台检测画面':'已关闭，不会自动录像');
    if(note.textContent!==message)note.textContent=message;
  }
  async function poll(){
    if(!busy){
      const v=version;
      try{
        const response=await fetch('/api/security',{cache:'no-store'});
        if(!response.ok)throw new Error();
        const data=await response.json();
        if(v===version&&!busy)render(data);
      }catch{if(v===version&&!busy){button.disabled=true;note.textContent='暂时无法读取看家状态';}}
    }
    setTimeout(poll,2000);
  }
  form.addEventListener('submit',async event=>{
    event.preventDefault();
    if(busy||button.disabled)return;
    busy=true;version++;button.disabled=true;
    const body=new URLSearchParams(new FormData(form));body.set('enabled',enabled?'0':'1');
    try{
      const response=await fetch('/api/security',{method:'POST',body});
      const data=await response.json();
      if(!response.ok)throw new Error(data.error||'未能切换看家模式');
      busy=false;render(data);
    }catch(error){busy=false;button.disabled=false;note.textContent=error.message;}
  });
  poll();
})();
</script>
"""

DASHBOARD_TEMPLATE = DASHBOARD_TEMPLATE.replace("</head>", _RECORD_CSS + "</head>").replace("</body>", _LIVE_RECORD_JS + "</body>")

# Navigation and toolbars share the same shell; video and settings remain opaque.
_MAC_ICON = {
    "photo": "M3 7h5l2-2h4l2 2h5v12H3z M15 13a3 3 0 1 1-6 0 3 3 0 0 1 6 0",
    "watch": "M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z M9 12l2 2 4-4",
    "live": "M4 6h10v12H4z M14 10l6-3v10l-6-3",
    "clips": "M4 7h16v12H4z M4 10h16 M8 4l4 3m2-3 4 3 M10 13l4 2-4 2z",
    "wifi": "M3 9a14 14 0 0 1 18 0M6 12a9 9 0 0 1 12 0m-9 3a4.5 4.5 0 0 1 6 0m-3 3v.05",
    "logout": "M11 5H5v14h6m-2-7h12m-4-4 4 4-4 4",
    "expand": "M9 4H4v5m11-5h5v5M4 15v5h5m11-5v5h-5",
    "dots": "M5 12h.01m7 0h.01m7 0h.01",
    "download": "M12 3v12m-4-4 4 4 4-4M5 16v4h14v-4",
    "trash": "M4 7h16m-10-3h4M6 7l1 13h10l1-13M10 10v6m4-6v6",
    "refresh": "M19 10a7 7 0 1 0-.2 5M19 5v5h-5",
}
def _symbol(key):
    return '<svg class="mac-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + _MAC_ICON[key] + '"/></svg>'

def _navlink(url, title, icon, active):
    cur = ' aria-current="page"' if active == icon else ''
    return '<a href="' + url + '"' + cur + '>' + _symbol(icon) + '<span>' + title + '</span></a>'

def _sidebar(active):
    return (
        '<aside class="mac-sidebar" aria-label="PiLens"><a class="mac-brand" href="/">' + _MARK +
        '<span><strong>PiLens</strong><small>本机摄像头</small></span></a><nav aria-label="主导航">' +
        '<div class="mac-group">监看</div>' + _navlink("/", "实时画面", "live", active) +
        '{% if config.get("PILENS_RECORDING_UI") %}' + _navlink("/recordings", "录像库", "clips", active) + '{% endif %}' +
        '{% if config.get("PILENS_WIFI_UI") %}<div class="mac-group">设备</div>' +
        _navlink("/wifi", "无线网络", "wifi", active) + '{% endif %}</nav>' +
        '<form class="mac-account" action="/logout" method="post">' + _CSRF +
        '<button type="submit" title="退出登录">' + _symbol("logout") +
        '<span>退出登录</span></button></form></aside>'
    )

_MAC_CSS = """
<style>
:root{
 color-scheme:light dark;
 --bg:#f5f6f8;--panel:#fff;--sub:#eff1f5;--ink:#191f2b;--muted:#545f71;--edge:#d8dee8;
 --accent:#175ec5;--primary:#175ec5;--on-primary:#fff;--sel:#e3edfc;--mint:#0c704c;--warn:#855000;--bad:#a42235;
 --glass:rgba(247,248,251,.94);--btn:#fff;--cast:0 4px 18px #182b4510;--bar-line:1px solid var(--edge);
 --video:#101319;--video-deck:#141a23;--video-edge:#2b3545;--radius:14px;
}
@media(prefers-color-scheme:dark){:root{
 --bg:#15181e;--panel:#20242d;--sub:#292f3b;--ink:#f1f4f9;--muted:#b3bfd1;--edge:#3c4658;
 --accent:#91bbff;--primary:#a3c9ff;--on-primary:#102644;--sel:#283e63;--mint:#88ddb3;--warn:#f0c981;--bad:#ff9fae;
 --glass:rgba(28,32,41,.95);--btn:#262c37;--cast:0 5px 20px #0003;
}}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);margin:0;font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans CJK SC",sans-serif}
:where(button,input,select,summary,a){scroll-margin-block:80px}
a{color:var(--accent)}
h1,h2,h3,p{margin:0}
h1{font-size:clamp(24px,2.5vw,32px);line-height:1.14;letter-spacing:-.032em;font-weight:740}
h2{font-size:15px;font-weight:680}
small,.muted{color:var(--muted)}
button,.button,select,input{font:inherit}
button,.button{min-height:40px;border:var(--bar-line);border-radius:9px;background:var(--btn);color:var(--ink);padding:6px 12px;gap:7px}
button:hover,.button:hover{background:var(--sub)}
button:disabled{cursor:default;color:var(--muted);opacity:.72}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.mac-icon{width:18px;height:18px;flex:none;vertical-align:middle}
.mac-app{width:min(1720px,100%);margin:auto;min-height:100dvh;display:grid;grid-template-columns:208px minmax(0,1fr);align-items:start}
.mac-sidebar{position:sticky;top:0;min-height:100dvh;display:flex;flex-direction:column;gap:28px;background:var(--glass);border-inline-end:var(--bar-line);padding:24px 14px 14px}
.mac-brand{display:flex;align-items:center;gap:10px;margin:0 4px;color:var(--ink);text-decoration:none;line-height:1.2}
.mac-brand strong{display:block;font-size:19px;letter-spacing:-.03em;font-weight:720}.mac-brand small{display:block;margin-top:4px;font-size:11px}
.mac-brand .mark,.identity .mark{color:#fff;background:#1762cf;border:1px solid #ffffff38;border-radius:12px;box-shadow:none}
.mac-brand .mark{width:38px;height:38px}.mac-brand .mark svg{width:23px;height:23px}
.mac-sidebar nav{display:grid;gap:5px}
.mac-group{color:var(--muted);font-size:11px;font-weight:650;padding:4px 9px}
.mac-group:not(:first-child){margin-top:11px}
.mac-sidebar nav a,.mac-account button{display:flex;min-height:42px;padding:7px 9px;gap:10px;align-items:center;border-radius:9px;color:var(--ink);text-decoration:none}
.mac-sidebar nav a .mac-icon{color:var(--accent)}
.mac-sidebar nav a[aria-current=page]{background:var(--sel);font-weight:680}
.mac-sidebar nav a[aria-expanded=true]:not([aria-current=page]){background:var(--sub);box-shadow:inset 0 0 0 1px var(--edge);font-weight:650}
.mac-sidebar nav a:hover:not([aria-current=page]):not([aria-expanded=true]),.mac-account button:hover{background:var(--sub)}
.mac-account{margin-top:auto}.mac-account button{width:100%;justify-content:flex-start;border:0;background:none;color:var(--muted)}
.mac-main{min-width:0;max-width:none;width:100%;margin:0;padding:25px clamp(16px,3vw,43px) 32px}
.mac-bar{display:flex;align-items:center;justify-content:space-between;gap:10px 15px;min-height:54px;margin-bottom:19px}
.mac-bar-title small{display:block;margin-top:5px;font-size:13px}.mac-actions{display:flex;gap:7px;align-items:center;flex-wrap:wrap}
.mac-actions form{margin:0}.mac-actions .icon-only,.live-utility .icon-only{width:40px;padding:0}
.mac-more{position:relative}.mac-more summary{width:40px;min-height:40px;display:grid;place-items:center;cursor:pointer;list-style:none;border:var(--bar-line);background:var(--btn);border-radius:9px}
.mac-more summary::-webkit-details-marker{display:none}
.mac-menu{z-index:6;position:absolute;right:0;top:calc(100% + 7px);width:170px;background:var(--panel);border:var(--bar-line);border-radius:10px;box-shadow:var(--cast);padding:5px}
.mac-menu button,.mac-menu a{width:100%;justify-content:flex-start;border:0;background:transparent}
.mac-menu button:hover,.mac-menu a:hover{background:var(--sub)}
.live-board{display:grid;grid-template-columns:minmax(0,1fr) minmax(220px,255px);gap:17px;align-items:start}
.mac-live{border:var(--bar-line);border-radius:var(--radius);background:var(--panel);box-shadow:none;overflow:visible;min-width:0}
.mac-live .viewport{border-radius:13px 13px 0 0;background:#0b0f16;aspect-ratio:4/3;max-height:min(69dvh,760px);min-height:180px}
.mac-live .viewport:fullscreen{max-height:none;border-radius:0}
.mac-live .overlay{background:#141b29;color:#fff;border-color:#4f5b71}
.live-strip{display:flex;align-items:center;justify-content:space-between;gap:9px;flex-wrap:wrap;padding:10px 12px}
.live-utility{display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.live-utility form{margin:0}
.live-utility .uc-rec{color:var(--on-primary);background:var(--primary);border:1px solid transparent;min-height:40px;font-weight:700}
.live-utility .uc-rec-dot{background:currentColor}.live-utility .uc-rec[data-state=starting],.live-utility .uc-rec[data-state=recording]{background:#9d263b;color:#fff}
.live-utility .uc-rec[data-state=recording] .uc-rec-dot{border-radius:2px}
.live-utility .uc-rec:disabled{opacity:.6}
.live-connection{display:flex;align-items:center;gap:5px 10px;flex-wrap:wrap;min-width:0}
.live-connection #feedState{font-size:12px;font-weight:650}
.live-connection #recLiveNote{font-size:11px;color:var(--muted);padding:0}
.live-connection #signIn{margin:0}
.mac-live #hint{padding:0 12px 8px;font-size:12px}.mac-live #hint:empty{display:none}
.live-inspector{display:grid;gap:11px;min-width:0}
.live-inspector .inspector-box{border:var(--bar-line);border-radius:var(--radius);background:var(--panel);padding:14px}
.inspector-heading{display:flex;gap:8px;align-items:center;margin-bottom:9px}.inspector-heading .mac-icon{color:var(--accent)}
.inspector-eyebrow{color:var(--muted);font-size:11px;letter-spacing:.045em}
.watch-row{display:flex;gap:9px;align-items:center;justify-content:space-between}
.watch-row p{margin-top:3px;font-size:12px}
.watch-row form{margin:0;flex:none}
.mac-watch{width:48px;min-height:42px;border:0;background:none;padding:6px 2px}
.mac-watch:hover{background:transparent}.mac-watch-track{position:relative;display:block;width:44px;height:25px;border-radius:20px;background:#788191;border:1px solid #637086}
.mac-watch-track::after{content:"";position:absolute;top:2px;left:2px;width:19px;height:19px;background:#fff;box-shadow:0 1px 3px #0004;border-radius:50%;transition:transform .16s ease}
.mac-watch[aria-pressed=true] .mac-watch-track{background:#1762cf;border-color:#1762cf}.mac-watch[aria-pressed=true] .mac-watch-track::after{transform:translateX(19px)}
#motionNote{min-height:31px;margin-top:9px;color:var(--muted);font-size:12px;line-height:1.4}
.mac-details summary{cursor:pointer;color:var(--ink);min-height:35px;padding:4px 0;font-weight:660}
.mac-details summary small{font-size:11px;margin-inline-start:4px}
.mac-details dl{padding:0}.mac-details .metric{padding:6px 0;font-size:11px;min-width:0}
.mac-details .side-note{padding:6px 0 0;font-size:11px}

.app-skip{position:fixed;z-index:25;top:8px;left:12px;transform:translateY(-150%);padding:9px 12px;border-radius:8px;background:var(--primary);color:var(--on-primary);text-decoration:none}
.app-skip:focus{transform:none}
.password-field{position:relative;display:flex;align-items:center;min-width:0}
.password-field input{min-width:0;width:100%;padding-inline-end:5.4rem!important}
.password-field button{position:absolute;inset-inline-end:5px;min-height:34px;padding:4px 8px;border:0;background:transparent;color:var(--accent);font-size:12px;font-weight:650}
.password-field button:hover{background:var(--panel)}
.mac-login .password-field input,.wifi-field .password-field input{color:var(--ink);background:var(--sub);border:var(--bar-line);border-radius:9px;min-height:44px;padding-block:8px;padding-inline-start:11px}
.mac-login .identity small{display:block;margin-top:3px}
.mac-login .error{color:var(--bad);padding:7px 10px;border-radius:8px;background:var(--sub);border-inline-start:3px solid var(--bad)}
.live-connection #recLiveNote[data-state=recording]{color:var(--bad);font-weight:630}
.live-connection #recLiveNote[data-state=finalizing]{color:var(--warn)}
.live-utility .uc-rec[data-state=offline],.live-utility .uc-rec[data-state=checking]{background:var(--sub);color:var(--muted);border:var(--bar-line)}
.mac-details .metric{font-size:12px}
#motionNote{min-height:1.4em}
.watch-row .muted{max-width:16em}
@media(max-width:760px){.live-strip{padding:10px}.live-utility{width:100%}.live-utility form{margin-inline-end:auto}.live-connection{padding-top:3px;border-top:var(--bar-line);min-height:29px}.mac-main{padding-inline:max(10px,env(safe-area-inset-left)) max(10px,env(safe-area-inset-right))}}

.mac-sr{position:absolute;width:1px;height:1px;clip-path:inset(50%);overflow:hidden;white-space:nowrap}
.mac-login{display:grid;place-items:center;background:var(--bg);padding:18px;min-height:100dvh}
.mac-login main{width:min(100%,395px);padding:27px;border:var(--bar-line);border-radius:20px;background:var(--panel);box-shadow:var(--cast)}
.mac-login h1{font-size:25px}.mac-login form{margin-top:22px;gap:9px}
.mac-login label{font-size:13px;font-weight:680}
.mac-login input[type=password],.wifi-field :is(input:not([type=checkbox]),select){background:var(--sub);color:var(--ink);border:var(--bar-line);border-radius:9px;min-height:44px;padding:8px 11px;min-width:0;width:100%}
.mac-login .primary,.mac-primary{background:var(--primary);color:var(--on-primary);border:1px solid transparent;font-weight:670;min-height:44px}
.mac-login .primary:hover,.mac-primary:hover{background:var(--primary);filter:brightness(.94)}
.mac-login .primary{margin-top:6px;width:100%}
.uc-dialog{background:var(--panel);border:var(--bar-line);border-radius:var(--radius);box-shadow:0 15px 55px #0005}
.uc-dialog .danger{color:#fff;background:#a82f3b}
.wifi-layout{max-width:900px;display:grid;grid-template-columns:minmax(0,1fr) minmax(210px,250px);gap:17px;align-items:start}
.wifi-panel,.wifi-guide{border:var(--bar-line);border-radius:var(--radius);background:var(--panel);padding:17px;min-width:0}
.wifi-panel-head{padding-bottom:12px;margin-bottom:12px;border-bottom:var(--bar-line)}
.wifi-panel-head p,.wifi-guide p,.wifi-help{font-size:12px;color:var(--muted);margin-top:6px}
.wifi-guide h2{display:flex;gap:7px;align-items:center}.wifi-guide .mac-icon{color:var(--accent)}
.wifi-guide ol{padding:0 0 0 19px;margin:9px 0 0;color:var(--muted);font-size:12px}.wifi-guide li+li{margin-top:5px}
.wifi-form{display:grid;gap:13px}
.wifi-field{display:grid;gap:5px;min-width:0;font-size:13px;font-weight:620}
.wifi-field[hidden]{display:none}
.wifi-pair{display:grid;grid-template-columns:1fr 1fr;gap:11px}
.wifi-check{min-height:40px;display:flex;align-items:center;gap:8px;font-size:13px;color:var(--muted)}
.wifi-check input{width:17px;height:17px;accent-color:var(--accent)}
.wifi-footer{display:flex;justify-content:flex-end;gap:8px;flex-wrap:wrap;padding-top:10px;border-top:var(--bar-line)}
.wifi-footer form{margin:0}
.wifi-message{color:var(--ink);padding:8px 10px;border-radius:8px;background:var(--sub);font-size:13px;margin-bottom:11px}.wifi-message[role=alert]{color:var(--bad);border:1px solid var(--bad)}
.wifi-facts{display:grid;gap:5px;padding:0 0 10px}.wifi-facts .metric{padding:5px 0;gap:10px}
.wifi-command{display:block;background:var(--sub);border-radius:7px;padding:8px;margin:8px 0;overflow-wrap:anywhere;white-space:normal}
.mac-mobile-logout{display:none!important}
.mac-embed .mac-main{padding:0}.mac-embed .mac-sidebar{display:none}
@media(max-width:1180px) and (min-width:761px){.mac-app{grid-template-columns:174px minmax(0,1fr)}.live-board{grid-template-columns:minmax(0,1fr) minmax(200px,219px);gap:12px}}
@media(max-width:1000px) and (min-width:761px){.live-board,.wifi-layout{grid-template-columns:minmax(0,1fr)}.live-inspector{grid-template-columns:1fr 1fr}}
@media(max-width:760px){
 .mac-app{display:block;padding:0 0 70px}
 .mac-main{padding:12px 10px 22px}.mac-bar{margin-bottom:12px}.mac-bar h1{font-size:24px}.mac-bar-title small{font-size:12px}
 .mac-sidebar{position:fixed;z-index:3;top:auto;inset:auto 0 0;min-height:0;padding:4px 8px max(5px,env(safe-area-inset-bottom));border:0;border-top:var(--bar-line);background:var(--glass);backdrop-filter:blur(12px)}
 .mac-sidebar nav{display:flex;gap:6px}.mac-sidebar nav a{flex:1;min-height:49px;flex-direction:column;justify-content:center;gap:0;font-size:11px;padding:4px 2px}
 .mac-brand,.mac-group,.mac-account{display:none}.mac-mobile-logout{display:block!important}
 .live-board,.wifi-layout{display:flex;flex-direction:column;gap:11px}.live-board>* ,.wifi-layout>*{width:100%}
 .mac-live .viewport{max-height:54dvh;min-height:150px}
 .live-strip{padding:8px;gap:7px}.live-utility{gap:6px}.live-utility .icon-only,.mac-more summary{width:44px;min-height:44px}.live-utility .uc-rec{min-height:44px}
 .live-connection{order:2;width:100%}.mac-details summary{min-height:37px}
 .mac-embed .mac-app{padding:0}
 .wifi-pair{grid-template-columns:1fr}
 .wifi-footer .mac-primary{width:100%}
}
@media(prefers-reduced-transparency:reduce),(prefers-contrast:more){.mac-sidebar,.mac-dock-bar{backdrop-filter:none;background:var(--panel)}}
@media(prefers-reduced-motion:reduce){.mac-watch-track::after{transition:none}}
</style>
"""

def _apply_shell(markup, section, body_class=""):
    from re import sub
    markup = sub(r'<header class="(?:top|uc-header)">.*?</header>', "", markup, count=1, flags=16)
    markup = sub(r'<nav class="uc-nav".*?</nav>', "", markup, count=1, flags=16)
    markup = sub(r'<body><main class="(?:shell|uc-shell)">', '<body class="' + body_class + '"><a class="app-skip" href="#appMain">跳到主要内容</a><div class="mac-app">' +
                 _sidebar(section) + '<main id="appMain" class="mac-main" tabindex="-1">', markup, count=1)
    markup = markup.replace("</main>", "</main></div>", 1)
    return markup.replace("</head>", _MAC_CSS + "</head>", 1)


def _apply_live(markup):
    from re import search, sub
    record = search(r'{% if recording_enabled %}<form id="liveRecord".*?</form>{% endif %}', markup, flags=16).group()
    toolbar = '''<header class="mac-bar"><div class="mac-bar-title"><h1 id="preview-title">实时画面</h1><small>预览、录制与看家</small></div>
<form method="post" action="/logout" class="mac-mobile-logout">''' + _CSRF + '''<button type="submit" class="icon-only" aria-label="退出登录">''' + _symbol("logout") + '''</button></form></header>'''
    footer = '''<div class="live-strip"><div class="live-connection">
<div class="badge" id="feedState" role="status"><span class="dot" aria-hidden="true"></span><span id="feedLabel">正在连接</span></div>
<p id="recLiveNote" role="status"></p><a id="signIn" class="button" href="/login" hidden>重新登录</a></div>
<div class="live-utility" aria-label="画面操作">''' + record + '''
<a class="button icon-only" href="/snapshot.jpg" target="_blank" rel="noopener" aria-label="打开快照" title="打开快照">''' + _symbol("photo") + '''</a>
<button class="icon-only" id="fullscreen" type="button" title="全屏" aria-label="全屏">''' + _symbol("expand") + '''</button>
<details class="mac-more" id="previewMore"><summary aria-label="更多画面操作" title="更多画面操作">''' + _symbol("dots") + '''</summary><div class="mac-menu">
<button id="rotate" type="button">旋转 90°</button><button id="mirror" type="button" aria-pressed="false">镜像</button>
<button id="reconnect" type="button">重新连接</button>
</div></details></div></div>'''
    watch = '''{% if motion_enabled %}<section class="inspector-box" aria-labelledby="watchTitle"><div class="inspector-heading">''' + _symbol("watch") + '''<span class="inspector-eyebrow">录像自动化</span></div>
<div class="watch-row"><div><h2 id="watchTitle">看家模式</h2><p class="muted">画面明显变化时录像</p></div>
<form id="motionForm">''' + _CSRF + '''<button id="motionControl" class="mac-watch" type="submit" aria-label="看家模式" aria-pressed="false" aria-describedby="motionNote" disabled><span class="mac-watch-track" aria-hidden="true"></span></button></form></div>
<p id="motionNote" role="status">正在读取看家状态</p></section>{% endif %}'''
    markup = sub(r'<div class="panel-title"><h2 id="preview-title">.*?</div></div>', '', markup, count=1, flags=16)
    markup = sub(r'<div class="controls".*?</div>\s*<p class="hint" id="recLiveNote" role="status"></p>', lambda _: footer, markup, count=1, flags=16)
    markup = markup.replace('<div class="grid"><section class="panel" aria-labelledby="preview-title">', toolbar +
                            '<div class="live-board"><section class="panel mac-live" aria-labelledby="preview-title">', 1)
    markup = markup.replace('<aside class="panel" aria-labelledby="status-title">', '<aside class="live-inspector" aria-label="设备控制">' + watch +
                            '<details class="mac-details inspector-box" aria-labelledby="status-title">', 1)
    markup = markup.replace('<div class="panel-title"><h2 id="status-title">设备状态</h2><small id="update">等待更新</small></div>',
                            '<summary id="status-title">设备状态 <small id="update">等待更新</small></summary>', 1)
    markup = markup.replace('</aside></div></main>', '</details></aside></div></main>', 1)
    script = """<script>
const moreMenu=document.getElementById('previewMore');
moreMenu.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();moreMenu.open=false;moreMenu.querySelector('summary').focus();}});
document.addEventListener('pointerdown',e=>{if(!moreMenu.contains(e.target))moreMenu.open=false;});
</script>"""
    return _apply_shell(markup.replace("</body>",script+"</body>",1), "live", "mac-monitor")

def _apply_wifi():
    head = '''<header class="mac-bar"><div class="mac-bar-title"><h1>无线网络</h1><small>配置这台 PiLens 的网络连接</small></div>
<div class="mac-actions"><a class="button icon-only" href="/wifi" title="刷新状态" aria-label="刷新状态">''' + _symbol("refresh") + '''</a>
<form method="post" action="/logout" class="mac-mobile-logout">''' + _CSRF + '''<button type="submit" class="icon-only" aria-label="退出登录">''' + _symbol("logout") + '''</button></form></div></header>'''
    content = '''
{% set trial = status.state in ['connecting','ready','queued'] %}
<div class="wifi-layout"><section class="wifi-panel" aria-labelledby="wifi-panel-title"><header class="wifi-panel-head">
<h2 id="wifi-panel-title">{% if status.state == 'ready' %}等待确认新网络{% elif trial %}正在试连{% else %}连接新 Wi-Fi{% endif %}</h2>
<p>{% if trial %}确认后才会保存；超时会自动退回原网络。{% else %}先试连，再确认保存。{% endif %}</p></header>
{% for alert in get_flashed_messages() %}<p role="status" class="wifi-message">{{ alert }}</p>{% endfor %}
{% if status.error or status.last_error %}<p role="alert" class="wifi-message">{{ status.error or status.last_error }}</p>{% endif %}
{% if trial %}
<dl class="wifi-facts">{% if status.ssid %}<div class="metric"><dt>目标网络</dt><dd>{{ status.ssid }}</dd></div>{% endif %}
{% if status.remaining is defined %}<div class="metric"><dt>剩余确认时间</dt><dd>约 {{ status.remaining }} 秒</dd></div>{% endif %}</dl>
<p class="wifi-help">在手机或电脑上连到新网络，再打开 PiLens 确认。</p>
<div class="wifi-footer">
{% if status.state != 'queued' %}<form method="post" action="/wifi/rollback">''' + _CSRF + '''<button type="submit">退回原网络</button></form>{% endif %}
{% if status.state == 'ready' %}<form method="post" action="/wifi/confirm">''' + _CSRF + '''<button class="mac-primary" type="submit">确认并保存</button></form>{% endif %}
</div>
{% elif not status.error and safe %}
<form id="wifiChange" class="wifi-form" method="post" action="/wifi/start">''' + _CSRF + '''
<div class="wifi-pair"><label class="wifi-field">网络名称（SSID）<input name="ssid" maxlength="32" required autocomplete="off"></label>
<label class="wifi-field">安全类型<select name="security" id="wifiSecurity"><option value="wpa-psk">WPA / WPA2 个人</option><option value="sae">WPA3 个人</option><option value="open">开放网络</option></select></label></div>
<div id="wifiPasswordLabel" class="wifi-field"><label for="wifiPassword">Wi-Fi 密码</label><div class="password-field"><input id="wifiPassword" name="password" type="password" autocomplete="new-password" maxlength="64" required><button type="button" data-peek-password="wifiPassword" aria-label="显示或隐藏 Wi-Fi 密码" aria-pressed="false" aria-controls="wifiPassword">显示</button></div></div>
<label class="wifi-check"><input name="hidden" type="checkbox">这是隐藏网络</label>
{% if plain_http %}<p class="wifi-help">当前使用 HTTP。仅在可信局域网中输入密码。</p>{% endif %}
<div class="wifi-footer"><button type="submit" class="mac-primary">试连新网络</button></div></form>
<dialog id="wifiTrialDialog" class="uc-dialog" aria-labelledby="wifiTrialTitle"><h2 id="wifiTrialTitle">试连这个网络？</h2>
<p>网页和直播会暂时断开，设备仍会录像。请连接新网络，并在 3 分钟内确认。</p>
<footer><button id="wifiTrialCancel" type="button" autofocus>取消</button><button id="wifiTrialContinue" class="mac-primary" type="button">开始试连</button></footer></dialog>
<script>
(() => {
 const form=document.querySelector('#wifiChange'), dialog=document.querySelector('#wifiTrialDialog'), security=document.querySelector('#wifiSecurity'), pass=document.querySelector('#wifiPassword');
 let confirmed=false;
 function updateSecurity(){const open=security.value==='open';pass.disabled=open;pass.required=!open;if(open){pass.value='';pass.type='password';const peek=document.querySelector('[data-peek-password=wifiPassword]');peek.setAttribute('aria-pressed','false');peek.textContent='显示';}document.querySelector('#wifiPasswordLabel').hidden=open;}
 security.addEventListener('change',updateSecurity);updateSecurity();
 form.addEventListener('submit',e=>{
   if(confirmed){confirmed=false;return;}
   if(typeof dialog.showModal!=='function'){if(!confirm('试连会暂时断开当前连接，确认继续？'))e.preventDefault();return;}
   e.preventDefault();dialog.showModal();
 });
 document.querySelector('#wifiTrialCancel').addEventListener('click',()=>dialog.close());
 document.querySelector('#wifiTrialContinue').addEventListener('click',()=>{dialog.close();confirmed=true;try{form.requestSubmit();}finally{confirmed=false;}});
})();
</script>

<script>
document.querySelectorAll('[data-peek-password]').forEach(button=>{
    const input=document.getElementById(button.dataset.peekPassword);
    if(!input)return;
    button.addEventListener('click',()=>{
        const show=input.type==='password';
        input.type=show?'text':'password';
        button.setAttribute('aria-pressed',String(show));
        button.textContent=show?'隐藏':'显示';
    });
});
</script>

{% elif not status.error %}
<p class="wifi-help">当前是普通 HTTP。请通过 HTTPS 或 SSH 转发打开此页，再填写 Wi-Fi 密码。</p>
<code class="wifi-command">ssh -N -L 127.0.0.1:19001:127.0.0.1:9001 用户名@设备地址</code>
<a href="http://127.0.0.1:19001/wifi">打开本机安全入口</a><p class="wifi-help">保持终端打开；如果设备使用其他端口，请替换命令中的 9001。</p>
{% endif %}</section>
<aside class="wifi-guide" aria-labelledby="wifiGuideTitle"><h2 id="wifiGuideTitle">''' + _symbol("wifi") + '''切换后怎么连回来</h2>
<ol><li>电脑或手机连到新 Wi-Fi。</li><li>重新打开 PiLens，点「确认并保存」。</li></ol>
<p>找不到设备时，在新路由器的设备列表查找，或试用原来的 <code>.local</code> 主机名。</p></aside></div>'''
    markup = _HEAD + "<title>无线网络 · PiLens</title>" + _BASE + _RECORD_CSS + "</head><body><main class='uc-shell'>" + head + content + "</main></body></html>"
    return _apply_shell(markup.replace("<main class='uc-shell'>", '<main class="uc-shell">', 1), "wifi", "mac-network")

DASHBOARD_TEMPLATE = _apply_live(DASHBOARD_TEMPLATE)
WIFI_TEMPLATE = _apply_wifi()
LOGIN_TEMPLATE = LOGIN_TEMPLATE.replace("<body>", '<body class="mac-login">', 1).replace("</head>", _MAC_CSS + "</head>", 1)

_DOCK = """
<dialog id="recordingsDock" class="mac-dock" aria-labelledby="dockTitle">
  <header class="mac-dock-bar">
    <h2 id="dockTitle">""" + _symbol("clips") + """录像库</h2>
    <div class="mac-actions">
      <a class="button" href="/recordings" target="_blank" rel="noopener" title="在新标签页打开录像库">独立打开</a>
      <button type="button" class="mac-dock-close" id="closeRecordingsDock" title="关闭录像库" aria-label="关闭录像库">×</button>
    </div>
  </header>
  <iframe id="recordingsFrame" title="录像库回看面板" referrerpolicy="same-origin"></iframe>
</dialog>
"""
_DOCK_CSS = """
<style>

/* Modeless so the monitor behind it remains interactive. */
.mac-dock{position:fixed;left:auto;top:clamp(72px,12dvh,110px);right:clamp(12px,3vw,40px);bottom:auto;margin:0;z-index:8;width:min(770px,calc(100vw - 26px));max-width:none;max-height:none;padding:0;color:var(--ink);border:var(--bar-line);background:var(--panel);border-radius:var(--radius);overflow:hidden;box-shadow:0 18px 52px #0004,0 2px 8px #0002}
.mac-dock:not([open]){display:none}
.mac-dock-bar{backdrop-filter:blur(14px);display:flex;align-items:center;justify-content:space-between;gap:8px;padding:9px 12px;border-bottom:var(--bar-line);background:var(--glass);cursor:grab;touch-action:none}
.mac-dock-bar:active{cursor:grabbing}
.mac-dock-bar h2{display:flex;align-items:center;gap:8px}
.mac-dock-bar .mac-icon{color:var(--accent)}
.mac-dock .mac-dock-close{width:35px;min-height:35px;border-radius:50%;padding:0;font-size:21px;line-height:1;font-weight:400}
.mac-dock iframe{display:block;width:100%;height:clamp(200px,var(--archive-content,400px),min(66dvh,640px));border:0;background:var(--panel)}
@media(max-width:760px){
 .mac-dock{left:8px;right:8px;top:auto;bottom:max(68px,calc(env(safe-area-inset-bottom) + 60px));width:auto}
 .mac-dock iframe{height:clamp(175px,var(--archive-content,385px),61dvh)}
 .mac-dock-bar{cursor:default;touch-action:auto}
}
body.mac-embed .mac-app{display:block;margin:0;padding:0;min-height:unset}
body.mac-embed .mac-sidebar{display:none}
body.mac-embed .mac-main{padding:9px}
body.mac-embed .mac-bar{top:0;margin:0 0 8px;min-height:auto;box-shadow:none;padding:7px 10px}
body.mac-embed h1{font-size:14px}
body.mac-embed .mac-bar-title small,body.mac-embed .mac-mobile-logout{display:none!important}
body.mac-embed .uc-layout{display:flex;flex-direction:column;gap:8px}
body.mac-embed .uc-layout>*{width:100%}
body.mac-embed .uc-player{order:0}
body.mac-embed .uc-list{order:1}
body.mac-embed .uc-player video{max-height:215px;aspect-ratio:16/9}
body.mac-embed .uc-player-head,body.mac-embed .uc-list-head,body.mac-embed .uc-actions{padding:7px 10px}
</style>
"""
_DOCK_JS = """
<script>
(() => {
  const pane=document.getElementById('recordingsDock');
  if(!pane || typeof pane.show!=='function') return;
  const frame=document.getElementById('recordingsFrame'), close=document.getElementById('closeRecordingsDock');
  const trigger=document.querySelector('[data-open-recordings]');
  if(!trigger) return;
  function hide() {
    if(!pane.open) return;
    pane.close();
    trigger.setAttribute('aria-expanded','false');
    frame.removeAttribute('src'); // stops playback in the dock; does not touch the live <img>
    trigger.focus({preventScroll:true});
  }
  trigger.addEventListener('click',e=>{
    if(e.button!==0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if(pane.open){hide();return;}
    pane.show();
    trigger.setAttribute('aria-expanded','true');
    if(!frame.hasAttribute('src')) frame.src='/recordings?embed=1';
    close.focus({preventScroll:true});
  });
  close.addEventListener('click',hide);
  const grip=pane.querySelector('.mac-dock-bar');
  let drag=null;
  grip.addEventListener('pointerdown',e=>{
    if(!e.isPrimary||e.pointerType!=='mouse'||e.button!==0||e.target.closest('a,button')||window.innerWidth<=760)return;
    const rect=pane.getBoundingClientRect();
    drag={id:e.pointerId,x:e.clientX-rect.left,y:e.clientY-rect.top};
    grip.setPointerCapture(e.pointerId);
  });
  grip.addEventListener('pointermove',e=>{
    if(!drag||e.pointerId!==drag.id)return;
    const x=Math.max(6,Math.min(window.innerWidth-pane.offsetWidth-6,e.clientX-drag.x));
    const y=Math.max(6,Math.min(window.innerHeight-pane.offsetHeight-6,e.clientY-drag.y));
    Object.assign(pane.style,{left:x+'px',top:y+'px',right:'auto',bottom:'auto'});
  });
  grip.addEventListener('lostpointercapture',()=>{drag=null;});
  window.addEventListener('resize',()=>{['top','left','right','bottom'].forEach(k=>pane.style.removeProperty(k));});
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&!e.defaultPrevented&&!document.querySelector('#previewMore[open]')) hide();
  });
  window.addEventListener('message',e=>{
    if(e.origin!==window.location.origin || e.source!==frame.contentWindow) return;
    if(e.data==='pilens:close-recordings-dock') hide();
    if(e.data?.type==='pilens:archive-size' && Number.isFinite(e.data.height))
       pane.style.setProperty('--archive-content',Math.max(175,Math.min(1800,e.data.height))+'px');
  });
})();
</script>
"""
_DOCK_CHILD_JS = """
<script>
if(window.parent!==window){
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&!e.defaultPrevented&&!document.querySelector('dialog[open]'))
      window.parent.postMessage('pilens:close-recordings-dock',window.location.origin);
  });
  const content=document.getElementById('appMain');
  if(content && typeof ResizeObserver!=='undefined'){
    let previous=0;
    new ResizeObserver(()=>{
      const height=Math.ceil(content.getBoundingClientRect().height);
      if(height>0&&height!==previous){previous=height;window.parent.postMessage({type:'pilens:archive-size',height},window.location.origin);}
    }).observe(content);
  }
}
</script>
"""
DASHBOARD_TEMPLATE = DASHBOARD_TEMPLATE.replace(
    '<a href="/recordings">', '<a href="/recordings" target="_blank" rel="noopener" data-open-recordings aria-controls="recordingsDock" aria-expanded="false">', 1
).replace(
    '</aside></div></main>', '</aside></div>' + _DOCK + '</main>', 1
).replace("</head>", _DOCK_CSS + "</head>", 1).replace("</body>", _DOCK_JS + "</body>", 1)

# Shared by the floating viewer and the standalone archive. Only the list is
# refreshed when a new recording is finalized; the media element stays mounted.
_LIBRARY_CSS = """
<style>
.archive{display:grid;grid-template-columns:minmax(148px,35%) minmax(0,1fr);gap:0;border:var(--bar-line);border-radius:13px;overflow:clip;background:var(--panel);min-width:0}
.archive-list{padding:0;border-right:var(--bar-line);background:var(--sub);min-width:0}
.archive-list-head{display:flex;align-items:center;justify-content:space-between;gap:6px;padding:10px 10px 7px}
.archive-icon-button{width:32px;min-height:31px;padding:0;border-radius:8px}
.archive-icon-button .mac-icon{width:16px;height:16px}
.archive-summary{display:block;color:var(--muted);padding:0 10px 7px;font-size:11px}
.archive-rows{list-style:none;margin:0;padding:0 6px 6px;max-height:440px;overflow:auto}
.archive-rows button{border:0;width:100%;text-align:left;justify-content:flex-start;background:transparent;border-radius:8px;padding:7px;gap:7px;min-height:42px}
.archive-rows button:hover,.archive-rows button[aria-current=true]{background:var(--sel)}
.archive-rows .label{display:grid;gap:0;min-width:0}
.archive-rows time{line-height:1.22;font-weight:650;font-variant-numeric:tabular-nums}
.archive-rows small{white-space:nowrap;font-size:10px}
.archive-rows .archive-clip-icon{width:23px;height:23px;display:grid;place-items:center;border-radius:5px;background:var(--panel);color:var(--accent);flex:none}
.archive-rows .archive-clip-icon .mac-icon{width:13px;height:13px}
.archive-rows .archive-none{padding:14px 6px;color:var(--muted);font-size:12px}
.archive-pages{padding:0 7px 8px;display:flex;gap:4px;align-items:center;justify-content:space-between}
.archive-pages button{min-height:29px;padding:3px 7px;font-size:11px}
.archive-detail{min-width:0;display:flex;flex-direction:column}
.archive-detail h2{font-size:14px;overflow-wrap:anywhere}
.archive-detail-head{padding:10px 12px 8px;display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;align-items:flex-start}
.archive-detail-head h2 small{display:block;font-size:11px;font-weight:400;margin-top:2px}
.archive-detail video{display:block;width:100%;max-height:460px;aspect-ratio:4/3;background:#08090a;border:0;border-radius:0;object-fit:contain}
.archive-empty{display:grid;place-content:center;justify-items:center;text-align:center;gap:6px;color:var(--muted);padding:20px;min-height:168px}
.archive-empty .mac-icon{width:27px;height:27px;color:var(--accent)}
.archive-empty p{font-size:12px}
.archive-actions{display:flex;gap:6px;align-items:center}
.archive-actions .button{min-height:31px;font-size:12px;padding:4px 7px}
.archive-delete{color:var(--bad);min-height:31px}
.archive-note{color:var(--muted);min-height:24px;padding:5px 11px;font-size:11px}
.archive-note:empty{display:none}
.archive-status{padding:3px 10px;color:var(--muted);font-size:11px}
.archive [hidden],dialog [hidden]{display:none!important}
body.mac-embed .archive{border:0;border-radius:0}
body.mac-embed .mac-main{padding:0}
body.mac-embed .archive-standalone-head{display:none}
body.mac-embed .archive-detail video{max-height:345px}
body.mac-embed .archive-rows{max-height:350px}
@media(max-width:510px){
 .archive{display:flex;flex-direction:column}
 .archive-detail{order:-1}.archive-list{border-right:0;border-top:var(--bar-line)}
 .archive-detail video,body.mac-embed .archive-detail video{aspect-ratio:16/9;max-height:175px}
 .archive-rows,body.mac-embed .archive-rows{max-height:235px}
}


.archive{grid-template-columns:minmax(160px,29%) minmax(0,1fr);border-radius:16px}
.archive-list{background:var(--sub)}
.archive-list-head{padding:13px 13px 5px}.archive-list-head h2{font-size:14px}
.archive-summary{padding:0 13px 10px}.archive-rows{padding:0 8px 8px}
.archive-rows button{min-height:46px;padding:8px}
.archive-detail{background:var(--panel)}
.archive-playback{background:#101319;color:#f1f4f9}
.archive-detail-head{align-items:center;padding:10px 12px}
.archive-detail-head h2 small{color:#a9b4c5;margin-top:3px}
.archive-actions button,.archive-actions .button{min-height:36px;color:#eef3fb;background:#202631;border-color:#333d4c}
.archive-actions .archive-delete{color:#ff9aa8}
.archive-detail video,body.mac-embed .archive-detail video{aspect-ratio:16/9;max-height:clamp(165px,38dvh,375px);object-fit:contain;background:#0a0d11}
.archive-gap{min-height:clamp(219px,calc(38dvh + 54px),429px);display:grid;place-content:center;gap:5px;text-align:center;background:#0a0d11;color:#b2bdce;padding:14px}
.archive-gap strong{color:#eef4fc;font-weight:650}
.archive-empty{background:#0a0d11;color:#b2bdce}
.archive-timeline{min-width:0;background:#141a23;color:#eff4fb;padding:0 0 9px;border-top:1px solid #293343}
.archive-time-head,.archive-time-footer{display:flex;align-items:center;justify-content:space-between;gap:6px 10px;flex-wrap:wrap;padding:8px 12px}
.archive-time-head h3{margin:0;font-size:12px;color:#d3dceb;letter-spacing:.04em;font-weight:650}
.archive-time-day,.archive-time-tools{display:flex;align-items:center;gap:4px;min-width:0}
.archive-time-day input,.archive-time-tools select,.archive-time-head button,.archive-time-tools button{color:#e8eef8;border:1px solid #394655;background:#202936;border-radius:7px;padding:3px 7px;font:inherit;font-size:12px;min-height:34px;color-scheme:dark}
.archive-time-head button,.archive-time-tools button{min-width:33px;font-size:15px;line-height:1;padding:4px}
.archive-time-tools button:disabled{opacity:.35}
.archive-ruler{height:72px;position:relative;overflow:hidden;touch-action:pan-y;user-select:none;cursor:grab;outline-offset:-2px;background:#101620;border-block:1px solid #2b3545;isolation:isolate}
.archive-ruler[data-dragging=true]{cursor:grabbing}
.archive-ruler::before,.archive-ruler::after{content:"";position:absolute;inset:0 auto 0 0;width:22px;background:linear-gradient(90deg,#101620,transparent);z-index:1;pointer-events:none}
.archive-ruler::after{inset:0 0 0 auto;transform:scaleX(-1)}
.archive-ruler-track{position:absolute;inset:0;pointer-events:none}
.archive-ruler-lane{position:absolute;top:39px;left:0;right:0;height:17px;background:#1c2430}
.archive-ruler-span{position:absolute;top:40px;height:15px;min-width:2px;background:#518ee9;border-radius:3px;box-shadow:0 0 0 1px #91b9fc40 inset}
.archive-ruler-span[data-kind=motion]{background:#ed9b4a;box-shadow:0 0 0 1px #ffd49b4a inset}
.archive-ruler-tick{position:absolute;top:57px;height:5px;width:1px;background:#647488;color:#aab7ca}
.archive-ruler-tick.major{height:9px;background:#8594a9}
.archive-ruler-tick b{position:absolute;left:0;top:-32px;transform:translateX(-50%);color:#afbcd0;font-weight:500;font-size:10px;font-variant-numeric:tabular-nums;white-space:nowrap}
.archive-ruler-playhead{position:absolute;z-index:2;top:7px;bottom:2px;left:50%;width:2px;transform:translateX(-50%);background:#f4f7fe;box-shadow:0 0 0 1px #0e1521;pointer-events:none}
.archive-ruler-playhead output{position:absolute;left:1px;top:-4px;transform:translateX(-50%);background:#edf3fb;color:#132031;border-radius:5px;padding:2px 6px;font-size:11px;font-weight:750;font-variant-numeric:tabular-nums;line-height:16px}
.archive-time-footer{padding-bottom:0}
.archive-time-key{display:flex;gap:9px;margin:0;color:#aebbd0;font-size:10px;white-space:nowrap}
.archive-time-key i{display:inline-block;width:7px;height:7px;border-radius:2px;margin-inline-end:4px;background:#518ee9}
.archive-time-key i.motion{background:#ed9b4a}
.archive-time-result{padding:0 12px;margin:6px 0 0;color:#c1ccdc;font-size:11px;min-height:16px}
@media(max-width:510px){
 .archive-detail{order:-1}.archive-list{border-top:var(--bar-line)}
 .archive-detail video,body.mac-embed .archive-detail video{max-height:153px}
 .archive-detail-head{padding:7px 10px}.archive-timeline{padding-bottom:6px}
 .archive-time-head,.archive-time-footer{padding-inline:10px}
 .archive-gap{min-height:207px}
 .archive-time-head button,.archive-time-tools button{min-width:40px;min-height:40px}
 .archive-actions button,.archive-actions .button{min-height:40px}
}
</style>
"""
_LIBRARY_CSS += """
<style>
.archive-list-actions{display:flex;gap:4px;align-items:center}
.archive-loop-button{font-size:11px;padding:3px 6px;min-height:34px;white-space:nowrap}
.archive-loop-button[data-enabled=true]{color:var(--accent)}
#archiveLoopDialog select{min-height:38px;width:100%;margin-top:3px;padding:5px 9px;border:var(--bar-line);border-radius:8px;background:var(--sub);color:var(--ink)}
.archive-loop-check{display:flex;align-items:center;gap:7px;min-height:38px;color:var(--ink)}
.archive-loop-check input{width:16px;height:16px;flex:none;accent-color:var(--accent)}
.archive-loop-policy{padding:8px;background:var(--sub);border-radius:8px;margin:8px 0;font-size:12px}
.archive-loop-error{color:var(--bad)!important}

.archive-storage{margin:5px 9px 9px;padding:8px 8px 6px;border:var(--bar-line);border-radius:10px;background:var(--panel)}
.archive-storage-top{display:flex;align-items:baseline;justify-content:space-between;gap:4px;flex-wrap:wrap}
.archive-storage-top span:first-child{font-size:11px;font-weight:680}
.archive-storage-top span:last-child{font-size:11px;color:var(--muted);font-variant-numeric:tabular-nums}
.archive-loop-button{display:flex;justify-content:space-between;width:100%;margin-top:5px;padding:5px 6px;border:0;background:var(--sub);border-radius:7px;font-size:11px;min-height:36px}
.archive-loop-button [data-policy-state]{color:var(--muted);font-variant-numeric:tabular-nums}
.archive-loop-button[data-enabled=true]{color:var(--accent)}
.archive-loop-button[data-enabled=true] [data-policy-state]{color:inherit}
.archive-list .archive-summary{padding-bottom:5px}
.archive-list .archive-note:not(:empty){padding:5px 10px}
.archive-loop-current{color:var(--muted);font-size:12px}
.archive-loop-policy{line-height:1.48}
.archive-dialog-primary{min-height:44px}
.archive-date-field{display:flex;position:relative;align-items:center;color:#e8eef8;min-width:0}
.archive-date-field.is-formatted input{position:absolute;inset:0;opacity:0;width:100%;height:100%;cursor:pointer;padding:0}
.archive-date-field.is-formatted input::-webkit-calendar-picker-indicator{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer}
.archive-date-field.is-formatted span{display:inline-flex;gap:6px;align-items:center;justify-content:center;min-height:34px;padding:4px 6px;border:1px solid #394655;background:#202936;border-radius:7px;color:#e8eef8;font-size:11px;font-variant-numeric:tabular-nums}
.archive-date-field:focus-within{outline:2px solid #9ac1fc;outline-offset:3px;border-radius:7px}
.archive-media-warning{padding:9px 12px;display:flex;align-items:center;gap:8px;justify-content:space-between;border-bottom:var(--bar-line);color:#ffbbca;background:#2b202b;font-size:12px}
.archive-media-warning button{min-height:35px;font-size:11px}
.archive-ruler[aria-busy=true]{cursor:progress;color:#afbcd0}
body.mac-embed .app-skip{display:none}
@media(max-width:510px){.archive-storage{margin-bottom:6px}.archive-date-field.is-formatted span,.archive-loop-button{min-height:40px}}

@media(max-width:510px){.archive-loop-button{min-height:40px}}
</style>
"""
_LIBRARY_HTML = """
{% for alert in get_flashed_messages() %}<p class="archive-status" role="status">{{ alert }}</p>{% endfor %}
<div class="archive" id="archive" data-page="{{ page }}" data-revision="{{ revision }}"
     data-picked="{{ selected[0] if selected else '' }}" data-embed="{{ 1 if embed else 0 }}"
     data-csrf="{{ csrf_token }}">
  <aside class="archive-list" aria-label="录像列表">
    <div class="archive-list-head"><h2>录像片段</h2><button type="button" id="archiveRefresh" class="archive-icon-button" title="刷新录像" aria-label="刷新录像">""" + _symbol("refresh") + """</button></div>
    <span class="archive-summary" id="archiveSummary" data-count="{{ count }}">{{ count }} 段</span>
    <p class="archive-note" id="archiveListNotice" role="status"></p>
    <ul id="archiveRows" class="archive-rows">
    {% for name,date,size in entries %}
    <li><button type="button" data-file="{{ name }}" data-date="{{ date }}" data-size="{{ size }}"{% if selected and name==selected[0] %} aria-current="true"{% endif %}>
    <span class="archive-clip-icon">""" + _symbol("clips") + """</span><span class="label"><time>{{ date }}</time><small>{{ '安防录制' if name.endswith('-motion.mp4') else '手动录制' }} · {{ size }}</small></span></button></li>
    {% else %}<li class="archive-none">暂无录像</li>{% endfor %}
    </ul>
    <div class="archive-pages" id="archivePages" {% if not prev and not more %}hidden{% endif %}>
      <button type="button" id="archivePrevious" {% if not prev %}disabled{% endif %}>上一页</button>
      <span id="archivePageLabel">第 {{ page }} 页</span>
      <button type="button" id="archiveNext" {% if not more %}disabled{% endif %}>下一页</button>
    </div>
    <section class="archive-storage" aria-label="录像存储">
      <div class="archive-storage-top"><span>设备存储</span><span id="archiveFree">{{ ('可用 ' ~ free ~ ' GiB') if free is not none else '空间暂不可用' }}</span></div>
      <button type="button" id="archiveLoopControl" class="archive-loop-button" data-enabled="{{ 'true' if loop.enabled else 'false' }}" aria-haspopup="dialog" aria-controls="archiveLoopDialog"><span>循环设置</span><span data-policy-state>{{ ('循环 · ' ~ loop.limit_gib ~ ' GiB') if loop.enabled else '已关闭' }}</span></button>
    </section>
  </aside>
  <section class="archive-detail" aria-label="录像回看">
    <div class="archive-playback">
    <div id="archiveSelection" {% if not selected %}hidden{% endif %}>
      <div class="archive-detail-head">
        <h2 id="archiveTitle">{{ selected[1] if selected else '' }}<small id="archiveMeta">{% if selected %}{{ '安防录制' if selected[0].endswith('-motion.mp4') else '手动录制' }} · {{ selected[2] }}{% endif %}</small></h2>
        <div class="archive-actions">
          <a id="archiveDownload" class="button" href="{{ url_for('recording_media',name=selected[0],download=1) if selected else '#' }}">""" + _symbol("download") + """下载</a>
          <button id="archiveDelete" class="archive-icon-button archive-delete" type="button" title="删除所选录像" aria-label="删除所选录像">""" + _symbol("trash") + """</button>
        </div>
      </div>
      <div class="archive-media-warning" id="archiveMediaWarning" hidden><span role="status">此片段暂时无法播放。</span><button type="button" id="archiveRetryMedia">重试播放</button></div>
      <video id="archiveVideo" {% if selected %}src="{{ url_for('recording_media',name=selected[0]) }}"{% endif %} controls playsinline preload="metadata"></video>
    </div>
    <div id="archiveEmpty" class="archive-empty" {% if selected %}hidden{% endif %}>
      """ + _symbol("clips") + """<h2>还没有可回看的录像</h2><p>在直播页停止录制后，保存完成的录像会自动显示。</p>
    </div>
      <div class="archive-gap" id="archiveExpired" hidden><strong>这段录像已不在设备上</strong><span>请从列表或时间轴选择其他片段。</span></div>
      <div class="archive-gap" id="archiveGap" hidden><strong>这段时间没有录像</strong><span id="archiveGapText">拖动时间轴查看其他时刻</span></div>
    </div>
    <section class="archive-timeline" aria-labelledby="archiveTimeTitle">
      <div class="archive-time-head"><h3 id="archiveTimeTitle">时间轴</h3>
        <div class="archive-time-day">
          <button type="button" id="archiveDayBack" aria-label="前一天">‹</button>
          <label class="archive-date-field" id="archiveDateField"><span id="archiveDateLabel" aria-hidden="true" hidden>{{ timeline_day }}</span><input id="archiveDay" type="date" aria-label="录像日期" value="{{ timeline_day }}"></label>
          <button type="button" id="archiveDayNext" aria-label="后一天">›</button>
        </div>
      </div>
      <div class="archive-ruler" id="archiveRuler" tabindex="0" role="slider" aria-label="拖动时间轴或使用方向键选择录像时间" aria-valuemin="0" aria-valuemax="86399" aria-valuenow="0">
        <div id="archiveTimeTrack" class="archive-ruler-track" aria-hidden="true"><div class="archive-ruler-lane"></div></div>
        <div class="archive-ruler-playhead" aria-hidden="true"><output id="archiveTimeOut">00:00:00</output></div>
      </div>
      <div class="archive-time-footer">
        <div class="archive-time-tools">
          <button type="button" id="archivePriorClip" aria-label="上一段录像" title="上一段录像">⏮</button>
          <button type="button" id="archiveFollowingClip" aria-label="下一段录像" title="下一段录像">⏭</button>
          <select id="archiveZoom" aria-label="时间轴缩放">
            <option value="86400">全天</option><option value="7200">2 小时</option>
            <option value="1800">30 分钟</option><option value="300" selected>5 分钟</option>
            <option value="60">1 分钟</option><option value="15">15 秒</option>
          </select>
        </div>
        <div class="archive-time-key"><span><i></i>手动</span><span><i class="motion"></i>安防</span></div>
      </div>
      <p id="archiveTimeResult" class="archive-time-result" role="status">正在读取录像时间轴</p>
    </section>
    <p class="archive-note" id="archiveNotice" role="status"></p>
  </section>
</div>
<dialog id="archiveDeleteDialog" class="uc-dialog" aria-labelledby="archiveDeleteTitle">
  <h2 id="archiveDeleteTitle">删除这段录像？</h2><p id="archiveDeleteText">这段录像将从设备删除，无法恢复。</p>
  <footer><button type="button" id="archiveCancelDelete" autofocus>取消</button><button class="danger" type="button" id="archiveConfirmDelete">删除录像</button></footer>
</dialog>

<dialog id="archiveLoopDialog" class="uc-dialog" aria-labelledby="archiveLoopTitle">
  <h2 id="archiveLoopTitle">循环录像</h2>
  <p class="archive-loop-current" id="archiveLoopCurrent">当前：{% if loop.enabled %}按 {{ loop.limit_gib }} GiB 循环保留{% else %}不自动清理{% endif %}</p>
  <form id="archiveLoopForm">
    <label class="archive-loop-check"><input id="archiveLoopEnable" type="checkbox" {% if loop.enabled %}checked{% endif %}>启用循环录像</label>
    <label>录像容量上限<select id="archiveLoopLimit">
      {% for limit in loop_limits %}<option value="{{ limit }}" {% if limit == loop.limit_gib %}selected{% endif %}>{{ limit }} GiB</option>{% endfor %}
    </select></label>
    <div class="archive-loop-policy">开启后，录像超出上限或设备空间不足时，会先清理最旧的已保存片段（包括手动和安防录像）。设置保存后不会立即清理，下一次录制时生效。</div>
    <label class="archive-loop-check" id="archiveLoopAckRow"><input id="archiveLoopAck" type="checkbox">我理解被清理的录像无法恢复</label>
    <p id="archiveLoopError" class="archive-loop-error" role="alert" hidden></p>
    <footer><button type="button" id="archiveLoopCancel" autofocus>取消</button><button type="submit" class="mac-primary">保存设置</button></footer>
  </form>
</dialog>
<template id="archiveClipIcon">""" + _symbol("clips") + """</template>
"""
_LIBRARY_JS = """
<script>
(() => {
 const q=id=>document.getElementById(id), root=q('archive'), video=q('archiveVideo'), rows=q('archiveRows');
 const dialog=q('archiveDeleteDialog'), del=q('archiveConfirmDelete');
 let picked=root.dataset.picked, revision=root.dataset.revision, page=Number(root.dataset.page);
 let busy=false,t=null,noticeTimer=null,willDelete='',expired=false;
 const clipURL=(name)=>'/recordings/media/'+encodeURIComponent(name);
 const kind=(name)=>name.endsWith('-motion.mp4')?'安防录制':'手动录制';
 const valid=(name)=>/^\\d{8}-\\d{6}-[a-f0-9]{8}(?:-motion)?\\.mp4$/.test(name);
 function report(message,target='archiveNotice') {
   const el=q(target);el.textContent=message;
   if(target==='archiveListNotice'){clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>el.textContent='',4800);}
 }
 function setPicked(row){
   const name=row?row.dataset.file:'';
   if(name&&!valid(name))return;
   if(name!==picked){
     q('archiveMediaWarning').hidden=true;
     picked=name;
     if(picked) video.src=clipURL(picked);
     else {video.pause();video.removeAttribute('src');video.load();}
   }
   q('archiveSelection').hidden=!picked; q('archiveEmpty').hidden=!!picked;
   if(row){
     const title=q('archiveTitle'),meta=q('archiveMeta');
     title.replaceChildren(document.createTextNode(row.dataset.date),meta);meta.textContent=kind(name)+' · '+row.dataset.size;
     q('archiveDownload').href=clipURL(picked)+'?download=1';
     q('archiveDeleteText').textContent='「'+row.dataset.date+'」将从设备删除，无法恢复。';
   }
   for(const btn of rows.querySelectorAll('[data-file]')){
     if(picked&&btn.dataset.file===picked)btn.setAttribute('aria-current','true');
     else btn.removeAttribute('aria-current');
   }
 }
 function showExpired(){
   expired=true;
   setPicked(null);
   pending=null;follow=false;resume=false;
   q('archiveSelection').hidden=true;q('archiveEmpty').hidden=true;
   q('archiveGap').hidden=true;q('archiveExpired').hidden=false;
   report('当前片段已被移除','archiveListNotice');
 }
 video.addEventListener('error',()=>{if(picked&&!expired)q('archiveMediaWarning').hidden=false;});
 q('archiveRetryMedia').addEventListener('click',()=>{
   if(!picked||expired)return;
   q('archiveMediaWarning').hidden=true;video.load();
 });
 function replaceRows(data){
   const focusName=rows.contains(document.activeElement)?document.activeElement.dataset.file:'';
   const previous=rows.scrollTop;
   const next=document.createDocumentFragment();
   if(!data.entries.length){const li=document.createElement('li');li.className='archive-none';li.textContent='暂无录像';next.append(li);}
   for(const entry of data.entries){
     if(!valid(entry[0])) continue;
     const li=document.createElement('li'), btn=document.createElement('button');
     btn.type='button';[btn.dataset.file,btn.dataset.date,btn.dataset.size]=entry;
     const icon=document.createElement('span');icon.className='archive-clip-icon';
     icon.append(q('archiveClipIcon').content.cloneNode(true));
     const details=document.createElement('span');details.className='label';
     const date=document.createElement('time'),size=document.createElement('small');
     date.textContent=entry[1];size.textContent=kind(entry[0])+' · '+entry[2];details.append(date,size);btn.append(icon,details);li.append(btn);next.append(li);
   }
   rows.replaceChildren(next);
   rows.scrollTop=previous;
   const getRow=name=>Array.from(rows.querySelectorAll('[data-file]')).find(b=>b.dataset.file===name);
   if(focusName)(getRow(focusName)||q('archiveRefresh')).focus({preventScroll:true});
   const current=picked?getRow(picked):null;
   if(current)current.setAttribute('aria-current','true');
   else if(picked&&!data.selected_exists)showExpired();
   else if(!picked&&!expired){setPicked(rows.querySelector('[data-file]'));if(picked)syncFromList();}
   page=data.page;
   const summary=q('archiveSummary');
   summary.dataset.count=String(data.count);summary.textContent=data.count+' 段';
   q('archiveFree').textContent=data.free===null?'空间暂不可用':'可用 '+data.free+' GiB';
   q('archivePages').hidden=!(data.prev||data.more);
   q('archivePrevious').disabled=!data.prev;q('archiveNext').disabled=!data.more;
   q('archivePageLabel').textContent='第 '+page+' 页';
 }
 async function refresh(requestedPage=page,force=false,highlight=false){
   if(busy) return;
   busy=true;
   try{
     const params=new URLSearchParams({page:requestedPage,selected:picked});
     if(!force&&requestedPage===page)params.set('rev',revision);
     const response=await fetch('/api/recordings/library?'+params,{cache:'no-store'});
     if(response.status===304)return;
     if(response.status===401){report('登录已过期，请关掉录像库后重新登录。');return;}
     if(!response.ok)throw new Error();
     const data=await response.json(), changed=data.revision!==revision;
     const oldCount=Number(q('archiveSummary').dataset.count);
     const oldHead=rows.querySelector('[data-file]')?.dataset.file;
     const hadPicked=picked;
     revision=data.revision;replaceRows(data);
     if(changed||highlight)loadTimeline(highlight);
     if(!expired||!hadPicked){
       if(changed&&(data.count>oldCount||(page===1&&oldHead&&data.entries[0]?.[0]&&oldHead!==data.entries[0][0])))
         report('录像列表已更新','archiveListNotice');
       else if(highlight)report('列表已更新','archiveListNotice');
     }
   }catch{if(force)report('暂时无法更新录像列表，请重试。');}
   finally{busy=false;}
 }
 rows.addEventListener('click',e=>{
   const row=e.target.closest('button[data-file]');
   if(!row)return;
   setPicked(row);syncFromList();
   const date=row.dataset.date.slice(0,10);
   if(date!==day.value){day.value=date;syncDateLabel();loadTimeline(true);}
   if(window.innerWidth<=510)q('archiveSelection').scrollIntoView({block:'nearest'});
 });
 q('archivePrevious').addEventListener('click',()=>refresh(page-1,true));
 q('archiveNext').addEventListener('click',()=>refresh(page+1,true));
 q('archiveRefresh').addEventListener('click',()=>refresh(page,true,true));
 q('archiveDelete').addEventListener('click',()=>{if(picked){willDelete=picked;dialog.showModal();}});
 q('archiveCancelDelete').addEventListener('click',()=>dialog.close());
 del.addEventListener('click',async()=>{
   if(!valid(willDelete)||del.disabled)return;
   del.disabled=true;
   try{
     const response=await fetch('/recordings/delete/'+encodeURIComponent(willDelete),{
       method:'POST',headers:{Accept:'application/json'},body:new URLSearchParams({csrf_token:root.dataset.csrf})});
     if(!response.ok)throw new Error();
     dialog.close();setPicked(null);expired=false;report('已删除录像');if(!busy)await refresh(page,true);
   }catch{dialog.close();report('没能删除录像，请重新登录后再试。');}
   finally{del.disabled=false;willDelete='';}
 });



 const loopDialog=q('archiveLoopDialog'), loopButton=q('archiveLoopControl'), loopForm=q('archiveLoopForm');
 const loopEnable=q('archiveLoopEnable'), loopLimit=q('archiveLoopLimit'), loopAck=q('archiveLoopAck'), loopError=q('archiveLoopError');
 let loopConfig={enabled:loopButton.dataset.enabled==='true',limit_gib:Number(loopLimit.value)},loopSaving=false;
 function loopFormState(){
   loopLimit.disabled=!loopEnable.checked;
   q('archiveLoopAckRow').hidden=!loopEnable.checked;
   loopAck.required=loopEnable.checked;
 }
 loopButton.addEventListener('click',()=>{
   loopEnable.checked=loopConfig.enabled;loopLimit.value=String(loopConfig.limit_gib);
   loopAck.checked=false;loopError.hidden=true;loopFormState();loopDialog.showModal();
 });
 loopEnable.addEventListener('change',()=>{loopAck.checked=false;loopFormState();});
 loopLimit.addEventListener('change',()=>{loopAck.checked=false;});
 q('archiveLoopCancel').addEventListener('click',()=>loopDialog.close());
 loopForm.addEventListener('submit',async e=>{
   e.preventDefault();if(loopSaving)return;
   const submit=loopForm.querySelector('button[type=submit]');submit.disabled=true;loopSaving=true;loopError.hidden=true;
   try{
     const body=new URLSearchParams({csrf_token:root.dataset.csrf,enabled:loopEnable.checked?'1':'0',limit_gib:loopLimit.value,ack:loopAck.checked?'yes':'no'});
     const response=await fetch('/api/recordings/loop',{method:'POST',body});
     if(response.status===401||response.status===403)throw new Error('登录已过期，请重新登录');
     const data=await response.json();if(!response.ok)throw new Error(data.error||'未能保存');
     loopConfig=data;loopButton.dataset.enabled=String(data.enabled);
     loopButton.querySelector('[data-policy-state]').textContent=data.enabled?'循环 · '+data.limit_gib+' GiB':'已关闭';
     q('archiveLoopCurrent').textContent=data.enabled?'当前：按 '+data.limit_gib+' GiB 循环保留':'当前：不自动清理';
     loopDialog.close();
     report(data.enabled?'循环设置已保存，下次录像时生效':'循环录像已关闭','archiveListNotice');
   }catch(e){loopError.textContent=e.message||'保存失败，请稍后重试';loopError.hidden=false;}
   finally{loopSaving=false;submit.disabled=false;}
 });

 const day=q('archiveDay'), ruler=q('archiveRuler'), track=q('archiveTimeTrack'), zoom=q('archiveZoom');
 const prior=q('archivePriorClip'), following=q('archiveFollowingClip'), gap=q('archiveGap');
 let clips=[], timelineRevision='', timelineDay='', timelineSeq=0, pending=null;
 let needle=0, drag=null, paintFrame=0, wheelTimer=0, follow=true, resume=false, loading=true;
 const clamp=n=>Math.max(0,Math.min(86399,n));
 const timeText=(value)=>{const n=Math.round(clamp(value));return [Math.floor(n/3600),Math.floor(n/60)%60,n%60].map(x=>String(x).padStart(2,'0')).join(':');};
 const clipAt=(time)=>clips.findLast(c=>c.start<=time && c.end>time);
 const sayTime=(s)=>{const el=q('archiveTimeResult');if(el.textContent!==s)el.textContent=s;};
 const span=()=>Number(zoom.value)||300;
 const startOf=c=>Math.max(0,c.start);
 const previousClip=()=>clips.findLast(c=>c.name!==clipAt(needle)?.name&&startOf(c)<needle-1);
 const nextClip=()=>clips.find(c=>c.name!==clipAt(needle)?.name&&startOf(c)>needle+1);
 function element(cls,x){
   const el=document.createElement('span');el.className=cls;el.style.left=x.toFixed(2)+'px';return el;
 }
 function paint(){
   paintFrame=0;
   const w=ruler.clientWidth;if(!w)return;
   const windowSeconds=span(), first=needle-windowSeconds/2, last=needle+windowSeconds/2;
   const px=(s)=>(s-first)*w/windowSeconds;
   const frag=document.createDocumentFragment();frag.append(element('archive-ruler-lane',0));
   const intervals=[5,10,15,30,60,120,300,600,900,1800,3600,7200,14400,21600,43200];
   const target=windowSeconds*61/w, major=intervals.find(i=>i>=target)||43200;
   const minor=major/(major%5===0?5:2);
   for(let n=0;n<200;n++){
     const sec=(Math.max(0,Math.ceil(first/minor))+n)*minor;
     if(sec>last||sec>=86400)break;
     const isMajor=sec%major===0, x=px(sec);
     const tick=element('archive-ruler-tick'+(isMajor?' major':''),x);
     if(isMajor&&x>20&&x<w-20){
       const label=document.createElement('b');const t=timeText(sec);
       label.textContent=windowSeconds<=300?t:t.slice(0,5);tick.append(label);
     }
     frag.append(tick);
   }
   for(const clip of clips){
     if(clip.start>=last)break;
     if(clip.end<=first)continue;
     const a=Math.max(0,px(startOf(clip))), b=Math.min(w,px(clip.end));
     const el=element('archive-ruler-span',a);el.style.width=Math.max(1,b-a)+'px';el.dataset.kind=clip.kind;frag.append(el);
   }
   track.replaceChildren(frag);
   const t=timeText(needle);
   q('archiveTimeOut').textContent=t;
   ruler.setAttribute('aria-valuenow',String(Math.round(needle)));
   ruler.setAttribute('aria-valuetext',t+(clipAt(needle)?'，有录像':'，没有录像'));
   prior.disabled=loading||!previousClip();following.disabled=loading||!nextClip();
 }
 function setNeedle(time){needle=clamp(time);if(!paintFrame)paintFrame=requestAnimationFrame(paint);}
 function setGap(on, message=''){
   if(expired)return;
   q('archiveExpired').hidden=true;
   gap.hidden=!on;
   if(on)q('archiveGapText').textContent=message;
   q('archiveSelection').hidden=on||!picked;
   q('archiveEmpty').hidden=on||!!picked;
 }
 function commitTime(seconds, chosen){
   if(loading)return;
   expired=false;q('archiveExpired').hidden=true;
   const target=clamp(Math.round(seconds));
   setNeedle(target);
   const clip=chosen||clipAt(target), t=timeText(target);
   if(!clip){
     pending=null;follow=false;resume=resume||!video.paused;video.pause();
     setGap(true,'所选时刻 '+t+'，可以拖到蓝色或橙色片段');
     sayTime(t+' · 空白时段');return;
   }
   const play=resume||!video.paused, offset=Math.max(0,target-clip.start);
   pending=null;resume=false;follow=true;
   const same=picked===clip.name;
   if(!same){
     const proxy=document.createElement('button');
     Object.assign(proxy.dataset,{file:clip.name,date:clip.date,size:clip.size});
     setPicked(proxy);
   }
   setGap(false);
   function jump(){
      if(picked!==clip.name || !Number.isFinite(video.duration))return;
      video.currentTime=Math.min(offset,Math.max(0,video.duration-.05));
      if(play)video.play().catch(()=>{});
   }
   if(!same || video.readyState<1)pending={name:clip.name,jump};
   else jump();
   sayTime(t+' · '+kind(clip.name));
 }
 function syncFromList(){
   expired=false;pending=null;resume=false;follow=true;setGap(false);
   const clip=clips.find(c=>c.name===picked);
   if(clip){
     setNeedle(startOf(clip));sayTime(timeText(startOf(clip))+' · '+kind(clip.name));
   }
 }
 video.addEventListener('loadedmetadata',()=>{
   const task=pending; pending=null;
   if(task&&task.name===picked)task.jump();
 });
 video.addEventListener('timeupdate',()=>{
   if(drag||wheelTimer||pending||!follow||loading)return;
   const clip=clips.find(c=>c.name===picked);
   if(clip)setNeedle(clip.start+video.currentTime);
 });
 ruler.addEventListener('pointerdown',e=>{
   if(loading||!e.isPrimary||e.button!==0)return;
   drag={id:e.pointerId,x:e.clientX,y:e.clientY,time:needle,slop:false};
   ruler.setPointerCapture(e.pointerId);
 });
 ruler.addEventListener('pointermove',e=>{
   if(drag?.id!==e.pointerId)return;
   const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
   if(!drag.slop&&Math.abs(dx)>5&&Math.abs(dx)>=Math.abs(dy))drag.slop=true;
   if(drag.slop){
     ruler.dataset.dragging='true';
     setNeedle(drag.time-dx*span()/Math.max(1,ruler.clientWidth));
     sayTime(timeText(needle)+(clipAt(needle)?' · 松手定位':' · 当前无录像'));
   }
 });
 function stopDrag(e, cancel){
   if(drag?.id!==e.pointerId)return;
   const d=drag;drag=null;ruler.dataset.dragging='false';
   if(cancel){setNeedle(d.time);sayTime('横向拖动刻度，松手定位');return;}
   const dx=e.clientX-d.x, dy=e.clientY-d.y, rect=ruler.getBoundingClientRect();
   if(d.slop)commitTime(d.time-dx*span()/Math.max(1,rect.width));
   else if(Math.abs(dy)<7)commitTime(d.time+(e.clientX-rect.left-rect.width/2)*span()/Math.max(1,rect.width));
 }
 ruler.addEventListener('pointerup',e=>stopDrag(e,false));
 ruler.addEventListener('pointercancel',e=>stopDrag(e,true));
 ruler.addEventListener('lostpointercapture',e=>stopDrag(e,true));
 ruler.addEventListener('wheel',e=>{
   if(loading||drag||(!e.shiftKey&&Math.abs(e.deltaX)<=Math.abs(e.deltaY)))return;
   e.preventDefault();const delta=e.shiftKey&&!e.deltaX?e.deltaY:e.deltaX;
   setNeedle(needle+delta*(e.deltaMode===1?16:1)*span()/Math.max(1,ruler.clientWidth));
   clearTimeout(wheelTimer);wheelTimer=setTimeout(()=>{wheelTimer=0;commitTime(needle);},150);
 },{passive:false});
 ruler.addEventListener('keydown',e=>{
   const by=e.shiftKey?Math.max(5,span()/10):1;
   const values={ArrowLeft:needle-by,ArrowRight:needle+by,PageUp:needle-span()/2,PageDown:needle+span()/2,Home:0,End:86399};
   if(!(e.key in values))return;
   e.preventDefault();commitTime(values[e.key]);
 });
 prior.addEventListener('click',()=>{const c=previousClip();if(c)commitTime(startOf(c),c);});
 following.addEventListener('click',()=>{const c=nextClip();if(c)commitTime(startOf(c),c);});
 zoom.addEventListener('change',()=>setNeedle(needle));
 new ResizeObserver(()=>setNeedle(needle)).observe(ruler);
 const dateField=q('archiveDateField'), dateLabel=q('archiveDateLabel');
 function syncDateLabel(){dateLabel.textContent=day.value||'选择日期';}
 if(typeof day.showPicker==='function'){
   dateField.classList.add('is-formatted');dateLabel.hidden=false;syncDateLabel();
   day.addEventListener('click',e=>{try{day.showPicker();e.preventDefault();}catch(_){}});
 }
 function shiftDay(delta){
   if(!day.value)return;
   const d=new Date(day.value+'T12:00:00Z');
   d.setUTCDate(d.getUTCDate()+delta);
   day.value=d.toISOString().slice(0,10);syncDateLabel();loadTimeline(true);
 }
 q('archiveDayBack').addEventListener('click',()=>shiftDay(-1));
 q('archiveDayNext').addEventListener('click',()=>shiftDay(1));
 async function loadTimeline(force=false){
   if(!day.value)return;
   const requested=day.value, seq=++timelineSeq, switching=requested!==timelineDay;
   if(switching){loading=true;ruler.setAttribute('aria-busy','true');setNeedle(0);sayTime('正在读取 '+requested);}
   const params=new URLSearchParams({day:requested});
   if(!force&&!switching&&timelineRevision)params.set('rev',timelineRevision);
   try{
     const r=await fetch('/api/recordings/timeline?'+params,{cache:'no-store'});
     if(seq!==timelineSeq||day.value!==requested||r.status===304)return;
     if(!r.ok)throw new Error();
     const data=await r.json();
     if(seq!==timelineSeq||day.value!==requested)return;
     timelineDay=requested;timelineRevision=data.revision;clips=data.clips;loading=false;ruler.setAttribute('aria-busy','false');
     if(drag){setNeedle(needle);return;}
     if(switching){
       const same=clips.find(c=>c.name===picked);
       if(same){
         setNeedle(Math.max(0,same.start+video.currentTime));setGap(false);follow=true;
         sayTime('横向拖动刻度，松手定位');
       }else if(clips.length){video.pause();resume=false;commitTime(startOf(clips[0]),clips[0]);}
       else{
         follow=false;resume=false;pending=null;video.pause();setNeedle(0);
         if(picked)setGap(true,'这一天没有录像');
         sayTime('这一天没有录像，可切换日期');
       }
     }else{
       setNeedle(needle);
       if(!follow)setGap(!!picked,'拖动到蓝色或橙色片段即可回看');
     }
   }catch{
     if(seq===timelineSeq){loading=switching;ruler.setAttribute('aria-busy','false');sayTime('无法读取时间轴，请用列表顶部的按钮刷新');}
   }
 }
 day.addEventListener('change',()=>{syncDateLabel();loadTimeline(true);});
 loadTimeline();
 const poll=async()=>{await refresh();t=setTimeout(poll,1700);};
 poll();
 window.addEventListener('pagehide',()=>clearTimeout(t),{once:true});
})();
</script>
"""
RECORDINGS_TEMPLATE = _apply_shell(_HEAD + "<title>录像库 · PiLens</title>" + _BASE + _RECORD_CSS + _DOCK_CSS + _LIBRARY_CSS + """
</head><body><main class="uc-shell">
<header class="mac-bar archive-standalone-head"><div class="mac-bar-title"><h1>录像库</h1><small>按日期和时间回看设备上的片段</small></div></header>
""" + _LIBRARY_HTML + """
</main>""" + _LIBRARY_JS + _DOCK_CHILD_JS + "</body></html>", "clips")
RECORDINGS_TEMPLATE = RECORDINGS_TEMPLATE.replace(
    '<body class="">','<body class="{% if embed %}mac-embed{% endif %}">',1
)
