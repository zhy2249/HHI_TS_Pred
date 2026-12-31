from port17 import *
def gen():
 s=names(shift(src('book16.py'))).replace('style16','style17')
 s=s.replace("order={'Pair17':0,'Lean17':1,'Sum384':2,'Sum512':3,'A4':4,'567':5}","order={'Pair17':0,'Lean17':1,'One17':2,'Sum384':3,'Sum512':4,'A4':5,'567':6}")
 a=s[:s.index(" page('程序布局'")]
 a=a.replace('对Sum384 对Sum512 墙钟','对Sum384 墙钟').replace('%vsSum384 %vsSum512 ~wall','%vsSum384 ~wall').replace('%vsSum384 %vsSum512 %wallpct','%vsSum384 %wallpct')
 a+="""
 page('程序布局','编译后可执行程序','各实现分别链接同一 567 研究宿主和 Sum384 基础模型。','标识 总字节 指令段 只读段 SHA256','label #bytes #text #rodata sha',take('sections'))
 page('在线状态','持久状态、临时量及模型参数','单位为字节。逻辑字段和实际运行对象的统计范围不同。','方案 时钟数 任务数 通道 参数 原参数 在线状态 原在线状态 任务校准 原任务校准 编号均值 原编号均值 状态减少 运行对象','label #clocks #rows #width #controller #prev_controller #online #prev_online #bank #prev_bank #center #prev_center #saved #object',take('states'))
 page('分层稳定性','平滑模型的局部反馈界','peak 为所有实测四事件批次中最大的充分条件判据，最坏上界按各特征可取满幅计算。边界命中仅统计状态值。','集合 方案 事件 批次 未通过界 状态一触边 状态二触边 均值 峰值 最坏上界 上界超限任务','sample label #events #batches #unproved #clip1 #clip2 ~avg ~peak ~bound #worst_tasks',take('bounds'))
 page('实际增量','相对 Sum384 的新增贡献','正数为节省，分母为 Current。BVI 计 SEI，CTC 不计。','集合 配置 方案 参考 点数 名义 首帧 后续 常规 旁路 载荷 文件 胜点','sample cfg label ref #n %gain %first %later %reg %ep %payload %file #win',take('fee_total'))
 page('逐点增量','相对 Sum384 的实测差异','正数为节省。分母为 Current 计费量。','集合 片名 配置 QP 方案 名义 载荷 文件 节省比特','sample seq cfg #qp label %gain %payload %file #delta',take('fee_points'))
 page('能力参考','同一批短窗的名义费用节省','正为节省，仅为概率费用。D4 沿用历史同窗结果。','配置 片数 点数 567 A4 D4 Sum384 Sum512 Pair17 Lean17 One17','cfg #clips #n %567 %A4 %D4 %Sum384 %Sum512 %Pair17 %Lean17 %One17',take('capacity'))
 page('关停对照','按原参数独立关闭各机制','BVI 开发集。损失为正表示比 Sum384 多付的码量，按 Current 文件比特归一化。','关闭掩码 配置 点数 片源 名义损失 首帧 后续 常规 旁路','id cfg #n #clips %loss %first %later %regular %ep',take('ablated'))
 page('误差来源','合并前后的目标选择','开发集，损失为正表示增加。r 以原均值行为参照，a 以静态预测行为参照。','设置 编号 方向 正则 精度 时钟 配置 名义损失 载荷损失 最差片','code #num feature ~reg #prec #clocks cfg %loss %byte %high',take('score'))
 page('衰减对照','事件次数与信息量更新','BVI 开发集。仅比较同一预测通路中的更新。最终模型独立学习每个通道的衰减。','设置 编号 方向 正则 精度 时钟 配置 名义损失 载荷损失 最差片','code #num feature ~reg #prec #clocks cfg %loss %byte %high',take('clocks'))
 page('最终概率反馈','静态、真实误差及非负约束','0 静态，1 有符号最终反馈，2 非负最终反馈，3 两种误差平均。速度列为整数移位参数，强度以 64 为单位。','编号 预选 反馈 速度 强度 配置 名义损失 载荷损失 最差片','arm #num #feedback #speed #gain cfg %loss %byte %worst',take('feed_avg'))
 for key,name in [('17a16','Pair17'),('19a16','Lean17'),('19aL','One17')]:
  page(name+'训练',name+' 反馈训练与量化','开发集。负值表示相对 Sum384 减少。模式 0 固定衰减，1 两时钟可学，2 单时钟可学。','编号 模式 轮次 精度 自由衰减 配置 名义损失 载荷损失 首帧 后续 胜片数','arm #mode #epoch #precision #freerate cfg %loss %byte %first %later #wins',take(key+'_score'))
 page('预测计时','仅计预测部分的实际访问与成本','BVI 八个开发点。相对时间以 Sum384 为 100%。本页不含完整解码。','方案 存储 布局 运行对象B ns每事件 平均比 最差比','label method layout #bytes ~time %vsSum %worst',take('cost_summary'))
"""
 a+=s[s.index(" page('顺序敏感性'"):].replace('分母为对应容量的 Arc','分母为 Sum384')
 put(lab17/'book17.py',a)
 put(lab17/'style17.py',src('style16.py').replace('from sixteen import r16','from seventeen import r17').replace('SIR-D6-16','SIR-D6-17'))
if __name__=='__main__':gen()
