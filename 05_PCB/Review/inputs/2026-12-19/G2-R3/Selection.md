# ENC1 与电池装配选型

## ENC1 · 保留 Alps EC11E15244G1 / C370970

[原厂型号](https://tech.alpsalpine.com/e/products/detail/EC11E15244G1/) 的 20 mm 扁轴、30 定位、15 脉冲及按压功能符合当前选型。按压仍经 D20 走 ROW4/COL3。未拿实验旋钮替代正式料。

[目录图 2](https://tech.alpsalpine.com/assets/catalog/product-catalog-ec-all.en.pdf#page=8) 的 1.50×2.60 mm 是矩形孔，不能推定插脚截面。现有两个 1.50×3.00 圆端槽，中心 x=±5.50、y≈0.25，铜 2.30×4.00，名义侧环 0.40、端环 0.50 mm。参考 [R2 边界计算](../../../Response-10-G2-JLC.md)，最小假设槽 1.42×2.92 下，居中且长 2.60 的脚仅允许宽 0.898 mm。未找到带公差的固定脚最大截面，不凭第三方模型签核，未更改槽和网络。

取得同料时，分别量 6/7 两脚穿板段的最大长宽、折弯凸起、相对轴心位置、偏斜和外跨。以槽宽 W、总长 L 及换算到槽中心的包络角点 (x,y) 核 x²+max(0,|y|−(L−W)/2)² < (W/2)²，叠加孔位和旋转最差偏差后检查所有角点。实测样本仅代表该批。未获正间隙前 RV19-01 保持开放。

## BAT1 · 标准包暂不放行

[L 形方案](../../../../../07_Enclosure/L-Board-Layout.md) 电池占位 29×96 mm，净高未知。[功耗预算](../../../../Power-V1.csv) 在 SYS 3 V 时白光压力工况约 2.02 A，纯脉冲约 2.51 A，按 [电源基线](../../../../Power-V1.md) 维持 3 A 级初筛。没有放宽负载、温度或保护条件。

|实查型号|结果及原因|
|---|---|
|[FPBattery LP102580](https://www.fpbattery.com/wp-content/uploads/2024/04/fpbattery-102580-3.7V-2500mAh-Lithium-Polymer-Battery-Specification.pdf)|优先作空间样本。标称 82×25×10 mm，平面总余量 14×4 mm，尚未扣壁厚、线束、膨胀及公差。2500 mAh、带 PCM，连续 2.5 A，3C 限 1 ms。过流保护 3–5 A 不能当连续放电能力。初版资料仅列红黑引线，未证实带 NTC。|
|[GlobTek BL3100C1865001S1PCMH](https://www.globtek.com/pdf/manual-datasheets/BL3100C1865001S1PCMH.pdf)|带 10 kΩ NTC，3100 mAh，连续 0.5C 约 1.55 A，最大厚度 19 mm。电流不足且不宜占用 20 mm 整机高度。|
|[Liter 802060](https://liter-energy-battery.com/product/3-7v-1000mah-802060/)|有 10 kΩ 温感选项，但未建立 3 A 级放电、保护释放及温度窗口证据。|

**温度条件决定是否能用。** [BQ24074 第 29–30 页](https://www.ti.com/lit/ds/symlink/bq24074.pdf) 的 103AT-2 配置标称约 0–50°C，LP102580 允许充电 0–45°C。[Semitec 表](https://www.semitec-global.com/uploads/2022/01/P12-13-AT-Thermistor.pdf) 给出 0°C 约 27.28 kΩ、50°C 约 4.160 kΩ。两者均落入 [TS 极限窗口](Corners.csv) 内，不能保证每块板都在允许温区边界前停充。不可仅加一根温感线便投用。

优先找带独立充电温度保护、贴芯 103AT 曲线及明确充放电规格的成品单节包，或有对应资料的成套定制包。要求覆盖 4.16–4.23 V 调节范围、既有预充与终止条件，核过流延时、欠压释放、深亏恢复、实际脉冲宽度、温度保护公差及线束压降。未取得符合条件的可订货组合，BAT1 不冻结。若需修改板端 TS 网络另行确认。

## BATW · 线束候选

按 [JST XH 图册](https://www.jst.com/wp-content/uploads/2025/06/eXH.pdf) 选 XHP-4 插壳一只、SXH-001T-P0.6 端子四只，电源回路 AWG22，系列 3 A 额定按 AWG22。按 J2 脚号 1 BAT、2 TS、3 GND、4 PACK_ID，包端 4 接 3。由线束厂按配对视图和导通表验收，核绝缘外径、压接拉力、防反、线长、温升和峰值压降。未确定电池前不制作线束。
