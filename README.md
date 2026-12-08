# PiLens

树莓派 Zero + Camera Module 2 (IMX219) 实时视频流服务。浏览器直接观看，支持手机和电脑。

## 功能

- MJPEG 实时视频流（硬件编码，仍有网络传输和 HTTP 开销）
- IMX219 全视野无裁剪输出（1640×1232, 2×2 binning）
- 针对 IMX219 优化的画质参数（降噪、锐化、色彩校正）
- 密码登录鉴权（Cookie 持久化，30 天免登录）
- 中文监看界面：旋转、镜像、全屏、实时快照、手动重连
- 查看目标与实测帧率、当前观看数和服务端帧龄（帧龄不等同于屏幕端到端延迟）
- 慢客户端跳过旧帧；新连接优先使用最新完整帧
- 保持画面比例，不拉伸
- 移动端适配（安全区域、触控优化）
- 访问日志记录（自动轮转）
- systemd 开机自启

## 硬件要求

- Raspberry Pi Zero（或更高型号）
- Raspberry Pi Camera Module 2（IMX219）

## 安装

```bash
# 安装依赖
sudo apt update
sudo apt install -y python3-picamera2 python3-flask
```

## 使用

```bash
# 直接运行
python3 camera_stream.py

# 自定义密码
CAMERA_PASSWORD=yourpass python3 camera_stream.py
```

启动后终端会显示访问地址，浏览器打开即可。

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `CAMERA_PASSWORD` | 登录密码 | `password` |
| `CAMERA_HOST` | 监听地址 | `0.0.0.0` |
| `CAMERA_PORT` | 监听端口 | `9000` |
| `CAMERA_LOG` | 日志文件路径 | `camera_access.log` |
| `CAMERA_MODE` | 低延迟 / 均衡 / 画质：`low-latency` / `balanced` / `detail` | `balanced` |
| `CAMERA_SECRET` | 可选的长期 Flask 签名密钥；不设置时重启后需重新登录 | 随机 |
| `CAMERA_COOKIE_SECURE` | 已有 HTTPS 反代时设 `1`，纯局域网 HTTP 保持关闭 | `0` |

均衡档为 1640×1232、25 fps、24 Mbps；低延迟档为 1280×960、30 fps、16 Mbps；画质档为 1640×1232、20 fps、32 Mbps。以上均为编码设置目标，不是实际流量或显示延迟保证。三个预设保持 4:3 视野。

## 开机自启

```bash
# 编辑 camera-stream.service 中的密码和路径，然后：
sudo cp camera-stream.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now camera-stream
```

管理命令：

```bash
sudo systemctl status camera-stream   # 查看状态
sudo systemctl restart camera-stream   # 重启
journalctl -u camera-stream -f         # 查看系统日志
```

## 项目结构

```
camera_stream.py         # 摄像头流与接口
pilens_ui.py             # 登录与监看界面
test_camera_stream.py    # 在开发机运行 python -m unittest -v
deploy_local.sh          # 树莓派原服务升级，失败自动回滚
verify_pilens.py         # 树莓派实机认证、快照及视频帧健康检查
camera-stream.service    # systemd 服务文件
camera_access.log        # 访问日志（运行后自动生成）
```

## License

MIT
