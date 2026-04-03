# PiLens

树莓派 Zero + Camera Module 2 (IMX219) 实时视频流服务。单文件部署，浏览器直接观看，支持手机和电脑。

## 功能

- MJPEG 实时视频流（GPU 硬编码，不占 CPU）
- IMX219 全视野无裁剪输出（1640×1232, 2×2 binning）
- 针对 IMX219 优化的画质参数（降噪、锐化、色彩校正）
- 密码登录鉴权（Cookie 持久化，30 天免登录）
- 视频旋转 / 全屏切换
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
camera_stream.py         # 主程序
camera-stream.service    # systemd 服务文件
camera_access.log        # 访问日志（运行后自动生成）
```

## License

MIT
