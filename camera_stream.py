import io
import os
import hmac
import hashlib
import logging
import socket
import threading
from threading import Condition
from flask import Flask, Response, request, redirect, make_response
from picamera2 import Picamera2
from picamera2.encoders import MJPEGEncoder
from picamera2.outputs import FileOutput

# ====== 日志配置 ======
LOG_FILE = os.environ.get('CAMERA_LOG', 'camera_access.log')
logger = logging.getLogger('camera')
logger.setLevel(logging.INFO)

def setup_logging():
    from logging.handlers import RotatingFileHandler
    handler = RotatingFileHandler(LOG_FILE, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8')
    handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
    logger.addHandler(handler)
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter('%(asctime)s | %(message)s', datefmt='%H:%M:%S'))
    logger.addHandler(console)

setup_logging()

# ====== 可配置项 ======
PASSWORD = os.environ.get('CAMERA_PASSWORD', 'password')
HOST = os.environ.get('CAMERA_HOST', '0.0.0.0')
PORT = int(os.environ.get('CAMERA_PORT', '9000'))
SECRET = os.urandom(16).hex()

def make_token(password):
    return hmac.new(SECRET.encode(), password.encode(), hashlib.sha256).hexdigest()

app = Flask(__name__)

class StreamingOutput(io.BufferedIOBase):
    def __init__(self):
        self.frame = None
        self.condition = Condition()

    def write(self, buf):
        with self.condition:
            self.frame = buf
            self.condition.notify_all()
        return len(buf)

picam2 = Picamera2()

config = picam2.create_video_configuration(
    main={
        "size": (1640, 1232),
        "format": "YUV420"
    },
    sensor={
        "output_size": (1640, 1232),  # IMX219 Mode 1: 2x2 binning 全视野，无裁剪
    },
    controls={
        "FrameRate": 20.0,
        "NoiseReductionMode": 1,       # fast 降噪，GPU 加速，低光下明显改善 IMX219 噪点
        "Sharpness": 1.5,              # IMX219 2x2 binning 后稍软，补偿锐度
        "AwbEnable": True,
        "AeEnable": True,              # 显式开启自动曝光
        "AeMeteringMode": 0,           # 中央加权测光
        "Saturation": 1.1,             # IMX219 色彩偏淡，微调
    },
    buffer_count=4                     # Pi Zero 512MB 内存有限，4 帧够用且降低延迟
)

picam2.configure(config)
output = StreamingOutput()

def start_streaming():
    encoder = MJPEGEncoder(bitrate=20000000)  # GPU 硬编码，不增加 CPU 负担
    picam2.start_recording(encoder, FileOutput(output))

def check_auth():
    return request.cookies.get('token') == make_token(PASSWORD)

def client_ip():
    return request.headers.get('X-Forwarded-For', request.remote_addr)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        pwd = request.form.get('password', '')
        if hmac.compare_digest(pwd, PASSWORD):
            logger.info(f'{client_ip()} | 登录成功')
            resp = make_response(redirect('/'))
            resp.set_cookie('token', make_token(PASSWORD), httponly=True, samesite='Strict', max_age=86400*30)
            return resp
        logger.warning(f'{client_ip()} | 登录失败 - 密码错误')
        error = '密码错误'
    else:
        logger.info(f'{client_ip()} | 访问登录页')
    return f'''<!DOCTYPE html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>登录</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:#000;color:#fff;font-family:system-ui;display:flex;align-items:center;justify-content:center;height:100vh}}
form{{background:rgba(255,255,255,.08);padding:32px;border-radius:12px;min-width:280px}}
h2{{margin-bottom:16px;font-size:20px;text-align:center}}
input{{width:100%;padding:10px 12px;border:1px solid rgba(255,255,255,.2);border-radius:8px;background:rgba(255,255,255,.1);color:#fff;font-size:15px;margin-bottom:12px;outline:none}}
input:focus{{border-color:rgba(59,130,246,.6)}}
button{{width:100%;padding:10px;border:none;border-radius:8px;background:rgba(59,130,246,.7);color:#fff;font-size:15px;cursor:pointer}}
button:active{{background:rgba(59,130,246,.9)}}
.err{{color:#f87171;font-size:13px;margin-bottom:8px;text-align:center}}
</style></head><body>
<form method="post"><h2>Camera</h2>
{"<p class=err>"+error+"</p>" if error else ""}
<input type="password" name="password" placeholder="请输入密码" autofocus>
<button type="submit">进入</button></form></body></html>'''

