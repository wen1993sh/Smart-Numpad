# PCB V1 设计输入 · 2026-12-15

工程验证版，优先工厂 SMT。以下供画原理图和核对封装使用。[核心 BOM](BOM-V1.csv) 还缺电源反馈、补偿、保护、去耦及连接器等最终料号，不可直接投产。未询价或下单。

## 机械布局与扫描

沿用本地 19 键方案，保留独立语音键。若最终取消语音键，只留空 ROW0/COL3，同步减去一套轴、轴座、灯珠及二极管。EC11 按压另计，面包板上未测按压。

| 物理行 | 左 | 中左 | 中右 | 右 |
|---|---|---|---|---|
| 顶部 | IPS | IPS | 旋钮下方横向 2U Backspace | 同一键 |
| 1 | Num Lock | / | * | 语音 |
| 2 | 7 | 8 | 9 | − |
| 3 | 4 | 5 | 6 | + |
| 4 | 1 | 2 | 3 | Enter |
| 5 | 横向 2U 0 | 同一键 | . | Enter 延伸 |

[电气矩阵](Matrix-V1.csv)使用 5 行 4 列，顶部 Backspace 接 ROW4/COL1，ROW4/COL3 接旋钮按压。列上拉读取，逐行拉低，未选行高阻。每键从 COL 经开关到二极管阳极，阴极色环朝 ROW。原理图、丝印和固件保持同向。灯链按实际轴位布线，灯序另存映射。PCB V1 验证组合键与完整灯链。

## 控制器与引脚

选用 [ESP32-S3-WROOM-1-N16R8](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf)，16 MB Flash、8 MB PSRAM，板载天线朝板边。按[乐鑫原理图检查表](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)核对供电、EN、启动与 USB。天线避开电池、金属和大面积铜。

[GPIO 初分配](GPIO-V1.csv)使用 GPIO 编号，画图时再对模组焊盘号。30 路已分配，含 UART 焊盘。GPIO0 仅作 BOOT，EN 作 RESET；GPIO3 外部下拉用于 CHG_EN2，复核 JTAG 绑带；避开 45、46 启动脚和 35–37 八线内存占用脚。39–42 已作应用信号，不能同时接外部四线 JTAG。充电状态暂不分配 GPIO。保留 UART、地、3V3、VBUS、SYS 和 BAT 测试点。

屏幕顺序为 GND、3V3、12、11、15、16、10、48。最后一脚 BLK 台架悬空，正式板拟通过开漏拉低关背光。旋钮 A/B 用 13/14，按压经 D20 接 ROW4/COL3，GPIO41 改作 CHG_EN1。按键 7–9 改作行线，旧台架的加号切换映射不直接用于成品。

## MIC1 · 指定 INMP441

采用 INMP441ACEZ-R7 裸器件，按[TDK 数据表](https://product.tdk.com.cn/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf)核对封装和底视方向。台架只确认接口兼容，不能据此认定裸芯片来源。

| 脚 | 网络 | 接线 |
|---|---|---|
| 1 SCK | MIC_BCLK | GPIO4 输出 |
| 2 SD | MIC_SD | GPIO6 输入，100 kΩ 下拉 |
| 3 WS | MIC_WS | GPIO5 输出 |
| 4 L/R | GND | 左声道 |
| 5、6、9 | GND | 全部接地 |
| 7 VDD | 3V3 | 100 nF 紧靠 7 与 6 |
| 8 CHIPEN | 3V3 | 保持使能，停时钟待机 |

16 kHz × 2 槽 × 32 位 = 1.024 MHz，落在 0.5–3.2 MHz 范围。首次上电按 2^18 个 SCK 周期预留约 256 ms，现有 10 帧预热约 200 ms，正式固件需核对首次有效采样。底部声孔对准 PCB 非金属化开孔和壳体声道，避开轴座、升压电感及灯珠，交付贴片厂确认防堵孔工艺。

**供料风险**　[原厂停产通知存档](https://www.ic-components.nl/files/44/INMP441ACEZ-R7.pdf)覆盖该订货号。锁定封装前确认可追溯余料、贴装方式和批次，不擅自换型。缺料时先评估已有模块的结构空间和接线，不默认采购。

## 电源与 USB-C 草案

[电源预算与连接说明](Power-V1.md)列出限流状态和计算边界。

USB-C 5 V 经输入保护至 [BQ24074](https://www.ti.com/product/BQ24074) IN，BAT 接带保护和温度检测的单节 4.2 V 锂电池，OUT 为 SYS。CC1、CC2 分别下拉，D−/D+ 接 GPIO19/20，低电容 ESD 靠近接口。VBUS 检测须隔离掉电状态，禁止 5 V 直入 GPIO。

- SYS → [TPS63070](https://www.ti.com/product/TPS63070) → 3V3，供主控、屏幕、麦克风与逻辑。
- SYS → [TPS61023](https://www.ti.com/product/TPS61023) → 5V_LED，仅供 19 颗反贴 SK6812 MINI-E 和 [SN74AHCT1G125](https://www.ti.com/product/SN74AHCT1G125)。数据先拉低再断灯轨，验证关断隔离、掉电反灌及首灯误亮。
- 侧拨 OFF 硬件禁止两路转换器，保留充电。ON 后主控再决定 RGB_EN。低电量先禁灯，预留欠压关断。USB 维护时开机，BOOT 与复位独立。

### 进入原理图前的检查

1. 按实际批次单灯最大电流乘 19 核算灯轨。最低工作电压下估算 SYS 电流为 (3.3 × I3V3 / η3V3 + 5 × I_LED / ηLED) / V_SYS。核对电池、保护板、连接器、电感饱和及转换器热余量。未核准前默认关灯。
2. 区分 USB 枚举前后、电池单供、边充边用和关机充电。按主机允许电流配置限流与负载优先，不能沿用台架 USB 描述符的 100 mA 作为整机预算。按电芯规格和散热确定充电电流、TS、定时及外围值。
3. 先核对 19.05 mm 键距、三组稳定器、反贴开窗、屏幕接头和麦克风声道，再根据左侧电池仓实测净空选电芯。20 mm 壳厚仅为目标。全矩阵、RGB、供电及整机验收保留在首板。
