# 4.1.128 原理图检查复现

使用 V1.7 交审工程副本，逐页打开并等待编辑器一致，保存、检查重叠。在“设计 → 设计规则 → 连接”启用引脚冲突检测并确认保存，重新打开确认开关，再用“导出配置”保存 [Rules.json](Rules.json)。复核者请先比对本机设置，在隔离副本加载本配置再检查，不能假设 eprj3 会携带此开关。本次为该客户端启用了开关，未改消息等级。对照 [旧规则](../../../V1.7-evidence/Rules.json)，39 项常规规则和 66 项连接组合现均 enforce=true。OUT-OUT 和 Ground-IN 为错误，OUT-IN、BI-BI 为忽略。普通输出接输入是正常连接，未采纳把 OUT-IN 提升为冲突的做法。

同一会话调用 eda.sch_Drc.check(true,false,false) 返回 false，再用 check(true,false,true) 取明细。未设豁免。原文见 [ERC.json](ERC.json)，每个对象处理见 [ERC-disposition.csv](ERC-disposition.csv)。Ground-IN 为一个 GND 网络组，列出 31 个 Ground 和 4 个 IN。后四个固定电平用途如下，保留真实类型与原连线，待独立审查，不按 35 处短路解读。

|脚|核对结果|
|---|---|
|MIC1.2|[TDK ICS-43434 Pin Functions](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ds-000069-ics-43434-v1.2.pdf) LR 低选左声道。|
|U2.4|[BQ24074](https://www.ti.com/lit/ds/symlink/bq24074.pdf) CE 低允许充电，限流与待机另由 EN2/EN1 控制。|
|U3.15|[TPS63070](https://www.ti.com/lit/ds/symlink/tps63070.pdf) VSEL 拉低禁用第二反馈支路，FB2 可悬空。|
|U7.1|[SN74LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) A 固定低、CLR 高，允许 B 上升沿触发。|

引脚模型按应用定义。[U1 模组](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) 按 GPIO-V1、Design-V1 和矩阵方向，未用通用脚、USB 双向及未分配用途保留 BI。行线与 BLK 用 Open Collector 表示只拉低或高阻。NMOS 漏极按下拉建模，PMOS 开关通路用 Passive，栅极为 IN。电源输入和输出共用 Power，由 Nets.csv 标明来源。U3 电感端及 [U4 SW](https://www.ti.com/lit/ds/symlink/tps61023.pdf) 用 BI 表示开关节点，不按逻辑推挽。充电与计时阻容端按 Passive，模拟检测输入仍为 IN。[U5](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) 和麦克风三态输出按 OUT 保守检查。[U6 B](https://www.ti.com/lit/ds/symlink/tlv3012b.pdf) OUT、REF 分别为推挽与参考输出。[灯链](https://datasheet.lcsc.com/datasheet/pdf/0907a34a701b4aef568078003f6e9eae.pdf?productCode=C5149201) 按 DIN、DOUT 区分。连接器、触点、ESD、测点等按 Passive。外部驱动、跨阻容与开关路径、上电复用状态及功率反灌仍须分别检查。
