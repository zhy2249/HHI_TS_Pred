from twentysix import *
def run():
 x=(lab25/'book25.py').read_text()
 x=x.replace('twentyfive','twentysix').replace('style25','style26').replace('tab25','tab26').replace("names=['Path25'","names=['Wide26','Mid26','Slim26','Byte26','Path25'")
 x=x[:x.index(" page('资源对照'")]+""" page('资源对照','模型与索引窗口','单位 B。两窗口在字典中间重叠，共用行的存储只计一次。','版本 信令 向量数 左窗 右窗 重合 最小和 最大和 输入字节 主包字节 总固定字节 摘要','name code #rows #left #right #common #minimum #maximum #input #bank #fixed digest',tab26('cards'))
"""+x[x.index(" page('软件布局'"):]
 x=x[:x.index(" page('路径复用'")]+""" page('维度压缩','局部曲率代价','数值为预测器近似损失百分点。全局投影与语法类别投影分开。','层 宽度 方式 全局LB 全局RA 分组LB 分组RA 衰减不封闭度','layer #n kind ~globalL ~globalR ~conditionalL ~conditionalR ~leak',tab26('merges'))
 page('历史与读出','完整开发流的低秩对照','正值为损失百分点。style 0 保留历史，1 协同投影历史，2 以输入为中心，4 和 5 同时改末级读入。','编号 通道数 方法 分组 style 配置 载荷损失 名义代价 首帧 其余','model #width kind groups style cfg ~payload ~cost ~first ~rest',tab26('sweep_summary'))
 page('精度','不同位数的完整重放','掩码 1 为历史，2 为输入与历史之和，4 为主方向。正值为损失百分点。','位数 掩码 配置 流数 片源 载荷损失 名义代价 首帧 其余','bits mode cfg #n #clips ~payload ~cost ~first ~rest',tab26('fixed_summary'))
 page('字典拟合','四位码的共享整数值','这里先按普通 8 位或 9 位索引计，最终窗口结构见资源对照。','编号 向量数 初始表 带偏移 原布局B 改动次数 唯一行 训练代理 整数值','id #rows init offset #bytes #edits #unique ~loss alphabet',tab26('palette'))
 page('字典开发','四位查表的实际重放','相对 Joint24 的整数净荷损失百分点，正值更差。素数编号无特殊含义。','编号 配置 流数 片源 载荷损失 名义代价 首帧 其余','model cfg #n #clips ~payload ~cost ~first ~rest',tab26('pal_roll'))
 page('范围检查','字节累加的有符号恢复','允许范围为 −128 到 127。可达数按每个字段独立任选地址计算。','版本 语法类 通道 最小和 最大和 跨度 可达数','label kind #channel #low #high #span #actual',tab26('ranges'))
"""+x[x.index(" page('历史复核'"):]
 x=x.replace('素数编号无特殊含义。','')
 x=x[:x.index(" page('整数实例'")]+""" page('整数实例','BVI 开发流 030 的第 23 号事件','Wide26 逐字段复算。前六项基址为 0，后六项为 128。','事件 字段 地址 键 低字节 实际行 通道 值 累加','event #field #address #key #byte #row #channel #value #total',tab26('example'))
"""+x[x.index(" page('完整性'"):]
 put(lab26/'book26.py',x)
 put(lab26/'style26.py',(lab25/'style25.py').read_text().replace('twentyfive import r25','twentysix import r26').replace('SIR-D6-25','SIR-D6-26'))
if __name__=='__main__':run()
