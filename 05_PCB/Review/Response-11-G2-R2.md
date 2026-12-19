# Review-11 设计响应 · V1.8 G2-R2

对照 [独立复审](Review-11-V1.8-G2-R2.md) 和 [a9aebff 工程](inputs/2026-12-19/G2-R2/README.md)。复核 R2 清单 37 项散列。G1 维持方案 M 静态通过，G2 未通过，G3、G4、G5 不适用。本次仅登记审查结论及筛选候选，未修改原理图或 BOM。

## 已关闭及转交后续

接受 BOM 版本一致性、J2 名义孔、ESD2–4 焊盘的关闭结论，RV18-01 保持关闭。J1/J2 加工尺寸、ENC1 五信号孔、U3/MIC1 阻焊和钢网转生产稿与首片核对。MIC1 保留停产余料条件。其余 MOS、U7、BAT_OK、整口电流、回灌和热声学沿用[首板计划](inputs/2026-12-18/V1.8/First-board.csv)及[测量表](Measurements-06.csv)。43 组采购件按风险补证，尤其模组、轴座、灯及连接器，不能统一改为通过。

## 三项阻塞

1. **RV19-01 认可，待固定脚包络。** [EC11E15244G1](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) 的[图 2](https://tech.alpsalpine.com/assets/catalog/product-catalog-ec-all.en.pdf#page=8)标注推荐矩形孔。现有 1.50×3.00 圆端槽容不下完整 1.50×2.60 矩形。按[几何复算](Response-10-G2-JLC.md)，脚长 2.60、槽缩到 1.42×2.92 时居中允许宽仅 0.898 mm。取指定型号两固定脚穿板段最大长宽、折弯突起、相对轴心位置和偏斜，按孔位偏差重核最小间隙和焊环。不同型号实验旋钮不代签。缺包络时优先核原厂孔形的加工可行性，保留当前源图。
2. **RV19-02 认可，建议只换 Q9，待授权。** [AOS AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf) 对应 [C20917](https://jlcpcb.com/partdetail/Alpha_OmegaSemicon-AO3400A/C20917)。SOT-23，按 G/S/D 对照原 1/2/3。按 [R2 边界](inputs/2026-12-19/G2-R2/Corners.csv)，最低静态栅压 3.1245 V 高于 2.5 V 档。25°C 该档最大导通电阻 48 mΩ，按 310.89 µA 估算约 15 µV，要求等效电阻不超过 1.287 kΩ。关断在 VGS=0、VDS=30 V 时 IDSS 上限 25°C 为 1 µA、55°C 为 5 µA，按后者筛查剩余约 155.64 µA。该估算不保证非零关断栅压与全温表现。换料前复核焊盘、U7 驱动和关断时序，尤其典型 Ciss 630 pF 与 R69 100 kΩ 对应约 63 µs 的高阻放电时间常数。换后核原生 BOM、双网表及 ERC，实测 BQ_EN 低高门限和掉电恢复。其他五管不联动替换。
3. **RV13-07 认可，未冻结电池。** [LP505563 2000 mAh](https://www.lipolbattery.com/LiPo-Battery-Datahseet/LiPo_Battery_LP505563_3.7V_2000mah.pdf) 标准版有保护板、无 NTC，排除原样直装。继续按[电池准入条件](inputs/2026-12-19/G2-R2/Electric.md)筛选有明确电芯和保护板型号、持续及峰值放电、低压恢复、温度曲线与热耦合资料的单节包。线束须核 J2 的 BAT、TS、GND、PACK_ID 顺序，包端 4 接 3，另核压接、压降、极性及尺寸。未确定容量或下单。

下一轮仅在取得新增证据后提交增量。无需再为已关闭的几何项重复询价。
