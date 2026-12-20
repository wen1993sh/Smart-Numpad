# V1.8 G2-R5 · 电池电路增量送审

2026-12-19 · 基于 [R4](../G2-R4/README.md) 和 [Review-12 §4](../../../Review-12-V1.8-G2-R4.md)。请独立复查以下增量，尤其是 CE 返回路径、插头检测和欠压裕量。RV13-07 仍开放。**禁投单，禁按暂定极性接通电池。**

## 同次保存的证据

嘉立创 EDA 专业版 4.1.128，独立副本。打开[工程](Numpad-V1/Numpad-V1.eprj3)需下载整个 Numpad-V1 目录。[八页保存与重叠检查](Save.json) · [格式复核](Validate.json) · [PDF](Numpad-V1.pdf) · [PNG](PNG/) · [新增第八页](PNG/SCH_Schematic1_8-08_Battery_2026-12-19.png) · [enet](Numpad-V1.enet) · [Protel](Protel.net) · [原生 BOM](BOM-client-UTF16.tsv) · [逐位 BOM](BOM.csv) · [装配](Assembly.csv) · [分组](Groups.csv) · [焊盘](Pads.csv)。两次成功导出的网表、原生 BOM、保存回执及 ERC 一致。R4 备份及失败中间件不进入交付。

## 变更及边界

1. 第 5 页删去四针 J2 实例，U2.4 从固定 GND 改 CHG_CE_N。第 8 页 J2 为 [JST S2B-PH-K-S(LF)(SN)](https://www.jst.com/wp-content/uploads/2025/06/ePH.pdf)，C173752，节距 2 mm，库孔 0.85 mm，1 方焊盘 BAT、2 圆焊盘 GND **暂定**。原装两线直插，不做转接。商品标注的反向 PH2.0 不足以证明匹配。按[602096P 选项证据](../BAT1-602096P/README.md)核对线端、正负极、线规、保护版本与出线净空。最大包体 102 × 21 × 6.5 mm 仅通过毛占位筛查。
2. 第 7 页 R64 改 47 kΩ。第 8 页 [SW8 ESE18L11B](https://industry.panasonic.com/ap/en/products/control/switch/detector/number/ese18l11b) 常开，库符号 1/2 为检测触点，3/4 同接地。仅完全就位时 PACK_ID 接地，移除时 R64 上拉使 Q8 钳位 UV_IN。SYS 3–4.5 V 下，仅 R64 支路约 63–97 µA。需绝缘机械联动，插到底才闭合，拔出先断。普通 PH 座不自带此功能。尚未证明机构可达、触点粘连安全、端子退针或断线可被检测，开关只能检测插头。不得以外壳压住开关。
3. RT1、RT2 均为 [103AT-2](https://www.semitec.co.jp/uploads/2013/11/all-thermistor-l.pdf#page=9)，库孔距 2.54 mm，板端插件独立固定，需核探头至电芯距离、防脱、绝缘和热滞后。RT1 直接接 TS。RT2 由 SYS 经 R70 偏置，独立于 CE 和主控。按实选 200/124/187 kΩ 替代预研 200/125/185 kΩ，窗口下、上限分别为 187/511 和 311/511 倍 SYS。[U8 TLV7032DGKR](https://www.ti.com/lit/ds/symlink/tlv7032.pdf#page=4) 的 1、7 脚分别在高温、低温正常时输出高。两路栅极各有下拉。C57 为 SYS 去耦。
4. U2.4 由 R74 10 kΩ 拉向 SYS。两路有效时 Q10、Q11 才串通至 PACK_ID，再由闭合的 SW8 回地。窗口异常或开关断开时设计意图为 CE 高禁充。CE 低只是许可之一，仍受 TS 和原方案 M 的 EN1/EN2 约束。稳态 3 V 时将 CE 压至 1.4 V 时 R74 提供约 160 µA，需扣除 CE 内下拉和漏电。上电 SYS 未建立、关机/挂起、掉电反灌、CE 内下拉、两管体二极管、插拔瞬态及温度恢复未做实测。须复核在位信号被 CE 支路反向影响的风险。不可宣称全故障安全。
5. 第 6 页 R51/R52/R53 设计值 196 kΩ/100 kΩ/3.9 MΩ。[压力计算](../BAT1-window/uv.py)及[数据](../BAT1-window/uv.csv)给出上升 3.573–3.896 V、下降 3.357–3.754 V。按系列页 3.3 V 边界，低角仅余 57 mV。1 µA 向地漏电可将门限抬高约 196 mV，最高启动点接近 4.092 V。反向误差、C51 延迟、压降和无线脉冲需复核。保留缺包禁启及亏电等待。BAT_OK 不承担电池保护板职责。
6. [温窗脚本](window.py)按真实网表核阻值，SYS 3/4.5 V，电阻 ±1%、NTC ±5%、比较器等效 ±20 mV，后两项为筛查假设。[2048 种静态组合](window.csv)中 5、10、45°C 及 RT2 开短路均拒绝，20、25°C 均允许，40°C 有 122/256 提前拒绝。电气正常但脱离电芯不在此模型内。25°C 两分压支路约 156–234 µA，另计比较器、两路下拉、R64、R74 及既有静耗。开关在位且两输出高时 R74 额外约 0.30–0.45 mA，即使未插 USB 也需计入。
7. 沿用 [BQ24074](https://www.ti.com/lit/ds/symlink/bq24074.pdf) USB100、RSET 3.01 kΩ、ITERM/TMR 默认。按[系列表复核](../BAT1-602096P/Series.md)，终止高角 13.09 mA 可能早于标准方法 12 mA，保留原值待核。4.23 V 上角、预充、定时、保护动作及恢复待证。限亮仍按[预算](../G2-supplement/README.md)待实现，默认关灯。12/255 全白平均与 2.509 A 重叠压力峰值分开验证，未批准全灯或按 3 A 连续使用。

## 门槛

- G1 自检完成，独立复审待定。[ERC 原文](ERC.json) gate=false，未清零。按 [R2 设置](../G2-R2/ERC-settings.md)和[既有规则](../../2026-12-18/V1.8/Rules.json)调用 sch_Drc.check(true,false,false/true)，未另取得界面配置快照。Ground-IN 34 个对象较 R4 少 U2.4，ATTRMATCHCODE 126 个、CHECKFLOATPIN 17 个，[逐项处置](ERC-disposition.csv)。[规范检查](SCH-check.txt) 16 错 587 警告，其中第八页新增两项为沿用项目无标准 A4 图框和无分区矩形风格，另有 48 条格式警告。图面分 A/B/C，未重画旧页。
- [复核脚本](verify.py)检查八页哈希、保存及重叠、原有脚表、增量网络、Protel、原生 BOM 和装配覆盖。比较时忽略页序引起的 Channel ID 变化。仅 J2 与 U2 原有接线变化，三颗电阻改料，新增 14 位。设计规则仅增加七条新网络的默认项。[核验记录](verify.txt)。复跑顺序为 python -B tables.py、python -B verify.py、python -B window.py。
- G2 未通过。除前述实物与保护证据外，新器件封装及安装条件待独立审查。Q9、ENC1 沿用 R4 结论。G3–G5 不适用，未进入 PCB 布局或生产。
