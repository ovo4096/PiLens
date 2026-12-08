# PiLens

树莓派相机监看和本地录像。浏览器直接看直播、发起录像、回看与下载，无需云端存储。主要针对 Raspberry Pi Zero 2 W 和 Camera Module 2（IMX219）。

## 安装

使用含 Picamera2 的 Raspberry Pi OS：

```bash
sudo apt update
sudo apt install python3-picamera2 python3-flask python3-pil ffmpeg
```

开发时可用终端安全地输入管理密码，避免把密码写进命令历史：

```bash
read -rsp 'PiLens password: ' CAMERA_PASSWORD; echo
export CAMERA_PASSWORD
python3 camera_stream.py
unset CAMERA_PASSWORD
```

默认端口为 9000。只应在可信内网使用，外部访问请走可信 VPN 或配置 HTTPS。不要直接暴露到公网。建议使用独立强密码，没有默认密码。

### systemd

仓库里的服务文件是示例。创建专用服务用户，安装应用到 /opt/pilens，在仓库之外准备 root 私有环境文件：

```bash
sudo useradd --system --user-group --no-create-home --shell /usr/sbin/nologin pilens
sudo install -d /opt/pilens /etc/pilens
sudo install -m 0644 camera_stream.py pilens_ui.py pilens_recording.py pilens_wifi.py /opt/pilens/
sudo touch /etc/pilens/pilens.env
sudo chmod 0600 /etc/pilens/pilens.env
sudoedit /etc/pilens/pilens.env
```

在该环境文件里设置 CAMERA_PASSWORD，然后安装和启动服务。如果你的发行版还要求其他摄像头访问组，请按设备权限配置，而不要让网页进程以 root 运行。

```bash
sudo install -m 0644 camera-stream.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now camera-stream
```

| 环境变量 | 作用 | 默认 |
|---|---|---|
| CAMERA_PASSWORD | 网页管理密码 | 必填 |
| CAMERA_HOST | 监听地址 | 0.0.0.0 |
| CAMERA_PORT | 监听端口 | 9000 |
| CAMERA_MODE | low-latency / balanced / detail | balanced |
| CAMERA_SECRET | 可选的会话签名密钥 | 每次启动随机生成 |
| CAMERA_COOKIE_SECURE | 仅允许 HTTPS 会话 Cookie | 0 |
| CAMERA_RECORDINGS_DIR | 设备端录像目录 | 工作目录下 recordings/ |
| CAMERA_LOG | 访问日志路径 | 工作目录下 camera_access.log |

## 录像

在「直播」开始或停止录制；关闭网页不会中止录制。在直播页点侧边栏「录像库」可在浮动窗口回看，直播保持连接。停止后可选择片段回看、拖动进度、下载 MP4 或确认删除。录像为无声 H.264/MP4，单段最多 30 分钟；默认空间不足时停止录制，不自动删除旧录像。强制关机时可能留下尚未封装的隐藏 H.264 文件。

在「录像库 → 循环设置」可以主动启用循环录像并选择 1–32 GiB 的容量上限。开启不会立即清理；在录像期间遇到磁盘空间不足，或保存新录像后超过上限时，逐个清理最旧的已完成片段。它涵盖手动和安防录像，忽略临时文件和其他文件；按容量清理时保留本次刚保存的片段，单段特别大时可能暂时超过上限。关闭后不再自动清理，已删除的录像无法恢复。

在直播页可打开「看家模式」。默认关闭，手动开启后记住设置，服务重启时自动恢复；开启后无需保持网页打开。它约每 0.65 秒抽样已有摄像头画面，连续检测到大范围变化后才录像，约 12 秒无明显变化便保存。它不会回录触发前的画面，也不做人脸或人物识别。录像库标明「手动录制」或「安防录制」。已有手动录像不会被安防打断，关闭看家模式只停止安防触发的录像。

录像库可按天查看录像时间线：蓝色是手动录像，橙色是安防录像。横向拖动刻度，让录像片段经过固定指针，松手跳到设备当天的实际录制时间；用缩放切换全天总览和秒级定位，空白时段不会播放其他片段。时间线不会拼接、重编码或改动原文件。

## 可选：无线设置

只支持由 NetworkManager 管理的 wlan0，以及 WPA2/WPA3 个人网络或开放网络。安装可选依赖 python3-dbus，并把 pilens_wifi_helper.py 安装为 root 所有的 /usr/local/sbin/pilens-wifi（0755）。通过 visudo 给服务用户仅授权此准确路径及 start、status、confirm、rollback 四个参数，不要授权整个 shell 或无参数限制的 sudo。重启服务后出现「无线网络」入口。

默认通过 HTTPS 或 SSH 转发填写密码。在完全信任的私有局域网，可设置 CAMERA_WIFI_ALLOW_LAN_HTTP=1，允许私网客户端直接使用 HTTP; Wi-Fi 密码此时没有传输加密，请勿对公网开放。若 HTTPS 由同机回环代理终止，可把 CAMERA_WIFI_LOCAL_HTTPS_HOST 设为外部 HTTPS 域名。代理必须保留 Host、覆盖 X-Forwarded-Proto，且从回环地址连接 PiLens。试连会断开当前网络；让电脑也加入新网络，重新打开 PiLens 后确认，三分钟未确认即由 NetworkManager 恢复旧网络。该功能不保证新网络已接通互联网，也不处理网页认证或企业 Wi-Fi。

## 测试

在开发机装 Flask、Pillow 和 FFmpeg，运行 python3 -m unittest -v。录像测试使用合成视频，无需摄像头；网络事务测试使用模拟器，不改主机网络。

### 界面原则

- 使用一致的产品导航和工具样式；直播只保留频繁的取景动作，看家设置、设备状态、录像库和网络各有明确位置。
- 尊重系统深浅色和减少动态效果设置；支持键盘操作、可见焦点、文本状态与触屏尺度。手动和安防不仅用颜色区分，也显示文字。
- 配网先试连再确认，可能断线的操作会先提示，现有安全限制和回退逻辑不变。
- 录制日期按设备上的日历显示；磁盘余量和循环策略归入录像库的存储区。正在查看的片段被其他会话删除或被循环清理时，提示片段已移除，不会自动切换到另一段录像。
