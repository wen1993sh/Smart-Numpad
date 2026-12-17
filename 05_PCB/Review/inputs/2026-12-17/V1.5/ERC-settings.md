# ERC 设置与限制

嘉立创专业版 4.1.128 本地无界面会话。依次打开六页，等待文档同步后保存并检查重叠。对整个原理图调用 eda.sch_Drc.check(true,false,false) 返回 false，再调用 eda.sch_Drc.check(true,false,true) 获取明细。严格模式包含警告，未更改全局规则或豁免。0 错误，110 个 ATTRMATCHCODE 对象与 17 个 CHECKFLOATPIN 对象。逐项见 ERC-disposition.csv。工程设置在源工程 .eprj3 和 .ecfg，未导出 GUI 完整规则矩阵。自建 INOUT 引脚需人工复核。六份 format validate 结果替换了本机路径前缀，检查文件格式，不作为 ERC 替代。
