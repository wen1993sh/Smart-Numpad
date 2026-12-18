# Smart-Numpad V1.8 · 方案 M · 2026-12-18 送审

对应 [Review-07](../../../Review-07-V1.7-Evidence.md)。原图基线 5d7a0fc，补充证据 883bdd5。修改前工作工程与原包和本地备份逐文件一致。V1.8 工程提交 6417092。只更新符号电气属性及第六、七页版本信息，未改拓扑、封装、器件选型、GPIO、矩阵或固件。无布局布线与实测。

## 复验入口

- 源工程 [Numpad-V1](Numpad-V1/) 与工作工程逐文件一致。专业版 4.1.128 [保存记录](Save.json) 七页无重叠，七份 validate 各有一项跨文档提示，零格式错误与警告。原生 [PDF](Numpad-V1.pdf)、[PNG](PNG/)、Numpad-V1.zip（原生图片包）、Numpad-V1.enet、Protel.net、BOM-client-UTF16.tsv 与 ERC 来自同一保存会话。BOM-native.tsv 转码。BOM.csv、Assembly.csv 和 First-board.csv 沿用原有标注，已核对新导出物。
- 在仓库副本中运行 python -B verify.py（当前目录为本包，会重建核对表）。[验证结果](verify.txt) 包括双网表、V1.7 引脚差异、料号与封装 UUID、GPIO、矩阵、灯链、原始警告 ID。189 位，527 脚，510 个已接端点，107 网，17 未接。ENC1 的 6、7 为机械固定焊盘，实物仍待核。
- [逐脚类型](Pins.csv) 从新版 esch2 读取，按位号与脚号映射 enet。[逐网表](Nets.csv) 列出所有直接端点与主要上拉下拉，复杂分压及跨器件路径查 BOM。未发现同网多个 OUT 或 OUT 与开漏直接并联。未覆盖引脚复用瞬态或跨开关导通。建议审查方独立解析原工程，重点看四个固定低输入、U1 行列及功率端建模。

## 第七轮整改对照

|条目|处置与边界|
|---|---|
|RV13-10|维持第七轮关闭，追加新版 105 条[规则与检查依据](ERC-settings.md)。|
|RV17-03|已整改待复审。527 个 INOUT 改为 341 无源、57 输入、35 输出、36 电源、31 地、16 开漏等效、11 双向。开启冲突检测，保留一组 Ground-IN 错误并逐项解释。113 项库匹配与 17 项悬空警告按原 ID 复现。严格检查未通过。|
|RV13-03|保持 OFF 不枚举、深亏可先充，主轨有效才有超时保护。异常持续触发、固件和真实主机试验未关闭。|
|RV16-01|U7、R65、C55 保持原值。3–7 ms 脉宽、最大帧间隔 1.5 ms、总响应小于 10 ms 都是目标。K 与有效容量全温边界和 M2 波形待补。|
|RV17-01|保留 M1 主轨残压与 BQ_EN 波形，分别从活动和挂起拨 OFF，暂不加放电件。|
|RV17-02|OFF 无法保证普通端口持续充电，U2 加 R4 上界已超 100 mA。输入与电池净流分测，M3 核电池补峰，不声明 USB 合规。|
|RV13-05/07|[六项初核](../../../V1.7-evidence/README.md) 保留。U6 必须 B 版，Q9 及同料 Q1/3/4/7/8 的低栅压与全温漏电、R66 阈值、来料、封装、线束、电池保护与 NTC 未签核。|
|RV13-08/09|ESD 协调和灯链反灌仍待首板。[8 行实测表](../../../Measurements-06.csv) 均未测。其余已关项维持原范围。|

## 工具与门槛

[第一候选 easyeda-agent](https://github.com/zhoushoujianwork/easyeda-agent) c19e269 支持 V4，但缺现成 easyeda CLI，需要连接器与外部交互，故未安装或开启额外服务。采用原生 CLI 与编辑器。按 [lceda-layout-skill](https://github.com/staystrongluo-eng/lceda-layout-skill) 8ae2114 的原理图规范实际运行 skills/lceda-sch-rules/scripts/check_sch_rules.py 对副本 sch/Schematic1 检查。[原始报告](SCH-check.txt) 未通过，A4 图框及分区框各 7 错，页名 5、标题样式 47、裸网络标签 491 警告。该模板偏好不属于电气错误，本轮保留既有图面，不批量重排。

G1 未通过，待独立复审 Ground-IN、类型及未决时序。G2 未通过，167 采购位仍为 114 候选、52 待审、1 停产余料条件。G3、G4、G5 各不适用。建议先复审本包，再处理 G2，禁止据此投板。
