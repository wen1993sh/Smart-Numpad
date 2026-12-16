# Smart Numpad V1.2 原理图交审 · 2026-12-16

对应源提交 98a1eb4。原目录和本包 Numpad-V1 为同一次五页保存；请只编辑仓库 05_PCB/Numpad-V1。嘉立创专业版 4.1.128。没有进行布局，空板文件来自检查点。

## 证据

- Save.json 为保存和重叠检查。Numpad-V1.pdf、PNG/ 和 Numpad-V1.zip（客户端原始 PNG 压缩包）为同一会话导出。五页按主控、USB 与外设、矩阵、灯链、电源排序。图上的 12 月 15 日为底稿日期，本次交审核对按目录和源提交。图纸仍标 DRAFT，不能投产。
- Numpad-V1.enet 和 Protel.net 是两种原生网表。BOM-native.tsv 是客户端 CSV 选项实际返回的制表符文本。BOM.csv 按每个位号展开，增加封装库编号、引脚及状态。推荐料号供评审，未实测、未下单。
- ERC.json、ERC-settings.md、ERC-disposition.csv 保留严格结果、设置范围和逐项响应。verify.py 在仓库内执行，结果见 verify.txt、GPIO-check.csv 和 Matrix-check.csv。SHA256.txt 用于同版核对。

## G1 自检 · 未通过

| 子项 | 状态 | 证据与结论 |
|---|---|---|
| 工程、网表 | 通过 | 141 个元件，93 个网络，414 个已连接端点逐个一致。五页保存成功，无元件框重叠 |
| 主控 | 通过 | GPIO-check.csv 对照 U1 独立焊盘序列及 30 路冻结表。GPIO0/EN、UART、GPIO3/41 下拉均核。BAT_SENSE 仅到 TP7，见未决项 |
| 键阵 | 通过 | Matrix-check.csv。19 轴加 ENC1，20 颗 1N4148W，COL 经开关至 2/A，1/K 至 ROW。ENC1 D/E 代原临时脚名 S1/S2，经 D20 到 ROW4，D 接 COL3 |
| RGB | 通过 | GPIO42 → U5.2，U5.4 经 R6 至 PIX01，19 颗 DIN2 → DOUT4，末灯空。CLED01–19 各 100 nF，C5 仅供 U5。R9 直接下拉 RGB_EN，R8 下拉 EN_LED。物理距离留到后续 |
| MIC、屏幕 | 通过 | MIC1 九脚与 RMIC1、CMIC1 通过脚号核验。J3 顺序 GND、3V3、12、11、15、16、10、48。BLK 由 GPIO48 固件开漏拉低，释放为高阻。固件行为未在本轮验证 |
| USB、调试 | 通过 | J1 4 个屏蔽脚接地，CC1/2 独立 5.1k，D± 串 22Ω，ESD1 按 TI 改为 DP1/DM2/GND3。Q1 栅极检测 VBUS，漏极 3V3 上拉，低有效，非电气隔离。S1、S2、J4、TP1–6 均已核 |
| 电源网络 | 通过 | verify.py 核对 U2–U4、RSET、RILIM、L1/L2、反馈及使能。反馈为 470k/150k 和 732k/100k，VAUX 100nF |
| ERC 原文及解释 | 通过 | 0 错误，2 组警告的 46 个对象均有说明；严格布尔门禁仍为 false，完整 UI 严重性设置未导出 |
| 功能齐套 | 未通过 | ADC 前端、深亏电启动与关机 USB 挂起控制未闭合。今天未擅改电源拓扑 |

## 电源复核与待确认变更

1. [TPS61023 手册 §6.3、§8.2](https://www.ti.com/lit/ds/symlink/tps61023.pdf) 的 VIN 范围 0.5–5.5 V。4.35 V 是参考设计的输入上界。SYS 最高 4.5 V 在器件范围内，距 5 V 仅 0.5 V。保留方案，须在首板验证 4.5 V、轻载及灯链突变时的调节、启动和纹波。
2. USB500 按最低限流 450 mA，预留 20 mA。关灯高负载需要 3.3×650/(0.85×4.3) ≈ 587 mA，缺约 157 mA，且尚未分给充电。只靠该 USB 预算，3V3 可用约 476 mA。亮灯将进一步扩大缺口，不能承诺始终净充电。只有电池可补电时才开放高负载。
3. [BQ2407x 表 7-2](https://www.ti.com/lit/ds/symlink/bq24075.pdf) 采用 EN2/EN1 顺序，即 U2.5/6 对 GPIO3/41。REN2、REN1 各 10k 下拉。00 USB100，01 USB500，10 外部 ILIM，11 输入待机。当前样机描述符 100 mA，不能直接启用 01。00→11 如先升 EN1 会经过 01，未获准时不得把此顺序视为合规；须复核同步更新和断电默认状态。
4. 00 最低 90 mA，按同样余量最多约 78 mA 可供 3V3。无电池或深亏电时，即便关 RGB、背光，启动峰值仍未证明满足预算。候选策略为电芯恢复前限制启动、挂起时硬件关断输入。需决定是否要求无电池启动、OFF 接电脑仍充电。没有自行添加旁路或改充电芯片。
5. BAT_SENSE 当前没有采样前端。建议另审可断开的分压及掉电隔离，禁将 BAT 直接接 TP7。协议写 20 颗灯珠电容，冻结表只有 19 颗，申请按 19 颗灯去耦另计 U5 去耦解释。R9、TP1–7、Q1 和辅助器件列在本次 BOM，冻结表未改。

## G2 自检 · 未通过

- 通过：每个位号均有库封装、每个符号脚均有同号焊盘。ENC1 另有 6/7 两个固定脚。BOM.csv 逐项列明来源、规格、连接和候选状态。开关 K01–19 代表电气触点，装 [凯华 CPG151101S11](https://datasheet.lcsc.com/datasheet/pdf/c24d7c63f0ac4778e002f8a2a7511a4a.pdf?productCode=C2803348) 19 只，另购机械轴 19 只，不叠加第二套电气开关。LCD1、BAT1、STAB1–3 为后装件，不计入贴片位号。
- 未通过：库元件匹配仍有 28 条对象待查。CPG151101S11 单独轴座库不能代替完整 MX 轴心及定位孔核验。核对 [GCT USB4105](https://prod-parts-data.s3.amazonaws.com/USB4105-GF-A/datasheet/1_USB4105-GF-A-GCT-datasheet-166929323.pdf) 与复用库焊盘、[JST XH](https://order.jst-mfg.com/InternetShop/app/pdf_show.php?kbn=1&key=eXH.pdf) 插头线序及放电电流、[SS-22D07](https://jlcpcb.com/partdetail/Made_inChina-SS22D07/C34982) 双刀双掷作双路通断的实物方向。后者是待确认选型。未核实料不允许替代。屏幕座和 UART 座按直插候选，3D 高度待量。
- 未通过：指定 INMP441ACEZ-R7 [已停产](https://www.ic-components.nl/files/44/INMP441ACEZ-R7.pdf)，仅找到库记录，待核可追溯库存与贴装。声孔、LED 反贴开窗和接口尚无实物对位结论。G3–G5 不适用，本轮停止在交审。
