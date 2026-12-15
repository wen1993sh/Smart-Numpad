# V0.1 串口收音测试

本工程与 usb-mic 分开。用右侧 USB UART，左侧 OTG 空置。麦克风接线见 [USB 工程](../usb-mic/README.md)。固件按 ESP32-S3 N16R8 配置，使用八线 PSRAM。

从项目根目录在本机 PowerShell 编译，关闭本机启动时卡住的编译缓存。

```powershell
# 编译请使用 ESP-IDF 5.5.5 PowerShell，串口号按本机修改
$env:IDF_TARGET='esp32s3'
$env:IDF_COMPONENT_MANAGER='0'
$env:IDF_CCACHE_ENABLE='0'
Set-Location 04_Firmware\mic-test
idf.py -B build-test -DCCACHE_ENABLE=0 build
```

确认设备端口和原固件备份后，用以下命令烧录。COM17 是首次检测到的串口。

```powershell
idf.py -B build-test -p COM17 flash
python record.py COM17 --ping
```

只检查连接时保留 --ping。正式测试时运行 `python record.py COM17`，出现 Recording 后保持安静两秒、说一句话、末尾留两秒。文件保存在运行命令的目录下。敲键时再测一次。

程序收到 R 后才打开 I²S，丢弃前 200 ms，再取左声道 160000 个采样。每半秒打印一次峰值。录完后以 460800 波特率回传 PCM16，电脑校验长度与 CRC32 后写入 16 kHz 单声道 WAV。每秒 RMS 反映音量变化。CRC 只检查传输完整性，人声清晰度需听回放确认。

## 2026-12-14 首次实测

COM17 CH340，ESP32-S3 rev 0.2，16 MB Flash，8 MB PSRAM。原始整片备份在本机 .local-test/original.bin，SHA256 见同目录 original.sha256。ESP-IDF 5.5.5 和 esptool 4.12.0 烧录校验通过，握手 MIC_READY。

第一次采音文件 mic-20261214-222359.wav，160000 点，CRC32 通过，未检测到满幅削波。原音存在低频起伏。运行 python preview.py 录音文件路径 可生成 80 Hz 高通并调整音量的 -voice.wav 试听副本。滤波后每秒 RMS 为 85、57、1741、1689、1781、1084、1125、1187、544、366。用户回听反馈为人声清楚、声音略轻、无可闻杂音，未指定回听版本。基础采音通过。另生成 -voice-plus3.wav 供比较，在高通试听版基础上增加 3 dB 并限制峰值。敲键复测结果见下文。

现有键盘敲键测试 mic-20261214-222749.wav，10 秒，CRC32 通过，无满幅削波。80 Hz 高通后、增益前每秒 RMS 为 127、129、87、95、80、94、75、55、22、20。试听版增益 16 倍。第 3 至 8 秒电平明显低于首轮，用户回听确认人声清楚，青轴键盘敲击声也能听见。口述嘴到麦克风至少约 25–30 cm。现有键盘旁的拾音测试通过。尚未测试轴体与麦克风共用外壳时的振动传声，六键样机装配后复测。
