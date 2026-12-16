# V1.4 原理图电气检查设置

在 Windows 嘉立创 EDA 专业版 4.1.128 的本机无界面会话中打开 Numpad-V1.eprj3。逐页调用 dmt_EditorControl.openDocument、sch_Document.waitForAllDocsConsistent、sch_Document.save 和 checkComponentOverlaps。五页返回值见 Save.json。以整个当前原理图为范围，未改变用户全局规则，未过滤警告，未豁免位号。

| 调用或配置 | 设置与证据 |
|---|---|
| eda.sch_Drc.check(true,false,false) | strict=true，包括警告；userInterface=false；布尔结果 false |
| eda.sch_Drc.check(true,false,true) | 同上，includeVerboseError=true；ERC.json 为详细返回对象，原始代码、图元 ID、sheet UUID 均保留 |
| 实际命中 | ATTRMATCHCODE 为 warn，97 个图元（API 分四组返回 30、30、30、7，补充选型属性后比 V1.3 多 68 个，保留全部警告）；CHECKFLOATPIN 为 warn，18 个引脚。无 error 或 fatalError。按 ERC-disposition.csv 的编号逐项响应 |
| 历史初查 | 初查 MISSFOOTPRINT 133、NETOBJECTONGRID 54、SHOWDANDLING 1、CHECKFLOATPIN 1 组。补库封装、坐标吸附、引出 TP7 后前三项不再报告。TP7 只是引出 ADC，不代表已有分压 |
| 工程规则来源 | 工程快照 Numpad-V1/sch/Schematic1/Schematic1.ecfg 与 Numpad-V1.eprj3 内 config.settings。netLabelCrossPageConnection 与 netFlagCrossLayerConnection 均为 true |
| 限制 | ecfg 只含工程元数据。客户端 SCH_Drc 接口只提供 check，未取得设置界面的完整逐条严重性矩阵。不得据未命中推断所有规则均启用。enet.designRule 不是 ERC 配置。自建符号多为通用 INOUT，Protel2 显示 Passive，不能依赖其自动发现错接电源和驱动冲突 |

复核时保留当前警告，不要禁用规则换取通过。规则矩阵截图待补。

五页 format validate 结果见各页 -validate.json，原始绝对路径前缀以 <repo> 代替。文件格式和电气规则分开核算。
