# BAT1 / BATW · 现货成品筛选 · 2026-12-19

**RV13-07 保持开放。用户只接受直接购买的标准成品，无需定制。** 目前未核实到兼顾购买、装配和保护要求的 SKU。原先的定制包建议撤回，未改 R3、未下单、未联系厂商。可选购成品与可直接插入现板分开判定。

## 采购核查

|来源|可核实信息|本版处理|
|---|---|---|
|[BatterySpace CU-J450-V3](https://www.batteryspace.com/Polymer-Li-Ion-battery-3.7V-1500mAh-5.55Wh-3A-rate-703562-2C-2.aspx)|有标准选项和数量栏，页面列交期 5–10 工作日。1500 mAh 软包，68×35×7.5 mm，保护板、10 kΩ 温感，最大 3 A，三针 Molex 5023510300。|超出 29 mm 占位宽度 6 mm，接口不合。未确认中国大陆配送。|
|[BatterySpace CU-J890R-V1](https://www.batteryspace.com/Li-Ion-18650-Battery-3.65V-2600mAh-9.49wh-3A-rate-LR1865SK-3-wires.aspx)|标准选项，2600 mAh，保护板限 3 A，10 kΩ 温感，三针 Molex。|整包直径 20 mm 已占满外壳厚度目标，接口不合。|
|[LiPol LP14430A](https://www.lipobattery.us/cb-certificate-li-ion-battery-lp14430a-650mah/)|圆柱，650 mAh、最大 3 A，温感、保护板和三针 Molex 51021-0300。厂商写明样品 5 件起，视库存供货。|未核实单件零售、整包外形及持续额定。不能按四针直插。|
|[LiPol LPHD6125048、LPHDA620072](https://www.lipolbattery.com/5C-LiPo-Battery.html)|目录 700 / 1800 mAh，5C 是电芯参数。|未核实具有匹配温感、保护及线束的零售整包。排除定制路线。|
|[FPBattery LP102580](https://www.fpbattery.com/wp-content/uploads/2024/04/fpbattery-102580-3.7V-2500mAh-Lithium-Polymer-Battery-Specification.pdf)|2.5 A 连续，3C 仅 1 ms，充电 0–45°C。|无合格温度线证据，维持仅作尺寸参考。|

## 电气和结构约束

- [R3 BOM](../G2-R3/BOM.csv) 和实际网表中，J2 为 JST XH 四针 1 BAT、2 TS、3 GND、4 PACK_ID。现设计由电池侧 4 接 3 表示在位。缺包时 R64 上拉、Q8 钳低 UV_IN。普通三线包缺该触点。固定在主板上短接 3/4 会失去检测，三针转四针的常驻转接线也可能只识别线束。不同意直接旁路。若获授权，另行评估让主板适配标准三线成品，重新验证缺包与插拔，不动冻结工程。
- [电池仓](../../../../../07_Enclosure/L-Board-Layout.md) 29×96 mm 和 20 mm 外厚都是试摆目标。表中剩余量未扣外壳、内托、线束、膨胀、PCM 与尺寸公差。不得据此直接出板框。
- [预算](../../../../Power-V1.csv) 的 3 V SYS 脉冲约 2.509 A。保留 3 A 级初筛，仍须核整包持续与脉冲、保护释放、温升、接插件及线束。以 3.70 V 空载和 BAT_OK 下降压力高端 3.4974 V 算，3 A 下电芯至 BAT 允许的总等效压降电阻约 67.5 mΩ，仅为敏感性场景。目录额定与 SYS 脉冲的差值不代表实际峰值裕量。
- [TI BQ24074 §9.3.5](https://www.ti.com/lit/ds/symlink/bq24074.pdf) 结合 [R3 复算](../G2-R3/Corners.csv)。恒压 4.16–4.23 V，预充约 23–35.57 mA，编程 262–327 mA，实际还受 USB100、负载及温度限制。TMR 浮空快充计时 4–6 h，限流时会动态减慢。按恒流理想化折算约 1049–1963 mAh，典型 1480 mAh。大包需验证充满前超时风险。该估算未含恒压尾段、实际起始电量和动态行为，不能当容量上限或充满保证。表内 100/70 mA 为补入标称容量的假设净流，未作续航承诺。
- 10 kΩ 只描述一个温度点。核 [103AT 曲线](https://www.semitec-global.com/uploads/2022/01/P12-13-AT-Thermistor.pdf)、热耦合、整包允许温区及关断公差。现有 TS 标称约 0–50°C，不能据此保证 0–45°C 的电芯安全窗口。不得屏蔽温控。需核充电终止、过放保护释放和低电压恢复。

在本目录运行 python -B check.py 重建 [对比表](comparison.csv)，见 [复算记录](result.txt)。脚本核 R3 散列和关键脚网，产品页数据按上表手工录入，不代表实时存货。G1 维持原静态结论，G2 未通过，G3–G5 不适用。
