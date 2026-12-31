from twentyseven import *
def gen():
 s=(lab26/'book26.py').read_text().replace('twentysix','twentyseven').replace('style26','style27').replace('tab26','tab27')
 old=s.index(" names=['Wide26'")
 s=s[:old]+s[old:].replace(" names=['Wide26'"," names=['Joint27','Pair27','Twin27','Cell27','Wide26'")
 a=s.index(" page('耗时'");j=s.index(" page('资源对照'")
 s=s[:a]+s[a:j].replace('Joint24 使用 R2。','').replace('Joint24','Wide26').replace('%vs24','%vs26')+s[j:]
 a=s.index(" page('资源对照'");j=s.index(" page('存储明细'")
 s=s[:a]+""" page('资源对照','模型与读写区域','单位 B。cells 包括地址、记录、分支控制和读出表。','版本 信令 码本数 读出位数 读写区域B 主包B 有效总B 摘要','name code #K #bits #cells #bank #fixed digest',tab27('cards'))
 page('软件布局','原生解码器程序段','单位 B。当前统计的 196 B 赔率表只出现一次。','版本 整个文件 指令段 只读段 BSS 程序指纹','label #size #code #rodata #bss program',tab27('sections'))
 page('可恢复性','逐地址还原检查','所有 1,424 个地址、16 个通道、两个写回分支都要与训练结果一致。','版本 地址数 行数 左窗 右窗 读出数 写回对数 一致 指纹','label #contexts #rows #left #right #read #writes equal hash',tab27('agreement'))
"""+s[j:]
 a=s.index(" page('维度压缩'");j=s.index(" page('历史复核'")
 s=s[:a]+""" page('分支覆盖','按编码事件计数','仅零结束是指真值为一时还有后续幅值判断的事件。','分区 配置 流数 全部事件 活动事件 实际写回 单分支写回 占写回比例','part cfg #count #n #active #writes #single %portion',tab27('coverage'))
 page('传播距离','截断在之前的24次主写回','每一列为导数平方加权的敏感度份额。相同编号与相同任务有重叠。','分区 配置 样本数 最近1次 2至3 4至7 8至15 16至24 同一参数 同一任务 同一上下文','part cfg #samples %p0 %p1 %p2 %p3 %p4 %slot %task %context',tab27('lag'))
 page('状态干预','按语法终点拆分写回','相对 Joint24 的整数载荷与名义代价损失，百分点。','方式 配置 流数 片源 载荷 名义 首帧 其它 裁剪频率','mode cfg #n #clips ~payload ~nominal ~first ~later ~clipped',tab27('factor_summary'))
 page('误差交叉','不同编号的干扰','两列二次代价使用相同目标抽样。比值超过1表示同向累积占优。','分区 实验 独立代价 联合代价 比值 线性项','part variant ~separate ~whole ~ratio ~linear',tab27('coherence'))
 for key,label in [('trial','共享方式'),('refine','读出位数'),('correct','自由参数'),('tune','强校正'),('trust','受限改动'),('reduced','联合方程')]:
  page(label,'BVI-DVC 开发集整数重放','单位为原文件百分点。正数为损失。bytes 为诊断口径局部参数量，0 表示未约束。','编号 方式 码本数 局部B 变体 配置 流数 片源 载荷 名义 首帧 其后','model method #K #bytes desc cfg #n #clips ~payload ~nominal ~first ~later',tab27(key+'_summary'))
 page('输入和写回','相同开发流独立与联合比较','均为相对 Joint24 的载荷差。交叉等于联合损失减两项独立损失。','输入 写回 配置 码本数 输入损失 写回损失 联合损失 交叉','method desc cfg #K ~left ~right ~payload ~cross',tab27('compose'))
"""+s[j:]
 a=s.index(" page('历史复核'");j=s.index(" page('完整性'")
 s=s[:a]+""" page('历史复核','留出片源复核','正数为相对各参考的同条件节省，以 Current 文件比特为分母，片源等权。','方案 配置 流数 片源 总节省 相对567 相对Joint24 相对Wide26','label cfg #n #clips ~total ~vs567 ~vs24 ~vs26',tab27('bvi_summary'))
 page('整数实例','Cell27 · 开发流030','第474321个事件，从零起算，当前真值为1。','通道 读出选择 方向 移位 码号 零偏置 零门 一偏置 一门 旧值 更新目标 新值','lane #selector #read #shift #symbol #b0 #a0 #b1 #a1 #start #target #finish',tab27('example'))
"""+s[j:]
 s=s.replace('相对 Joint24 新增同 QP','相对 Wide26 新增同 QP')
 put(lab27/'book27.py',s)
 put(lab27/'style27.py',(lab26/'style26.py').read_text().replace('twentysix import r26','twentyseven import r27').replace("SIR-D6-26","SIR-D6-27"))
if __name__=='__main__':gen()
