# V1.8 G2-R4 · ENC1 固定孔工程变更送审

对照 [Review-11](../../../Review-11-V1.8-G2-R2.md) 和 [R3](../G2-R3/README.md)。2026-12-19 用户明确授权 4.10 mm 方案。请求独审核定 RV19-01 的名义孔形及 RV19-02 的 Q9。RV13-07 仍开放。禁止投单或进入布局。

## RV19-01 · 按原厂推荐矩形建立通孔包络

- [Alps 型号页](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) 的 [3D CAD ZIP](https://tech.alpsalpine.com/cms.media/product_3dcad_ec11e15244g1_en_9e13dba9a5.zip) 内 EC11E-05SW.STEP。运行 python encoder.py 原厂ZIP路径，校验 SHA256 后读取四条外折边圆弧，见 [输出](encoder.txt)。STEP 为名义示意，不能代替带公差的零件图。按两脚对称中心，外折两端纵向 ±1.25，外弧圆心横距 5.95、半径 0.60，自由外跨 13.10 mm。与[实测](../ENC1-measurement/README.md)外跨 13.0 接近，模型宽 2.50 与样件报告 2.30 有差异。按较宽模型核几何。
- [Alps 目录 D-8 图 2](https://tech.alpsalpine.com/assets/catalog/product-catalog-ec-all.en.pdf#page=8) 建议矩形 1.50 × 2.60，外跨 12.50。[嘉立创工艺](https://www.jlc.com/portal/server_guide_4110.html) 不保证绝对直角有铜槽。保留原厂矩形的全部名义开口，在两端各加半径 0.75 的半圆，故槽总长 2.60 + 1.50 = 4.10。直边长度由 1.50 增至 2.60。仅为派生几何，非原厂指定槽长。
- [焊盘表](Pads.csv) 6/7 中心 X=±5.50，Y≈0.25，孔宽 1.50、外跨 12.50 不变。折边端部对应 R3 外壁横距 6.059，R4 为 6.250。居中无偏斜模型每侧需弹性内收由 0.491 降至 0.300，与原厂矩形名义值一致。并未证明无干涉自由插入。相同中心和宽度下，R4 增加端部开口，须核抗转动和保持力。
- 铜从 2.30 × 4.00 调为 2.30 × 5.10，名义侧环 0.40、端环 0.50。同步退让四段丝印，五个信号孔、器件型号和网络不变。若总长与宽均缩 0.08，直边仍为 2.60，单侧需求变 0.34。实际须核成品槽宽、外跨、孔偏及板厚。槽外跨公差不能由名义值推出。不得依商城自动替回旧库封装。装配前核同料能平贴、无永久变形、五脚正常入孔，焊后核按压与扭转。未经审查方认可不关闭。

## R4 证据及门槛

1. [工程](Numpad-V1/)由专业版 4.1.128 在独立副本[保存](Save.json)，仅 02_USB_IO.esch2 发生变化。[PDF](Numpad-V1.pdf) · [PNG](PNG/) · [enet](Numpad-V1.enet) · [Protel](Protel.net) · [原始 BOM](BOM-client-UTF16.tsv) · [BOM](BOM.csv) · [装配](Assembly.csv) · [采购组](Groups.csv) 均基于同次保存。原始导出与按位号整理表分列。
2. G1 静态沿用通过，增量待审。[格式检查](Validate.json) 七页零错误零警告，各 1 项跨文档提示。无重叠。[ERC](ERC.json) 与 R3 对象及内容一致，返回 false。Ground-IN 35 个错误对象、135 个警告对象见[逐项说明](ERC-disposition.csv)。沿用 [ERC 设置](../G2-R2/ERC-settings.md)与[规则](../../2026-12-18/V1.8/Rules.json)，调用 eda.sch_Drc.check(true,false,false) 与 check(true,false,true)，未独立导出界面开关。[画图规范](SCH-check.txt) 14 错 543 警告，输出与 R3 相同，无新增。
3. G2 未通过。Q9 继承 [R3 低压复核](../G2-R3/README.md)，ENC1 变更待审，电池包及线束待选。G3–G5 不适用，未布局、未跑 PCB DRC、未作生产放行。
4. 在完整仓库本目录执行 python -B verify.py 核 189 位号、510 端点、107 网、30 GPIO、20 键路及 ERC，[结果](verify.txt)。python -B groups.py 重建采购组及焊盘。python build.py 新目录 从 R3 构造副本。[校验清单](SHA256.txt)。
