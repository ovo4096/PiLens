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
  let state='checking', busy=false, timer;
  function render(value) {
    state=value.state;
    label.textContent={idle:'开始录制',starting:'停止录制',recording:'停止录制',finalizing:'正在保存'}[state] || '录制不可用';
    button.dataset.state=state;
    button.disabled=busy || !['idle','starting','recording'].includes(state);
    const sec=value.elapsed||0;
    const clock=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0');
    const message=state==='recording'?'正在录制 · '+clock:state==='starting'?'正在启动录像':state==='finalizing'?'正在保存到树莓派':value.message||'';
    if (note.textContent!==message) note.textContent=message;
  }
  async function poll(){
    clearTimeout(timer);
    try {
      const r=await fetch('/api/recordings/status',{cache:'no-store'});
      if(!r.ok) throw new Error();
      if(!busy) render(await r.json());
    } catch { if(!busy) render({state:'offline'}); }
    timer=setTimeout(poll,1500);
  }
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    if(busy || !['idle','starting','recording'].includes(state)) return;
    busy=true;button.disabled=true;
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
    const message=data.message||(data.recording?'正在安防录制':enabled?'看家中 · 明显变化后自动录像':'看家模式关闭 · 开启后自动检测画面变化');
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

WIFI_TEMPLATE = _HEAD + "<title>无线网络 · PiLens</title>" + _BASE + _RECORD_CSS + """
<style>
.net-form{display:grid;gap:.9rem;max-width:460px;padding:16px}
.net-form label{display:grid;gap:.28rem;color:var(--muted)}
.net-form input:not([type=checkbox]),.net-form select{width:100%;padding:.58rem .7rem;background:#0d1721;border:1px solid #3a5163;color:var(--ink);border-radius:8px;font:inherit}
.net-form .check{display:flex;align-items:center;gap:.55rem}
.net-copy{padding:0 16px 16px;color:var(--muted)}
.net-copy p{margin:.55rem 0}
.net-copy code{overflow-wrap:anywhere;color:var(--ink)}
</style></head><body><main class="uc-shell">
<header class="uc-header"><div class="identity">""" + _MARK + """
<div><strong>PiLens</strong><p>设备管理</p></div></div>""" + _REC_NAV + """</header>
<div class="uc-title"><div><h1>无线网络</h1><p>试连后确认，才会保存新网络</p></div></div>
<section class="uc-player">
<div class="uc-player-head"><h2>{% if status.state in ['connecting','ready','queued'] %}正在试连{% else %}连接新 Wi-Fi{% endif %}</h2>
<a class="button" href="/wifi">刷新状态</a></div>
{% for alert in get_flashed_messages() %}<p role="status" class="uc-actions">{{ alert }}</p>{% endfor %}
{% if status.error or status.last_error %}<p role="alert" class="uc-actions">{{ status.error or status.last_error }}</p>{% endif %}
{% if status.state in ['connecting','ready','queued'] %}
<div class="net-copy">
{% if status.ssid %}<p>目标网络：<strong>{{ status.ssid }}</strong>，约剩 {{ status.remaining }} 秒</p>{% endif %}
<p>先让电脑或手机连上新网络，然后重新打开 PiLens 并确认。三分钟内未确认，树莓派会自动退回原网络。</p>
<p>设备地址可在新路由器的设备列表里查看，也可尝试用原来的 <code>.local</code> 主机名。</p></div>
<div class="uc-actions">
{% if status.state == 'ready' %}
<form method="post" action="/wifi/confirm">""" + _CSRF + """<button type="submit">确认并保存</button></form>{% endif %}
{% if status.state != 'queued' %}
<form method="post" action="/wifi/rollback">""" + _CSRF + """<button type="submit">退回原网络</button></form>{% endif %}</div>
{% elif not status.error and safe %}
<form id="wifiChange" class="net-form" method="post" action="/wifi/start">""" + _CSRF + """
<label>网络名称（SSID）<input name="ssid" maxlength="32" required autocomplete="off"></label>
<label>安全类型<select name="security" id="wifiSecurity"><option value="wpa-psk">WPA / WPA2 个人</option><option value="sae">WPA3 个人</option><option value="open">开放网络</option></select></label>
<label id="wifiPasswordLabel">Wi-Fi 密码<input id="wifiPassword" name="password" type="password" autocomplete="new-password" maxlength="64" required></label>
<label class="check"><input name="hidden" type="checkbox">这是隐藏网络</label>
<button type="submit">试连新网络</button>
</form><p class="net-copy">切换无线网络时，直播和网页会短暂断开，设备上的录像仍会继续。{% if plain_http %} 仅在可信网络使用。{% endif %}</p>
<script>
const security=document.querySelector('#wifiSecurity'), pass=document.querySelector('#wifiPassword');
security.addEventListener('change',()=>{const open=security.value==='open';pass.disabled=open;pass.required=!open;if(open)pass.value='';document.querySelector('#wifiPasswordLabel').hidden=open;});
document.querySelector('#wifiChange').addEventListener('submit',e=>{if(!confirm('试连会暂时断开当前连接，确认继续？'))e.preventDefault();});
</script>
{% elif not status.error %}
<div class="net-copy"><p>当前是普通 HTTP。为防止 Wi-Fi 密码被旁路读取，请通过 HTTPS 或 SSH 转发打开这个页面后再填写密码。</p>
<p>在电脑终端运行：</p><p><code>ssh -N -L 127.0.0.1:19001:127.0.0.1:9001 用户名@设备地址</code></p>
<p>保持终端打开，然后访问 <a href="http://127.0.0.1:19001/wifi">本机安全入口</a>。如果设备使用了其他端口，请替换命令中的 9001。</p></div>
{% endif %}</section></main></body></html>"""

