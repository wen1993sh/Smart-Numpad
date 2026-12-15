# 第一步：把 INMP441 做成 Windows USB 麦克风

硬件用已购 ESP32-S3-N16R8 双 USB-C 开发板、INMP441 兼容模块、杜邦线和一根支持数据传输的 USB-C 线。第一轮只接麦克风。USB 是台架调试链路，成品的键盘和麦克风均须能拔掉键盘上的线使用。

## 断电接线

按模块丝印逐根接，兼容板的排针顺序可能不同。开发板侧按 GPIO 含义接，丝印可能只写数字。GPIO4–6 是本台架的分配。

| 麦克风端 | S3 端 | 用途 |
|---|---|---|
| VDD / VCC | 3V3 | 供电，勿接 5V |
| GND | GND | 共地 |
| L/R / LR | GND | 固定左声道 |
| SCK / BCLK | GPIO4 | I²S 位时钟 |
| WS / LRCK | GPIO5 | I²S 帧时钟 |
| SD / DOUT | GPIO6 | 麦克风数据输出 |

尽量用短线，给模组的进声孔留出空间。如果已经确认模块没有为 SD 提供下拉，可按器件资料在 SD 与 GND 间加 100 kΩ。检查 3V3 和 GND 后再上电。屏幕、EC11、轴体和电池留到各自的台架步骤。

## 编译与接电脑

在 Windows 安装 ESP-IDF 5.x（建议 5.5 系列），用其 ESP-IDF 终端打开本目录。首次构建会联网下载锁定版本的乐鑫 UAC 组件。工程交付为源码，需本地编译后烧录。

```powershell
idf.py set-target esp32s3
idf.py build
idf.py -p COM5 flash
```

把 COM5 换成设备管理器里实际出现的串口。双口板优先从标有 UART 或 COM 的 USB 转串口烧录。若自动进入下载模式失败，按住 BOOT，短按 RESET，松开 BOOT 后重试。烧录完成后拔掉串口线，把数据线移到接 S3 原生 USB 的接口，常见丝印为 USB 或 OTG，具体以板上标注为准。运行态原生口会枚举为音频设备，UART 侧可用于单独查日志。

固件把 I²S 左时隙转换成 48 kHz、单声道、16 位 PCM，通过 USB Audio Class 2.0 发布输入设备 `Numpad USB Mic`。应用打开输入流时即可收音。这轮直接录制原声，专用语音键后加。

## 验收

1. 在 Windows「设置 → 系统 → 声音 → 输入」找到并选中 `麦克风 (usb uac)`（也可能显示产品名 `Numpad USB Mic`），说话时确认输入电平有变化。
2. 用 Windows 录音机录正常坐姿说话与边敲键边说两段，回放检查声音清晰度、断续和削波。
3. 在实际使用的 GPT 和微信客户端试录。应用无设备选择时，可先将该麦克风设为系统默认输入并重新打开应用。网页还要检查站点麦克风权限。
4. 拔线再插一次，确认输入设备恢复。设备未出现时先检查端口和线。设备出现但没声时检查应用权限、3V3、L/R 接地和 SCK / WS / SD 接线。

[乐鑫 USB UAC 文档](https://docs.espressif.com/projects/esp-iot-solution/en/latest/usb/usb_device/usb_device_uac.html) · [TDK INMP441 数据手册](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)

## 2026-12-14 实机验证

ESP-IDF 5.5.5，16 MB Flash，右侧 USB UART（COM17）烧录并校验成功。移线至左侧 USB OTG 后，Windows 通过 usbaudio2 驱动识别设备。UAC 1.3.2 的控制接口字符串为 usb uac，因此 Windows 本机输入名为「麦克风 (usb uac)」。

在项目根目录运行 python 04_Firmware/usb-mic/check_input.py 可查询格式。确认只有本板匹配该输入名称后，加 --record 录制 10 秒。首次实录 mic-usb-20261214-223245.wav，48 kHz 单声道 PCM16，共 480000 点，无满幅削波，未发现整段 10 ms 全零。试听副本由 python 04_Firmware/mic-test/preview.py mic-usb-20261214-223245.wav 生成，80 Hz 高通及 16 倍增益仅用于试听。用户已确认回听、GPT 语音输入和微信使用均通过。
