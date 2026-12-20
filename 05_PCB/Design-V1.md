# PCB V1 设计输入 · 2026-12-15

> 2026-12-20 [Review-13 整改 R6](Review/inputs/2026-12-19/G2-R6/README.md) · CE 经 D21 从 VBUS 偏置，DZ1 限压。R51/52/53 改 20k/10k/390k，J2 孔 0.75。以下旧值仅作历史。G1 增量待审，G2 未通过，禁接电与投板。

> 2026-12-19 [V1.8 G2-R5 电池增量](Review/inputs/2026-12-19/G2-R5/README.md) · 主工程已同步八页原理图。J2 两针原配直插，SW8 检测插头，RT1/RT2 板端贴芯，U2.4 改为低有效许可，R51/R52/R53 为 196k/100k/3.9M。旧四针和 CE 固定接地记录仅作历史。G1 增量待审，G2 未通过。602096P 极性、保护、探头固定、开关行程和动态裕量待核，禁止投单或接电。未进入布局。

> 2026-12-18 [第八轮结论](Review/Response-08-V1.8.md) V1.8 方案 M 的 G1 静态通过，RV17-03 关闭。G2 未通过，下一步按[料号清单](Review/G2-V1.8.csv)核对，暂停 Layout。以下为历史记录与设计依据。

> 2026-12-18 [V1.8 原理图及第七轮响应](Review/inputs/2026-12-18/V1.8/README.md) 方案 M 硬件不变。527 脚已建模，冲突检测已启用。Ground-IN 一组、130 项警告待审。下一步独立复审与 G2，未放行 Layout。下方旧记录按日期追溯。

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

屏幕顺序为 GND、3V3、12、11、15、16、10、48。最后一脚 BLK 台架悬空，正式板拟通过开漏拉低关背光。旋钮 A/B 用 13/14，按压经 D20 接 ROW4/COL3，GPIO41_SP 仅作备用测点。按键 7–9 改作行线，旧台架的加号切换映射不直接用于成品。

## MIC1 · ICS-43434（C5656610）

2026-12-16 用户确认 V1 使用停产余料，替代 INMP441。用户提供的嘉立创国内截图显示 5616 颗、标准型 SMT 专用，单颗档 25.97 元。仅代表查询时库存，未锁料。下单前复核可用量、批次、追溯及工艺。[TDK DS-000069 v1.2](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ds-000069-ics-43434-v1.2.pdf) · [停产记录](https://www.digikey.com/en/products/detail/tdk-invensense/ics-43434/6140298)

| 脚 | 网络 | 接线 |
|---|---|---|
| 1 WS | MIC_WS | GPIO5 输出 |
| 2 LR | GND | 固定左声道 |
| 3 GND | GND | 声孔周围四段同号焊盘 |
| 4 SCK | MIC_BCLK | GPIO4 输出 |
| 5 VDD | 3V3 | CMIC1 100 nF 就近接地 |
| 6 SD | MIC_SD | GPIO6 输入，RMIC1 100 kΩ 下拉 |

无 CHIPEN。每帧两个 32 位槽，24 位 I²S。无线 16 kHz 对应 1.024 MHz 低功耗模式，USB 48 kHz 对应 3.072 MHz 高性能模式。停用时停止 SCK 和 WS 并保持低电平。原台架结果保留，首板核对开机有效帧、声道、位对齐、底噪及增益。

项目派生封装 NP_D060 保留 C5656610 的焊盘与方向。按原厂图 13 和声孔建议（至少 0.5 mm），第 12 层圆形开口由直径 0.40 调至 0.60 mm，局部中心 (+0.786, 0) mm。底视引脚图与板顶视注意镜像，1 脚在库顶视左下。G2 需复核开口加工属性、四段地焊盘及钢网，声孔禁上锡。避开轴座、灯珠及升压电感。未进行板级开孔或布局。

## 电源与 USB-C 草案

[电源预算与连接说明](Power-V1.md)列出限流状态和计算边界。

USB-C 5 V 经输入保护至 [BQ24074](https://www.ti.com/product/BQ24074) IN，BAT 接带保护和温度检测的单节 4.2 V 锂电池，OUT 为 SYS。CC1、CC2 分别下拉，D−/D+ 接 GPIO19/20，低电容 ESD 靠近接口。VBUS 检测须隔离掉电状态，禁止 5 V 直入 GPIO。

- SYS → [TPS63070](https://www.ti.com/product/TPS63070) → 3V3，供主控、屏幕、麦克风与逻辑。
- SYS → [TPS61023](https://www.ti.com/product/TPS61023) → 5V_LED，仅供 19 颗反贴 OPSCO SK6812MINI-E（C5149201，限 [SK6812MINI-E-012 B/1](https://datasheet.lcsc.com/datasheet/pdf/0907a34a701b4aef568078003f6e9eae.pdf?productCode=C5149201) 12 mA 版本，禁止相似替代，1 GND、2 DIN、3 VDD、4 DOUT） 和 [SN74AHCT1G125](https://www.ti.com/product/SN74AHCT1G125)。数据先拉低再断灯轨，验证关断隔离、掉电反灌及首灯误亮。
- V1.7 方案 M 侧拨 OFF 时断开主轨与灯轨，仅保留充电及电池保护支路，不枚举，允许电脑睡眠后仍供电充电。ON 且 BAT_OK 才能启动。J2 四针、U6 B 版门控、Q7 钳位保留。GPIO3 只按本次授权后的有效 SOF 触发 U7，GPIO41 无充电许可功能。见 [电源约束](Power-V1.md)。低电量先禁灯，预留欠压关断。USB 维护时开机，BOOT 与复位独立。

### 进入原理图前的检查

1. 按实际批次单灯最大电流乘 19 核算灯轨。最低工作电压下估算 SYS 电流为 (3.3 × I3V3 / η3V3 + 5 × I_LED / ηLED) / V_SYS。核对电池、保护板、连接器、电感饱和及转换器热余量。未核准前默认关灯。
2. 区分 USB 枚举前后、电池单供、边充边用和关机充电。按主机允许电流配置限流与负载优先，不能沿用台架 USB 描述符的 100 mA 作为整机预算。按电芯规格和散热确定充电电流、TS、定时及外围值。
3. 先核对 19.05 mm 键距、三组稳定器、反贴开窗、屏幕接头和麦克风声道，再根据左侧电池仓实测净空选电芯。20 mm 壳厚仅为目标。全矩阵、RGB、供电及整机验收保留在首板。