# Navigation and toolbars share the same shell; video and settings remain opaque.
_MAC_ICON = {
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
        '<span><strong>PiLens</strong><small>摄像头控制台</small></span></a><nav aria-label="主导航">' +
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
  --bg:#f3f4f6;--panel:#fff;--ink:#16171a;--muted:#626770;--edge:#dce0e6;
  --mint:#137b51;--warn:#8d5600;--bad:#b42332;--accent:#0959c7;--sel:#dceafa;
  --glass:rgba(246,247,250,.88);--sub:#f0f2f4;--btn:#fff;--cast:0 5px 22px #191e2910;
  --bar-line:1px solid color-mix(in srgb,var(--edge),transparent 10%);
}
@media(prefers-color-scheme:dark){:root{
  --bg:#18191c;--panel:#242629;--ink:#f2f3f5;--muted:#b1b5bc;--edge:#404348;
  --mint:#82d6a7;--warn:#efd192;--bad:#ff9da6;--accent:#90bdff;--sel:#263d61;
  --glass:rgba(39,41,46,.93);--sub:#2d3035;--btn:#303338;--cast:0 6px 24px #0003;
}}
body{background:var(--bg);font:-apple-system-body;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans CJK SC",sans-serif;font-size:14px;line-height:1.5;color:var(--ink)}
a{color:var(--accent)}
h1,h2,strong{font-weight:640}
h1{font-size:21px;line-height:1.28;letter-spacing:-.022em}
h2{font-size:15px;letter-spacing:-.01em}
small,.muted{color:var(--muted)}
button,.button{min-height:37px;border:var(--bar-line);border-radius:9px;background:var(--btn);color:var(--ink);padding:6px 11px}
button:hover,.button:hover{background:var(--sub)}
button:disabled{cursor:default;color:var(--muted)}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.mac-icon{width:19px;height:19px;flex:none;vertical-align:middle}
.mac-app{width:min(1600px,100%);margin:auto;display:grid;grid-template-columns:218px minmax(0,1fr);min-height:100dvh;gap:10px;padding:14px;align-items:start}
.mac-sidebar{position:sticky;top:14px;min-height:calc(100dvh - 28px);display:flex;flex-direction:column;padding:14px 10px 10px;gap:18px;background:var(--glass);border:var(--bar-line);border-radius:18px;box-shadow:var(--cast);backdrop-filter:blur(14px)}
.mac-brand{display:flex;gap:9px;align-items:center;padding:5px 6px;color:var(--ink);text-decoration:none;line-height:1.25}
.mac-brand strong{display:block;font-size:17px;letter-spacing:-.025em}
.mac-brand small{display:block;margin-top:3px;font-size:11px}
.mac-brand .mark,.identity .mark{background:#1764d1;color:#fff;border-color:#ffffff31;border-radius:11px;box-shadow:0 1px 5px #0b58b633}
.mac-brand .mark{width:34px;height:34px}.mac-brand .mark svg{width:21px;height:21px}
.mac-sidebar nav{display:grid;gap:3px}
.mac-group{padding:11px 10px 3px;font-size:11px;font-weight:660;color:var(--muted)}
.mac-sidebar nav a,.mac-account button{display:flex;gap:10px;align-items:center;padding:7px 10px;border-radius:8px;color:var(--ink);text-decoration:none;min-height:35px}
.mac-sidebar nav a .mac-icon{color:var(--accent)}
.mac-sidebar nav a[aria-current=page]{background:var(--sel);font-weight:640}
.mac-sidebar nav a:hover:not([aria-current=page]),.mac-account button:hover{background:var(--sub)}
.mac-account{margin-top:auto}.mac-account button{background:transparent;border:0;width:100%;justify-content:flex-start;color:var(--muted)}
.mac-main{min-width:0;margin:0;width:100%;padding:0;max-width:none}
.mac-bar{position:sticky;top:14px;z-index:2;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:9px 18px;padding:12px 15px;background:var(--glass);border:var(--bar-line);border-radius:14px;backdrop-filter:blur(14px);box-shadow:var(--cast);min-height:60px;margin-bottom:14px}
.mac-bar-title small{display:block;margin-top:3px;font-size:12px}
.mac-actions,.mac-settings-actions{display:flex;gap:7px;align-items:center;flex-wrap:wrap}
.mac-actions form{margin:0}.mac-actions .icon-only{width:37px;padding:0}
.mac-actions .uc-rec{background:var(--btn);color:var(--ink);border:var(--bar-line);font-weight:650}
.mac-actions .uc-rec[data-state=recording],.mac-actions .uc-rec[data-state=starting]{background:var(--bad);border-color:transparent;color:#fff}
@media(prefers-color-scheme:dark){.mac-actions .uc-rec[data-state=recording],.mac-actions .uc-rec[data-state=starting]{color:#2c1316}}
.mac-actions .uc-rec[data-state=recording] .uc-rec-dot{background:currentColor;border-radius:2px}
.mac-more{position:relative}
.mac-more summary{width:37px;height:37px;display:grid;place-items:center;cursor:pointer;list-style:none;border:var(--bar-line);background:var(--btn);border-radius:9px}
.mac-more summary::-webkit-details-marker{display:none}
.mac-menu{position:absolute;right:0;top:calc(100% + 7px);min-width:155px;border:var(--bar-line);border-radius:11px;background:var(--panel);padding:4px;box-shadow:0 8px 26px #0003}
.mac-menu button,.mac-menu a{width:100%;justify-content:flex-start;border:0;background:transparent}
.mac-menu button:hover,.mac-menu a:hover{background:var(--sub)}
.mac-live{overflow:clip;border:0;background:transparent;box-shadow:none}
.mac-live .viewport{background:#08090b;border-radius:13px;width:100%;aspect-ratio:4/3;max-height:calc(100dvh - 170px);min-height:190px}
.mac-live .viewport:fullscreen{max-height:none;border-radius:0}
.mac-live-foot{padding:9px 3px;display:flex;align-items:center;justify-content:space-between;gap:6px 12px;flex-wrap:wrap}
.mac-live-foot .badge{color:var(--muted)}
.mac-live-foot .badge[data-state=live]{color:var(--mint)}
.mac-live-foot .badge[data-state=warn]{color:var(--warn)}
.mac-live-foot .badge[data-state=error]{color:var(--bad)}
.mac-live #recLiveNote{padding:0;color:var(--bad);font-size:12px}
.mac-live #hint{padding:0;max-width:38rem}
.mac-live #hint:empty{display:none}
.mac-live-foot #signIn{margin:0}
.mac-live .overlay{background:#17191de6;color:#fff;border-color:#41454d}
.mac-details{border:var(--bar-line);border-radius:12px;background:var(--panel);margin-top:7px}
.mac-details summary{cursor:pointer;padding:10px 14px;color:var(--muted);font-weight:620}
.mac-details dl{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:18px}
.mac-details .metric{min-width:0}
.uc-layout{grid-template-columns:minmax(190px,265px) minmax(0,1fr);align-items:start;gap:12px}
.uc-list{grid-column:1;grid-row:1}
.uc-player{grid-column:2;grid-row:1}
.uc-list,.uc-player{background:var(--panel);border:var(--bar-line);border-radius:13px}
.uc-player video{background:#08090b;max-height:65dvh}
.uc-list ol{padding:6px}
.uc-list-head,.uc-player-head{padding:12px 15px}
.uc-clip{padding:8px 10px}
.uc-clip:hover,.uc-clip[aria-current=true]{background:var(--sel);border-color:transparent}
.uc-icon{color:var(--accent);background:var(--sub)}
.uc-actions .danger{color:var(--bad)}
.uc-dialog{background:var(--panel);border:var(--bar-line)}
.uc-dialog .danger{color:#fff;background:#a82f3b}
.mac-empty{grid-column:auto}
.mac-settings{max-width:690px}
.mac-settings .uc-player-head{border-bottom:var(--bar-line)}
.mac-settings .net-form{max-width:none;gap:0;padding:2px 16px 16px}
.mac-settings .net-form label{grid-template-columns:minmax(120px,1fr) minmax(0,1.4fr);align-items:center;padding:10px 0;border-bottom:var(--bar-line);color:var(--ink)}
.mac-settings .net-form input:not([type=checkbox]),.mac-settings .net-form select{background:var(--sub);color:var(--ink);border:var(--bar-line);padding:6px 10px}
.mac-settings .net-form .check{display:flex}
.mac-settings .net-form button[type=submit]{justify-self:end;margin-top:12px;background:#1463cc;color:#fff;border:1px solid transparent}
.mac-settings .net-form label[hidden]{display:none}
.mac-settings .net-copy{font-size:13px;color:var(--muted);padding-inline:16px}
.mac-login{background:var(--bg)}
.mac-login .card{background:var(--panel);border:var(--bar-line);box-shadow:var(--cast);border-radius:17px}
.mac-login input[type=password]{background:var(--sub);color:var(--ink);border:var(--bar-line);border-radius:8px}
.mac-login .primary{background:#1463cc;color:white;border:0}
.mac-login .primary:hover{background:#0959bf}
@media(max-width:1020px){.mac-app{grid-template-columns:176px minmax(0,1fr)}}
@media(max-width:760px){
 .mac-app{display:block;padding:8px 10px 80px}
 .mac-sidebar{position:fixed;z-index:3;top:auto;inset:auto max(8px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom)) max(8px,env(safe-area-inset-left));min-height:0;padding:4px;gap:0;border-radius:16px}
 .mac-sidebar nav{display:flex;justify-content:space-around;gap:4px}
 .mac-sidebar nav a{flex:1;min-height:51px;flex-direction:column;justify-content:center;gap:2px;font-size:11px;padding:4px 2px}
 .mac-brand,.mac-group{display:none}
 .mac-account{position:absolute;top:-50px;right:3px;margin:0;display:none}
 .mac-bar{top:8px;padding:10px 11px;min-height:54px;margin-bottom:10px}
 .mac-bar h1{font-size:19px}.mac-bar-title small{font-size:11px}
 .mac-live .viewport{max-height:65dvh}
 .uc-layout{display:flex;flex-direction:column}
 .uc-layout>*{width:100%}
 .uc-player{order:0}.uc-list{order:1}
 .mac-details dl{grid-template-columns:1fr}
 .mac-settings .net-form label{grid-template-columns:1fr;gap:3px}
}
@media(prefers-reduced-transparency:reduce),(prefers-contrast:more){
 .mac-sidebar,.mac-bar{backdrop-filter:none;background:var(--panel);border-color:var(--muted)}
}
.mac-watch[aria-pressed="true"]{color:var(--accent);border-color:currentColor}
#motionNote{color:var(--muted);margin:.35rem .85rem .65rem;font-size:.84rem}
</style>
"""

def _apply_shell(markup, section, body_class=""):
    from re import sub
    markup = sub(r'<header class="(?:top|uc-header)">.*?</header>', "", markup, count=1, flags=16)
    markup = sub(r'<nav class="uc-nav".*?</nav>', "", markup, count=1, flags=16)
    markup = sub(r'<body><main class="(?:shell|uc-shell)">', '<body class="' + body_class + '"><div class="mac-app">' +
                 _sidebar(section) + '<main id="appMain" class="mac-main">', markup, count=1)
    markup = markup.replace("</main>", "</main></div>", 1)
    return markup.replace("</head>", _MAC_CSS + "</head>", 1)

def _apply_live(markup):
    from re import search, sub
    record = search(r'{% if recording_enabled %}<form id="liveRecord".*?</form>{% endif %}', markup, flags=16).group()
    footer = '''<div class="mac-live-foot"><div class="badge" id="feedState" role="status"><span class="dot" aria-hidden="true"></span><span id="feedLabel">正在连接</span></div><p id="recLiveNote" role="status"></p><a id="signIn" class="button" href="/login" hidden>重新登录</a></div>{% if motion_enabled %}<p id="motionNote" role="status">看家模式关闭</p>{% endif %}'''
    toolbar = '''<header class="mac-bar"><div class="mac-bar-title"><h1 id="preview-title">实时画面</h1><small>摄像头</small></div><div class="mac-actions">''' + record + '''
{% if motion_enabled %}<form id="motionForm">''' + _CSRF + '''<button id="motionControl" class="mac-watch" type="submit" aria-pressed="false" disabled>看家</button></form>{% endif %}
<button class="icon-only" id="fullscreen" type="button" title="全屏" aria-label="全屏">''' + _symbol("expand") + '''</button>
<details class="mac-more" id="previewMore"><summary aria-label="更多预览操作" title="更多">''' + _symbol("dots") + '''</summary><div class="mac-menu">
<a class="button" href="/snapshot.jpg" target="_blank" rel="noopener">打开快照</a>
<button id="rotate" type="button">旋转 90°</button><button id="mirror" type="button" aria-pressed="false">镜像</button>
<button id="reconnect" type="button">重新连接</button>
<form method="post" action="/logout">''' + _CSRF + '''<button type="submit">退出登录</button></form>
</div></details></div></header>'''
    markup = sub(r'<div class="panel-title"><h2 id="preview-title">.*?</div></div>', '', markup, count=1, flags=16)
    markup = sub(r'<div class="controls".*?</div>\s*<p class="hint" id="recLiveNote" role="status"></p>', footer, markup, count=1, flags=16)
    markup = markup.replace('<div class="grid"><section class="panel" aria-labelledby="preview-title">', toolbar +
                            '<section class="panel mac-live" aria-labelledby="preview-title">', 1)
    markup = markup.replace('<aside class="panel" aria-labelledby="status-title">', '<details class="mac-details" aria-labelledby="status-title">', 1)
    markup = markup.replace('<div class="panel-title"><h2 id="status-title">设备状态</h2><small id="update">等待更新</small></div>',
                            '<summary id="status-title">设备信息 <small id="update">等待更新</small></summary>', 1)
    markup = markup.replace('</aside></div></main>', '</details></main>', 1)
    script = """<script>
const moreMenu=document.getElementById('previewMore');
moreMenu.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();moreMenu.open=false;moreMenu.querySelector('summary').focus();}});
document.addEventListener('pointerdown',e=>{if(!moreMenu.contains(e.target))moreMenu.open=false;});
</script>"""
    return _apply_shell(markup.replace("</body>",script+"</body>",1), "live")

def _apply_wifi(markup):
    from re import sub
    head = '''<header class="mac-bar"><div class="mac-bar-title"><h1>无线网络</h1><small>设备设置</small></div>
<div class="mac-actions"><a class="button icon-only" href="/wifi" title="刷新状态" aria-label="刷新状态">''' + _symbol("refresh") + '''</a>
<form method="post" action="/logout" class="mac-mobile-logout">''' + _CSRF + '''<button type="submit" class="icon-only" aria-label="退出登录">''' + _symbol("logout") + '''</button></form>
</div></header>'''
    markup = sub(r'<div class="uc-title"><div><h1>无线网络</h1>.*?</div></div>', head, markup, count=1, flags=16)
    markup = markup.replace('<section class="uc-player">', '<section class="uc-player mac-settings">', 1)
    markup = markup.replace('<a class="button" href="/wifi">刷新状态</a></div>', '</div>', 1)
    return _apply_shell(markup, "wifi")

_MAC_CSS = _MAC_CSS.replace("@media(max-width:1020px)",".mac-mobile-logout{display:none!important}@media(max-width:760px){.mac-mobile-logout{display:block!important}}@media(max-width:1020px)")
DASHBOARD_TEMPLATE = _apply_live(DASHBOARD_TEMPLATE)
WIFI_TEMPLATE = _apply_wifi(WIFI_TEMPLATE)
LOGIN_TEMPLATE = LOGIN_TEMPLATE.replace("<body>", '<body class="mac-login">', 1).replace("</head>", _MAC_CSS + "</head>", 1)

_DOCK = """
<dialog id="recordingsDock" class="mac-dock" aria-labelledby="dockTitle">
  <header class="mac-dock-bar">
    <h2 id="dockTitle">""" + _symbol("clips") + """录像库</h2>
    <div class="mac-actions">
      <a class="button" href="/recordings" target="_blank" rel="noopener" title="在新标签页打开录像库">新标签页</a>
      <button type="button" class="mac-dock-close" id="closeRecordingsDock" title="关闭录像库" aria-label="关闭录像库">×</button>
    </div>
  </header>
  <iframe id="recordingsFrame" title="录像库回看面板" referrerpolicy="same-origin"></iframe>
</dialog>
"""
_DOCK_CSS = """
<style>

/* Modeless so the monitor behind it remains interactive. */
.mac-dock{position:fixed;left:auto;top:clamp(72px,12dvh,110px);right:clamp(12px,3vw,40px);bottom:auto;margin:0;z-index:8;width:min(770px,calc(100vw - 26px));max-width:none;max-height:none;padding:0;color:var(--ink);border:var(--bar-line);background:var(--panel);border-radius:16px;overflow:hidden;box-shadow:0 12px 50px #0005,0 1px 6px #0002}
.mac-dock:not([open]){display:none}
.mac-dock-bar{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:9px 12px;border-bottom:var(--bar-line);background:var(--glass);cursor:grab;touch-action:none}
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
    if(e.key==='Escape'&&!document.querySelector('dialog[open]'))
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
    '</section>\n<details class="mac-details"', '</section>' + _DOCK + '\n<details class="mac-details"',1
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
.archive-list{background:color-mix(in srgb,var(--sub),var(--panel) 25%)}
.archive-list-head{padding:13px 13px 5px}.archive-list-head h2{font-size:14px}
.archive-summary{padding:0 13px 10px}.archive-rows{padding:0 8px 8px}
.archive-rows button{min-height:46px;padding:8px}
.archive-detail{background:var(--panel)}
.archive-playback{background:#101319;color:#f1f4f9}
.archive-detail-head{align-items:center;padding:10px 12px}
.archive-detail-head h2 small{color:#a9b4c5;margin-top:3px}
.archive-actions button,.archive-actions .button{color:#eef3fb;background:#202631;border-color:#333d4c}
.archive-actions .archive-delete{color:#ff9aa8}
.archive-detail video,body.mac-embed .archive-detail video{aspect-ratio:16/9;max-height:clamp(165px,38dvh,375px);object-fit:contain;background:#0a0d11}
.archive-gap{min-height:clamp(219px,calc(38dvh + 54px),429px);display:grid;place-content:center;gap:5px;text-align:center;background:#0a0d11;color:#b2bdce;padding:14px}
.archive-gap strong{color:#eef4fc;font-weight:650}
.archive-empty{background:#0a0d11;color:#b2bdce}
.archive-timeline{min-width:0;background:#141a23;color:#eff4fb;padding:0 0 9px;border-top:1px solid #293343}
.archive-time-head,.archive-time-footer{display:flex;align-items:center;justify-content:space-between;gap:6px 10px;flex-wrap:wrap;padding:8px 12px}
.archive-time-head h3{margin:0;font-size:12px;color:#d3dceb;letter-spacing:.04em;font-weight:650}
.archive-time-day,.archive-time-tools{display:flex;align-items:center;gap:4px;min-width:0}
.archive-time-day input,.archive-time-tools select,.archive-time-head button,.archive-time-tools button{color:#e8eef8;border:1px solid #394655;background:#202936;border-radius:7px;padding:3px 7px;font:inherit;font-size:11px;min-height:30px;color-scheme:dark}
.archive-time-head button,.archive-time-tools button{min-width:28px;font-size:15px;line-height:1;padding:4px}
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
}
</style>
"""
_LIBRARY_HTML = """
{% for alert in get_flashed_messages() %}<p class="archive-status" role="status">{{ alert }}</p>{% endfor %}
<div class="archive" id="archive" data-page="{{ page }}" data-revision="{{ revision }}"
     data-picked="{{ selected[0] if selected else '' }}" data-embed="{{ 1 if embed else 0 }}"
     data-csrf="{{ csrf_token }}">
  <aside class="archive-list" aria-label="录像列表">
    <div class="archive-list-head"><h2>录像</h2><button type="button" id="archiveRefresh" class="archive-icon-button" title="刷新录像" aria-label="刷新录像">""" + _symbol("refresh") + """</button></div>
    <span class="archive-summary" id="archiveSummary">{{ count }} 段{% if free is not none %} · 可用 {{ free }} GB{% endif %}</span>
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
      <video id="archiveVideo" {% if selected %}src="{{ url_for('recording_media',name=selected[0]) }}"{% endif %} controls playsinline preload="metadata"></video>
    </div>
    <div id="archiveEmpty" class="archive-empty" {% if selected %}hidden{% endif %}>
      """ + _symbol("clips") + """<h2>还没有可回看的录像</h2><p>在直播页停止录制后，保存完成的录像会自动显示。</p>
    </div>
      <div class="archive-gap" id="archiveGap" hidden><strong>这段时间没有录像</strong><span id="archiveGapText">拖动时间轴查看其他时刻</span></div>
    </div>
    <section class="archive-timeline" aria-labelledby="archiveTimeTitle">
      <div class="archive-time-head"><h3 id="archiveTimeTitle">时间轴</h3>
        <div class="archive-time-day">
          <button type="button" id="archiveDayBack" aria-label="前一天">‹</button>
          <input id="archiveDay" type="date" aria-label="录像日期" value="{{ timeline_day }}">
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
<template id="archiveClipIcon">""" + _symbol("clips") + """</template>
"""
_LIBRARY_JS = """
<script>
(() => {
 const q=id=>document.getElementById(id), root=q('archive'), video=q('archiveVideo'), rows=q('archiveRows');
 const dialog=q('archiveDeleteDialog'), del=q('archiveConfirmDelete');
 let picked=root.dataset.picked, revision=root.dataset.revision, page=Number(root.dataset.page);
 let busy=false,t=null,noticeTimer=null,willDelete='';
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
   if(focusName)getRow(focusName)?.focus({preventScroll:true});
   const current=picked?getRow(picked):null;
   if(current)current.setAttribute('aria-current','true');
   else if(!(picked&&data.selected_exists))setPicked(rows.querySelector('[data-file]'));
   page=data.page;
   q('archiveSummary').textContent=data.count+' 段'+(data.free===null?'':' · 可用 '+data.free+' GB');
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
     const oldCount=Number(q('archiveSummary').textContent.split(' ')[0]);
     revision=data.revision;replaceRows(data);
     if(changed||highlight)loadTimeline(highlight);
     if(changed&&data.count>oldCount)report('新录像已保存','archiveListNotice');
     else if(highlight)report('列表已更新','archiveListNotice');
   }catch{if(force)report('暂时无法更新录像列表，请重试。');}
   finally{busy=false;}
 }
 rows.addEventListener('click',e=>{
   const row=e.target.closest('button[data-file]');
   if(!row)return;
   setPicked(row);syncFromList();
   const date=row.dataset.date.slice(0,10);
   if(date!==day.value){day.value=date;loadTimeline(true);}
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
     dialog.close();report('已删除录像');if(!busy)await refresh(page,true);
   }catch{dialog.close();report('没能删除录像，请重新登录后再试。');}
   finally{del.disabled=false;willDelete='';}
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
   gap.hidden=!on;
   if(on)q('archiveGapText').textContent=message;
   q('archiveSelection').hidden=on||!picked;
   q('archiveEmpty').hidden=on||!!picked;
 }
 function commitTime(seconds, chosen){
   if(loading)return;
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
   pending=null;resume=false;follow=true;setGap(false);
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
 function shiftDay(delta){
   if(!day.value)return;
   const d=new Date(day.value+'T12:00:00Z');
   d.setUTCDate(d.getUTCDate()+delta);
   day.value=d.toISOString().slice(0,10);loadTimeline(true);
 }
 q('archiveDayBack').addEventListener('click',()=>shiftDay(-1));
 q('archiveDayNext').addEventListener('click',()=>shiftDay(1));
 async function loadTimeline(force=false){
   if(!day.value)return;
   const requested=day.value, seq=++timelineSeq, switching=requested!==timelineDay;
   if(switching){loading=true;setNeedle(0);sayTime('正在读取 '+requested);}
   const params=new URLSearchParams({day:requested});
   if(!force&&!switching&&timelineRevision)params.set('rev',timelineRevision);
   try{
     const r=await fetch('/api/recordings/timeline?'+params,{cache:'no-store'});
     if(seq!==timelineSeq||day.value!==requested||r.status===304)return;
     if(!r.ok)throw new Error();
     const data=await r.json();
     if(seq!==timelineSeq||day.value!==requested)return;
     timelineDay=requested;timelineRevision=data.revision;clips=data.clips;loading=false;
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
     if(seq===timelineSeq){loading=switching;sayTime('无法读取时间轴，请刷新重试');}
   }
 }
 day.addEventListener('change',()=>loadTimeline(true));
 loadTimeline();
 const poll=async()=>{await refresh();t=setTimeout(poll,1700);};
 poll();
 window.addEventListener('pagehide',()=>clearTimeout(t),{once:true});
})();
</script>
"""
RECORDINGS_TEMPLATE = _apply_shell(_HEAD + "<title>录像库 · PiLens</title>" + _BASE + _RECORD_CSS + _DOCK_CSS + _LIBRARY_CSS + """
</head><body><main class="uc-shell">
<header class="mac-bar archive-standalone-head"><div class="mac-bar-title"><h1>录像库</h1><small>保存在此设备</small></div></header>
""" + _LIBRARY_HTML + """
</main>""" + _LIBRARY_JS + _DOCK_CHILD_JS + "</body></html>", "clips")
RECORDINGS_TEMPLATE = RECORDINGS_TEMPLATE.replace(
    '<body class="">','<body class="{% if embed %}mac-embed{% endif %}">',1
)
