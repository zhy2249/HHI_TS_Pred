from port10 import *
s=new(src("style9.py")).replace('from nine import r9','from ten import r10')
put(lab10/'style10.py',s)
lines=src("book9.py").splitlines()
s=names(new('\n'.join(lines[:44]+lines[52:56]+lines[58:]))).replace("style9","style10").replace("Edge4","Flow4")
pages=""" page('配置差异','相同 Class C 与内容范围的差异','后三项为两种短窗结果的算术差，只用于衡量差距。共同片名的起点和帧数不同。','方案 LB七片 LB四片C LB三片E RA四片C 同名片差 范围差 总差距','label %lb %c %e %ra %common %mix %gap',take('split'))
 page('拟合对照','BVI 开发集的整数行名义费用比较','均直接相对 Flow8，正数是节省的百分点。固定收缩、同步收缩和从零拟合见报告。','实验 版本 配置 点数 片数 增量 结构 系数 旁路 对Flow4 获益点 最低片 最高片 获益片','experiment model cfg #n #clips %bits %control %coeff %ep %tiny #wins %min_clip %max_clip #positive',take('development'))
 page('拟合逐点','每个候选的开发集记录','不含历史复核六源和 CTC。三部分按费用发生位置分解。','实验 版本 配置 片名 QP 增量 结构 系数 旁路 对Flow4','experiment model cfg seq #qp %bits %control %coeff %ep %tiny',take('development_points'))
 page('四位量化','不同取整规则下的误差','weighted 是在训练轨迹上对抽样二次损失之和的放大近似，单位比特，不能当作节码。','编号 加权损失 输入项 读出项 欧氏平方误差 最大坐标误差 模型指纹','label ~weighted ~input ~read ~squared ~worst sha',take('metric_loss'))
 page('语法条件','预测模式与当前概率的联合条件','单项二阶预测，score 对应整条流，gain 扣除仅任务分组的结果。每个配置四个开发片源。','基础模型 字段 配置 流数 片数 估计值 扣除任务 最低片 最高片 正向片','model feature cfg #n #clips %score %gain %low %high #positive',take('screen'))
 page('校准','按任务逐步选择投影条件','独立片源标定方向，开发样本使用实际名义对数费用。步号从零起。','模型 步号 配置 流数 片数 节省 最低片 正向片','m #step cfg #n #clips %gain %low #positive',take('seek'))
 page('时间关系','同流历史的条件对照','含未来或使用同帧真值的行不可部署。数据来自四个开发源的二阶费用诊断。','条件 特征 方向 配置 点数 片数 斜率 节省 未标定','history feature #axis cfg #n #clips ~alpha %gain %direct',take('transfer_summary'))
 page('梯度','分段函数的方向导数验证','同一分段内使用中心差分，触及边界则减半扰动。','变体 方向数 最大误差 最大导数 减半次数','rule #directions ~worst ~peak #halved',take('gradients'))
 page('整数界限','模型取值的保守界限','峰值从对应模型参数推导。与实际样本最大值区分。','候选 参数字节 节点 输入 读出 点积 更新前限幅 极差','model #bytes #node #input #direction #dot #maxupdate #delta',take('bounds'))
"""
s=s.replace(" cc.save()",pages+" cc.save()")
put(lab10/'book10.py',s)

