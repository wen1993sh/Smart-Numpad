# V1.7 补充证据 · RV13-10 与方案 M 器件初核

基线为 [5d7a0fc 交审包](../inputs/2026-12-17/V1.7/README.md)。在副本打开原理图，复验后逐文件比对源工程哈希一致。未修改设计或全局规则。建议将 RV13-10 的规则交付项交独立审查方复核，G1/G2 仍未通过，G3–G5 不适用。

## 嘉立创专业版 4.1.128 实际规则

在第 1 页选择「设计 → 设计规则 → 导出配置」，取得 [原始 JSON](Rules.json) 和 [平铺表](Rules.csv)。这是复验现场配置，不能追溯证明此前每个开关的状态。105 条记录中 39 条 enforce=true，66 条引脚类型组合 enforce=false。界面「连接 → 引脚冲突检测」总开关关闭。level 为 0 致命错误、1 错误、2 警告、3 提醒、4 忽略。BI-BI 为 4。未为求通过增删豁免。

同一副本等待 sch_Document.waitForAllDocsConsistent 后运行 sch_Drc.check(true,false,false) 和 sch_Drc.check(true,false,true)。[本次返回值](ERC-repeat.json) 严格检查 false，0 错误，113 个 ATTRMATCHCODE 和 17 个 CHECKFLOATPIN。按规则、类型、图页及图元 ID 多重集与原始 ERC.json 一致。显示名称中的会话编号有变化。逐项沿用[原处置表](../inputs/2026-12-17/V1.7/ERC-disposition.csv)。

运行 python 05_PCB/Review/V1.7-evidence/audit.py 重建 CSV 并执行断言。逐个匹配符号 partId、引脚编号和 enet，得到 [527 脚](Pins.csv)，其中 510 已接，17 未接，189 个位号全部使用 INOUT。即使仅开启总开关，双向对双向仍忽略。**零错误不能证明不存在输出相连。** 建议先在独立副本按原厂定义校正有源器件的电源、输出、输入与开漏类型，GPIO 按实际用途复核，避免批量把所有引脚改成固定方向。

## 人工复核与自动回归

脚本锁定以下八网的完整端点。未发现下列网有两个明确的推挽输出硬连。此判断不扩展到其他网络或瞬态。

- BAT_OK 为 U6.1 输出，接 SWP.2 与反馈。EN_3V3 由 SWP.3 送至 U3.14，R7 下拉。UV_REF 为 U6.5 至 U6.4，UV_IN 为分压、反馈与 Q8 钳位至 U6.3。
- CHG_EN2 从 U1.15 至 U7.2，USB_ALIVE 从 U7.5 至 Q9 栅。BQ_EN 为 Q9 漏极、R66 上拉与 U2.5/6 输入。GPIO41_SP 只接 REN1 和 TP21。

## G2 首批订货号与规格核对

|位号|证据与结论|仍需确认|
|---|---|---|
|U6 C20345924|[TI TLV3012B](https://www.ti.com/lit/ds/symlink/tlv3012b.pdf) DBV 六脚，OUT、V−、IN+、IN−、REF、V+ 与图一致|B 版限定，封装尺寸、阈值及上电|
|U7 C352969|[TI SN74LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) DCU 八脚。1–4 为 A、B、CLR、GND，5 Q、6 Cext、7 Rext/Cext、8 VCC；C55 跨 6/7，R65 接 7 至 3V3|全温脉宽、启动及边沿|
|Q9 C727149|[TWGMC 2N7002](https://www.lcsc.com/product-detail/MOSFETs_TWGMC-2N7002_C727149.html) SOT-23。商城列 7.5 Ω 条件为 10 V，不能用于证明 3.3 V 导通。Q1/3/4/7/8 同料|3.3 V、10 kΩ 时要把节点拉至 0.4 V，单看上拉需吸收 0.29 mA。核最低栅压、温漂和漏电，实测低电平|
|R65、R66|[C25819](https://www.lcsc.com/product-detail/_UNI-ROYAL-Uniroyal-Elec-_C25819.html) 47 kΩ、[C25804](https://www.lcsc.com/product-detail/Chip-Resistor-Surface-Mount_Uniroyal-Elec-0603WAF1002T5E_C25804.html) 10 kΩ，均 0603、1%、100 mW|温漂及贴片方向图核对|
|C55|[C14663](https://www.lcsc.com/product-detail/_YAGEO-_C14663.html) 100 nF、50 V、X7R、0603|偏压、温漂及老化后的有效容量|

仅核对公开资料和已导出引脚，不视为现货、SMT 可用、实物尺寸或全温签核。保留原 BOM 状态和[首板测量表](../Measurements-06.csv)。
