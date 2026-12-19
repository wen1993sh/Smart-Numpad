# V1.8 G2-R3 · Review-11 增量响应

**状态：Q9 已整改，建议独审 RV19-02。ENC1 与电池仍阻塞 G2，禁止投单。** 对照 [Review-11](../../../Review-11-V1.8-G2-R2.md) 及 [R2](../G2-R2/README.md)。本包取代 R3 初次保存的通用 SOT-23 版本，以最终文件和 SHA256 为准。

## RV19-02 · Q9 已整改，待审

- [AOS AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf) 对应 [C20917](https://jlcpcb.com/partdetail/Alpha_OmegaSemicon-AO3400A/C20917)。独立器件与封装绑定，沿用三端 NMOS 图形。仅第七页改动，Q1/Q3/Q4/Q7/Q8 仍是 C727149。按 [AOS PO-00001 N](https://www.aosmd.com/sites/default/files/res/package/SOT23.pdf) 旋转对照，1G、2S、3D 分别接 USB_ALIVE、GND、BQ_EN。原 1.00×0.65 焊盘和 2.00 排距改为 0.80 方焊盘、2.40 排距，双脚间距 1.90 mm。见 [Pads.csv](Pads.csv) 的 C20917 三行。保留本地封装，贴装端不得自动覆盖。
- [电气表](Corners.csv) 复用 [R2 边界](../G2-R2/Electric.md) 并加入三项 Q9 计算。U7 静态低角 3.1245 V，较 2.5 V 档高 0.6245 V。按 25°C 48 mΩ 上限估算，310.89 µA 约降 14.93 µV，远低于 0.4 V。按零栅压、30 V 漏源、55°C 的 5 µA 关断上限筛查，1.4 V 高态余量约 155.64 µA。这些值仅对应所列条件。原 Q9 规格不足的问题已针对性处理。
- 典型 Ciss 630 pF 与 R69 在输出高阻时约 63 µs，不能代替实际关断时间。首板核 U7 驱动、BQ_EN 高低、掉电尾部、非零栅偏置及热漏电。保留 [原实测计划](../../../Measurements-06.csv)，不改变方案 M 或 USB 电流限制。

## RV19-01、RV13-07 · 保留阻塞

[选型记录](Selection.md) 分列 ENC1、BAT1、BATW。装配件按 [Assembly.csv](Assembly.csv) 跟踪，不把线束散件加入 SMT 用量。承接 R2 已关闭的 BOM 版本、J2 名义孔、ESD2–4 焊盘及 RV18-01，不重开。J1/J2 加工、ENC1 信号孔精度、MIC1/U3 阻焊钢网等执行 [Review-11 第 5 节](../../../Review-11-V1.8-G2-R2.md)。

## 工程证据与门槛

1. [源工程](Numpad-V1/) · [保存与重叠](Save.json) · [格式检查](Validate.json) · [PDF](Numpad-V1.pdf) · [PNG](PNG/)。专业版 4.1.128 在隔离副本完成同轮保存及导出。七页保存成功、无重叠，格式检查每页有一个 REF_UNVERIFIABLE 提示。[绘图规范检查](SCH-check.txt) 与 R2 同脚本输出逐字节相同，仍有模板图框、分区等 14 错、543 警告，不在本次换料中重排。
2. [原生网表](Numpad-V1.enet) · [Protel](Protel.net) · [原始 BOM](BOM-client-UTF16.tsv) · [逐位号 BOM](BOM.csv) · [44 组采购件](Groups.csv)。189 位号含 22 TP，167 个采购位号，仅 Q9 变化。九个本地封装位号待装配核对。
3. **G1 沿用静态通过，增量待审**。双网表 510 端点、107 网，GPIO 和矩阵一致。[ERC 原文](ERC.json) 返回 false，[逐条说明](ERC-disposition.csv) 含 Ground-IN 同一组 35 个错误对象、118 个 ATTRMATCHCODE 和 17 个 CHECKFLOATPIN 警告对象。仅新增 Q9 属性匹配，已核原厂脚序和推荐铜。使用 eda.sch_Drc.check(true,false,false) 及 check(true,false,true)，沿用 [基准规则](../../2026-12-18/V1.8/Rules.json) 与 [设置说明](../G2-R2/ERC-settings.md)，未另行导出界面开关。网表规则与 R2 一致。
4. **G2 未通过**。两项阻塞见选型记录。**G3、G4、G5 各不适用**，未进入 Layout、PCB DRC、机械签核和投产。
5. 在完整仓库本目录用 Python 3.10+ 运行 python -B verify.py、python -B electric.py、python -B groups.py。后两项重建 CSV。另可用 python -B build.py 加不存在的目录路径从 R2 重建工程。[验证输出](verify.txt) · [文件校验](SHA256.txt)。