@app.route('/')
def index():
    if not check_auth():
        logger.info(f'{client_ip()} | 未认证访问首页 -> 跳转登录')
        return redirect('/login')
    logger.info(f'{client_ip()} | 查看直播')
    return '''<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>Camera</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:100%;height:100%;overflow:hidden;background:#000;font-family:system-ui,-apple-system,sans-serif;color:#fff;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
#container{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center;overflow:hidden}
#stream{display:block;max-width:100%;max-height:100%;object-fit:contain;transition:transform .3s ease}
#controls{position:fixed;bottom:env(safe-area-inset-bottom,0);left:0;right:0;display:flex;justify-content:center;gap:12px;padding:14px;z-index:10;background:linear-gradient(transparent,rgba(0,0,0,.7))}
#controls button{background:rgba(255,255,255,.15);color:#fff;border:none;border-radius:8px;padding:10px 16px;font-size:14px;cursor:pointer;backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);transition:background .2s;min-width:44px;min-height:44px;display:flex;align-items:center;justify-content:center}
#controls button:hover,#controls button:active{background:rgba(255,255,255,.3)}
#controls button.active{background:rgba(59,130,246,.6)}
@media(max-width:480px){#controls{gap:8px;padding:10px 8px}#controls button{padding:8px 12px;font-size:13px}}
</style>
</head>
<body>
<div id="container">
    <img id="stream" src="/stream" alt="Live">
</div>
<div id="controls">
    <button id="btnRotate" title="旋转">&#x21BB; 旋转</button>
    <button id="btnFull" title="全屏">&#x26F6; 全屏</button>
</div>
<script>
(function(){
    const img=document.getElementById('stream');
    const container=document.getElementById('container');
    const btnRotate=document.getElementById('btnRotate');
    const btnFull=document.getElementById('btnFull');
    let rotation=0;

    function applyTransform(){
        const r=rotation%360;
        const isVertical=(r===90||r===270);
        if(isVertical){
            const cw=container.clientWidth;
            const ch=container.clientHeight;
            const ratio=Math.min(ch/img.naturalWidth,cw/img.naturalHeight)||1;
            const scale=Math.min(ratio,1);
            img.style.transform='rotate('+r+'deg) scale('+scale+')';
            img.style.maxWidth=container.clientHeight+'px';
            img.style.maxHeight=container.clientWidth+'px';
        }else{
            img.style.transform='rotate('+r+'deg)';
            img.style.maxWidth='100%';
            img.style.maxHeight='100%';
        }
    }

    btnRotate.addEventListener('click',function(){
        rotation=(rotation+90)%360;
        applyTransform();
    });

    btnFull.addEventListener('click',function(){
        const el=document.documentElement;
        if(!document.fullscreenElement&&!document.webkitFullscreenElement){
            (el.requestFullscreen||el.webkitRequestFullscreen).call(el);
        }else{
            (document.exitFullscreen||document.webkitExitFullscreen).call(document);
        }
    });

    document.addEventListener('fullscreenchange',function(){
        btnFull.classList.toggle('active',!!document.fullscreenElement);
        setTimeout(applyTransform,100);
    });
    document.addEventListener('webkitfullscreenchange',function(){
        btnFull.classList.toggle('active',!!document.webkitFullscreenElement);
        setTimeout(applyTransform,100);
    });

    window.addEventListener('resize',function(){setTimeout(applyTransform,50)});
    img.addEventListener('load',applyTransform);
})();
</script>
</body>
</html>'''

@app.route('/stream')
def stream():
    if not check_auth():
        logger.warning(f'{client_ip()} | 未认证访问流 -> 拒绝')
        return Response('Unauthorized', 401)
    logger.info(f'{client_ip()} | 开始拉流')
    def generate():
        while True:
            with output.condition:
                output.condition.wait()
                frame = output.frame
            if frame:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
    except Exception:
        ip = '127.0.0.1'
    return ip

if __name__ == '__main__':
    threading.Thread(target=start_streaming, daemon=True).start()
    ip = get_local_ip()
    print(f"🌐 浏览器打开: http://{ip}:{PORT}")
    app.run(host=HOST, port=PORT, debug=False)
