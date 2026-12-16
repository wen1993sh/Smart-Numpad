# V1.3 原理图交审 · 2026-12-16

源提交 f47c9ff。使用嘉立创专业版 4.1.128 同次保存、导出。父目录为 V1.2 历史包，本目录独立交审。[设计输入](../../../../Design-V1.md) · [上一版逐模块自查及电源结论](../README.md)

## 变更与证据

- 用户明确接受 ICS-43434（C5656610）停产余料。国内截图显示 5616 颗、标准型 SMT 专用。未购买、未锁料。原指定 INMP441 取消，旧台架记录不变。见 [TDK 规格书](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ds-000069-ics-43434-v1.2.pdf) 第 10 页和图 13。
- [图纸第 2 页](Numpad-V1.pdf#page=2) 的 MIC1 依次为 WS、LR、GND、SCK、VDD、SD。GPIO5/4/6 分配不变，左声道，100 nF 去耦，100 kΩ 下拉。删除旧器件多出的三脚连接，414 → 411 个端点，仍为 93 网。16/48 kHz 待首板实测。
- [Save.json](Save.json) 五页保存成功，无重叠。第 2 页保存后 format validate 为 0 错误、0 警告、1 条 REF_UNVERIFIABLE 信息。源工程和导出物同版，PNG 为原 ZIP 解包。BOM-client-UTF16.tsv 是客户端原始文件，BOM-native.tsv 仅转码 UTF-8，BOM.csv 逐位号加注。
- [verify.py](verify.py) 在仓库中运行，读取父目录旧 enet 做差分。[结果](verify.txt) 确认其余 140 个元件引脚网络未变，30 路 GPIO、20 组开关二极管、19 灯及逐灯电容、USB、屏幕、调试与电源网络检查通过。沿用 V1.2 去耦计数口径待审。

## 协议门槛

| 阶段 | 结论 | 证据及未决项 |
|---|---|---|
| G1 原理图 | 未通过 | [ERC](ERC.json) 0 错误，29 项 ATTRMATCHCODE、18 项 CHECKFLOATPIN，严格返回 false。[逐项解释](ERC-disposition.csv) 第 6 项为新增 MIC1 自建符号属性匹配。[设置](ERC-settings.md) 未包含完整 UI 规则矩阵。BAT_SENSE 分压隔离、USB 限流及深亏电启动与挂起待确认，沿用上版电源复核 |
| G2 封装与 BOM | 未通过 | [BOM](BOM.csv) 全部 141 位号绑定。C5656610 库封装 50b2e2d0d071403ab05b3135decebb1d 派生 NP_D060。保留焊盘，3 号地四段。第 12 层圆形开口半径由 7.874 调至 11.811 mil，直径约 0.60 mm。需复核非金属化声孔加工、钢网、方向、库存批次及其他接口实物匹配 |
| G3 布局布线 | 不适用 | 未进入，沿用空板 |
| G4 机械 | 不适用 | 全打印外壳待测，壳孔坐标未定 |
| G5 生产 | 不适用 | 未投产 |

等待独立审查。贴片前不得用商城原封装自动覆盖本项目声孔修改。
