# ESP32-S3 固件和 Windows 工具

当前开发入口为 [ble-key](ble-key/README.md)，含三键、旋钮和无线麦克风。它直接编译相邻目录的 [wifi-mic/main/main.c](wifi-mic/main/main.c)，请保留整个目录结构。各工程分别烧录，切换工程会替换现有应用。

| 工程 | 用途 | 电脑端入口 |
| --- | --- | --- |
| [mic-test](mic-test/README.md) | 右侧 UART 录制 10 秒，16 kHz 单声道 PCM16 | record.py、preview.py |
| [usb-mic](usb-mic/README.md) | 左侧 OTG 输出 UAC 2.0，48 kHz 单声道 PCM16 | check_input.py |
| [wifi-mic](wifi-mic/README.md) | 局域网定长或连续收音，源为 16 kHz 单声道 PCM16 | pair.py、receive.py、live.py、check_cable.py |
| [ble-key](ble-key/README.md) | 共用无线采音，增加 BLE HID 键盘与媒体控制 | check_three.py、check_dial.py、observe_volume.ps1 |

## 在另一台电脑上继续

1. [断电核对接线](../02_Hardware/Bench.md)。实机为 ESP32-S3 N16R8，右侧 USB UART 烧录，左侧 OTG 用于 USB 麦克风。COM17 是原机器的例子。不要直接擦除整片闪存，里面有配网信息与蓝牙绑定。
2. 在 ESP-IDF 5.5.5 PowerShell 中用下列命令构建当前工程。台架使用 Python 3.11、esptool 4.12.0。USB 工程需要启用组件管理器，首次构建联网获取锁定依赖。
3. 另开普通 Windows PowerShell，从仓库根目录安装接收端依赖。建议使用带 tkinter 的 Python 3.12。启动脚本使用 PATH 中的 python，使用虚拟环境时从已激活的终端启动。
4. 首次配网或缺少本机密钥时运行配网窗口。新配对会替换开发板上的旧密钥，原电脑需重新配对。若当前电脑已配对，可先用 receive.py 检查，不加 --record 不采音。

```powershell
# ESP-IDF 终端，仓库根目录
Set-Location 04_Firmware/ble-key
idf.py set-target esp32s3
idf.py -DCCACHE_ENABLE=0 build
# 核对板型、备份和实际端口后再执行
idf.py -p COM17 flash
```

```powershell
# 普通 PowerShell，仓库根目录
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install -r 04_Firmware/requirements.txt
python -m serial.tools.list_ports
python 04_Firmware/wifi-mic/pair.py --port COM17
python 04_Firmware/wifi-mic/receive.py
python 04_Firmware/ble-key/check_dial.py --port COM17 --seconds 60
```

旋钮初始模式只计数，确认顺时针为正后加 `--mode +` 启用音量，方向相反用 `--mode=-`，停用用 `--mode 0`。首次测试前暂停播放。Windows 蓝牙里选择 Smart Numpad，数字输入需开 Num Lock。若升级后仅识别键盘，移除该设备并重新配对。

无线实时接收需要 [VB-CABLE](https://vb-audio.com/Cable/)。运行根目录的启动脚本后会持续采音，应用选 CABLE Output，结束时关闭窗口。首次及重连后留约两秒安静时间。普通运行不保存录音。配对密钥、设备地址、原厂备份、音频和本机工具链均不随仓库分发。板上 NVS 未加密，限可信环境。详见[实测结果和限制](../03_Prototype/V1/Results.md)。
