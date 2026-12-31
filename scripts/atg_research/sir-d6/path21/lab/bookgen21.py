from twentyone import *
src=(lab18/'book18.py').read_text()
a=src[:src.index(" page('资源效率'")]
a=a.replace('from eighteen import','from twentyone import').replace('work18','work21').replace('lab18','lab21').replace('tab18','tab21').replace('save18','save21').replace('pub18','pub21').replace('tb18','tb21').replace('style18','style21').replace('六轮','七轮').replace('Pair17','Wave18')
a=a[:a.index(' order={')]+""" order={k:i for i,k in enumerate(['Split21','Sum21','Share21','Thin21','Wave18','Pair17','Sum512','A4','567'])}
"""+a[a.index(' main='):]
b=""" page('直接增量','相同事件的费用变化','相对所列参考，正数表示节省。每项使用其本身的 Current 计费口径。','样本 配置 版本 参考 片数 点数 名义 首帧 其它 常规 旁路 载荷 文件 胜点','sample cfg label ref #clips #n %nominal %first %rest %reg %ep %payload %file #win',take('phase'))
 page('逐点增量','逐点费用与文件差异','check 和 ctc 分列。正数表示节省。','样本 配置 片名 QP 版本 参考 名义 载荷 文件 节省bit','sample cfg seq #qp label ref %nominal %payload %file #bits',take('phase_points'))
 page('交互','两种状态规则在不同基础表上的互补','full 和 reduced 为双小计加组偏置的额外节省，interaction 为后者减前者。对数交互方向相反。','集合 配置 片源 点数 完整基础表 精简基础表 交互 对数交互','sample cfg #clips #n %full %reduced %interaction %logratio',take('interaction'))
 page('逐点交互','固定路径四角比较','按同文件 Current 归一。对数交互不依赖共同分母。','集合 配置 片源 QP 完整基础表 精简基础表 交互 对数交互','sample cfg seq #qp %full %reduced %interaction %logratio',take('interaction_points'))
 page('频次','路径和事件计数','detail 与 unique 分别是 Split21 常规写回中差分非零及不同于总分的次数。后四列为相对 Wave18 改变输出行的事件个数。','集合 配置 片名 QP 事件 活动 路径 非零 不同 Sum21 Split21 Thin21 Share21','sample cfg seq #qp #n #active #paths #detail #unique #Sum21 #Split21 #Thin21 #Share21',take('exposure'))
 page('资源效率','相对 567 单位成本的收益','相同配置分别计算，时间以超过 Current 的部分为成本。','配置 方案 BD率 解码比 固定B 时间效率 存储效率 等效时间 等效字节','cfg label %bd %time #bytes %unit_time %unit_rom %goal_time ~goal_rom',take('value567'))
 page('固定存储','各项存储所用字节数','模型按紧凑布局计，运行对象还包含部分动态内存，二者不可相加。','方案 基表 权值等 辅助 空间 路径 分组 模型合计 计数器 其它历史 上边界 对象','label #base #weights #cal #border #selector #signs #fixed #counters #other_history #upper #object_extra',take('memory'))
 page('候选身份','两套基础模型与两种反馈布局','包含条件源码与控制文件 SHA-256。','版本 信令 结构 表数 基表B 全部B 更新文件 文件SHA256 生成头文件 头文件SHA256','name signal #form #tables #base #fixed mark control header syntax',take('cards'))
 page('编译结果','实际程序和只读段大小','同一 HHI 主程序，不等同于规范所需存储。','版本 大小 代码段 只读段 SHA256','label #size #code #rodata sha',take('sections'))
 page('片源敏感性','每次剔除一条片源','逐片 6∶1∶1，直接相对所列基线计算。','配置 方案 参考 片数 平均 最小 最大 获益','cfg label ref #clips %avg %lo %hi #wins',take('stability'))
 page('时间敏感性','七轮交替和逐轮剔除','分母是同期 Wave18。同轮更快次数来自进程 CPU 时间。','配置 片名 QP 版本 时间比 同轮更快 剔除最小 剔除最大','cfg seq #qp label %pct #faster %lo %hi',take('sensitivity'))
 page('八行系数','一个字节对精确恢复八行','每行的整数区间取交，取可行斜率中的一组 A B。','组 通道 A B 可行斜率数 k0 k1 k2 k3 k4 k5 k6 k7','#g #axis #a #b #choices #k0 #k1 #k2 #k3 #k4 #k5 #k6 #k7',take('pairs'))
 page('等价版时间','八条已有 BVI 码流','真实原生解码，分母为原 Wave18。','序号 片源 配置 QP 原秒 等价秒 比值 同轮更快 剔除最低 剔除最高','#i seq cfg #qp ~base ~test %ratio #faster %low %high',take('Line21_points'))
 page('初次假设','两个小计对当前与后续的独立价值','开发源正数为节省，载荷为固定事件路径上的整数计数。','配置 试验 流数 名义 载荷 首帧 其它 旁路 常规','cfg tag #n %nom %fee %first %later %ep %regular',take('grid_summary'))
 page('插值','分档到连续的变化','相对 Wave18。先验证 exact，再比较不断改变状态的版本。','方案 配置 点数 名义 载荷 片源最低 片源最高','tag cfg #n %gain %fee %lo %hi',take('lines_summary'))
 page('传播偏差','单次近似和同一参数重复使用的差别','按开发集总比特归一。此处为机制分析，与分片源等权不同。','版本 单次收益 单次代价 一阶量 路径代价 路径收益 实际线性项 实际KL 实际名义','tag %approx %block %linear %energy %tangent %score %kl %delta',take('gap_law'))
 page('路径拟合','完整路径的受限拟合','估计作用，是整数回放前的二次近似。','结构 误差来源 分配 幅度均值 最小 最大 训练 开发','name #feature choice ~avg ~low ~high %projection %dev',take('path_fit'))
 for key,name in [('law','局部拟合'),('shared','有序拟合')]:
  page(name,'开发集上的'+name,'正数表示比 Wave18 节省的百分点。片源等权。','配置 方案 点数 名义 载荷 首帧 其它 最小 最大 获益片源数','cfg tag #n %nom %fee %first %later %low %high #wins',take(key+'_summary'))
 page('组合','不同表预算下的更新方式','byte 相对 Wave18，gain 相对同一套表的旧转移，正数表示节省。','配置 原表索引 更新方式 固定B 名义 载荷 同表增量 交互 胜片源数','cfg base name #bytes %nominal %byte %gain %interaction #cases',take('mix_summary'))
 page('核验','全部原生记录','实际重建与原始参考逐帧一致。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
"""
put(lab21/'book21.py',a+b+src[src.index(' cc.save()'):])
put(lab21/'style21.py',(lab18/'style18.py').read_text().replace('eighteen import r18','twentyone import r21').replace('SIR-D6-18','SIR-D6-21'))

