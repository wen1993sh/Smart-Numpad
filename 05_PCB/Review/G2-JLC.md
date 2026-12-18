# 嘉立创工艺预审 · Smart-Numpad G2-R1

2026-12-18 查阅嘉立创国内站。依据 [候选工程](inputs/2026-12-18/G2-R1/)、[采购勘误](inputs/2026-12-18/G2-R1.1/) 和 [Review-09](Review-09-G2-R1.md)。尺寸单位 mm。按 FR-4、外层成品铜厚 1 oz、绿色阻焊和标准型 SMT 做条件筛查，层数与表面处理尚未选定。建议先向板厂发[咨询单](G2-JLC-Questions.md)的第一部分。未向外发送资料，未改图。

## 公开能力与工程对照

**ENC1 是明确的公差缺口。** [嘉立创能力表的孔径公差](https://www.jlc.com/portal/vtechnology.html)给出常规插件孔相对标称 −0.08 至 +0.13。[Alps D-7、D-8 图 2](https://tech.alpsalpine.com/assets/catalog/product-catalog-ec-all.en.pdf#page=8)给出五孔 Ø1.00–1.10。当前 Ø1.05 的常规范围为 0.97–1.18。要保证不低于 1.00，标称需 ≥1.08，要保证不高于 1.10，标称需 ≤0.97，无法同时成立。调整中心值解决不了。能力表给多层沉金或 OSP 的指定压接圆孔 ±0.05，而[下单说明](https://www.jlc.com/portal/server_guide_4110.html)只列多层沉金。EC11 是焊接插件，不能自行套用压接孔承诺。优先问五孔能否单独控成品尺寸，再决定板材工艺。

**ENC1 固定脚与 J1 固定槽。** [板厂钻孔与焊环能力](https://www.jlc.com/portal/vtechnology.html)列双面有铜槽宽、长下限 0.50、1.00，多层 0.35、0.70。J1 两组槽 0.60×1.70 和 0.60×1.40 均满足，长宽比 2.83 和 2.33。1 oz 下单边焊环 0.20 达多层推荐值，双面介于极限 0.18 与推荐 0.25 之间。以常规金属化槽公差筛查，0.60 宽对应 0.52–0.73，仍须对照[现售料](https://www.lcsc.com/product-detail/C3020560.html)及 [GCT 图纸](https://www.mouser.com/catalog/specsheets/Global_Connector_Technology_usb4105.pdf)。ENC1 固定脚槽 1.50×3.00，单边最小焊环 0.40，长宽比恰为 2。能力表建议 ≥2，[下单说明](https://www.jlc.com/portal/server_guide_4110.html)写 >2，且有铜槽不能保证直角。圆端与矩形角部差异仍须核对，不能据此直接加长槽或改矩形。

**J1 定位孔有清铜风险。** 按[下单说明的无铜孔处理](https://www.jlc.com/portal/server_guide_4110.html)，双面及多层板的无铜孔周边可能清除 0.20 的铜。按嵌入库两 Ø0.65 圆孔作 NPTH 筛查，孔边至 B1/B12 矩形铜的最近距离均约 0.1451。若按名义孔外扩 0.20，处理范围进入焊盘约 0.055。需核对实际钻孔分类及处理后的焊盘边界，不能推断整块焊盘失效。

**U3 的问题在开窗保留。** [能力表](https://www.jlc.com/portal/vtechnology.html)按铜焊盘边距区分阻焊桥，1 oz 绿油要求 ≥0.10，黑白 ≥0.13，2 oz 为 ≥0.20。U3 最小铜间距 0.150，符合前两档，不能套用 2 oz。图形中的最小阻焊开窗间距 0.125，不等于铜间距。按[阻焊设计说明](https://www.jlc.com/portal/server_guide_34402.html)，新单按 1∶1 处理，特殊尺寸应备注并确认生产稿。1–6、14–15 外扩 0.05，7–13 内缩 0.05，后者超出公开常规非负扩展口径。按 [TI 示例](https://www.ti.com/lit/ds/symlink/tps63070.pdf)及 R1 偏差说明要求逐脚确认，不能推断板厂会保留或一定会放大。

**MIC1 声孔靠近地环。** 按 [NPTH 公差](https://www.jlc.com/portal/vtechnology.html) ±0.10 估算，Ø0.60 成品约 0.50–0.70。四段地铜距孔边最小约 0.2124，略超 0.20。若仅将同心孔径加大 0.10，余距约 0.1624。后者为尺寸敏感性分析，不代表 CAM 按成品上限清铜，也未计钻偏。需确认地环实际保留、声孔不堵与四段密封。[TDK 图 13/14](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ds-000069-ics-43434-v1.2.pdf)为器件参考，不能代替贴装厂签核。

**标准型 SMT 与钢网。** [嘉立创工艺说明](https://www.jlc.com/portal/server_guide_4026.html)支持双面贴装及插件加工，流程含锡膏检查；[SMT 钢网说明](https://www.jlc.com/portal/q7i49013.html)说明会随匹配封装优化开孔。单独订购[激光钢网的 Paste 规则](https://www.jlc.com/portal/server_guide_438.html)不能证明标准型 SMT 会原样保留自定义图形。U3 六窗、MIC1 四扇区及五个缩膏窗需逐项确认。TI 的 0.125 为示例厚度。未核实时可贴库存，未取得批次或密封证明。

## 复核与边界

仓库根运行 python -B 05_PCB/Review/g2_jlc.py，见[计算记录](G2-JLC-check.txt)。脚本按 R1.1 UUID 从 R1 七页提取 PAD 与第 12 层圆形，计算槽孔、矩形间距与多边形边缘。未模拟成品、工艺补偿或实际生产层。本轮未生成 Gerber，当前只问能力与工艺条件，最终生产稿、首板实测另核。

G1 维持方案 M 静态通过。G2 未通过，RV18-01 待复查，其他事项沿用[第九轮响应](Response-09-G2-R1.md)。G3、G4、G5 本轮不适用，未进入 Layout。
