# G2-R2 检查条件

4.1.128 在保存后执行 eda.sch_Drc.check(true,false,false) 返回 false，check(true,false,true) 的明细见 [ERC.json](ERC.json)。按 rule、type、primitiveId、name 对照 R1，166 个原对象全部保留，新增 ESD2–4 三条 ATTRMATCHCODE。现有 117 个 ATTRMATCHCODE、17 个 CHECKFLOATPIN、35 个 Ground-IN 对象。31 个 Ground 与 4 个固定输入同接 GND，用途见 [V1.8 逐脚说明](../../2026-12-18/V1.8/ERC-settings.md)。

沿用客户端设置，附 [V1.8 配置基准](../../2026-12-18/V1.8/Rules.json) 和 [规则表](../../2026-12-18/V1.8/Rules.csv)。本次未重新导出界面配置。网表 designRule 与 R1 相同，仅能证明所附网表规则一致。复审请在副本载入基准，核对引脚冲突检测开启、Ground-IN 为错误，再对照逐对象清单。
