from port11 import *
put(lab11/'style11.py',new(src('style10.py')).replace('from ten import r10','from eleven import r11'))
q=src('book10.py')
s=names(new(q[:q.index(" page('拟合对照'")]+q[q.index(" cc.save()"):])).replace('style10','style11')
pages=""" page('结构消融','关闭或替换先前校准','四个开发源，实际整数行的名义节省。01 关闭旧校准。','编号 配置 流数 片源 常规 系数 旁路 首帧 整体 获益流 获益片源','z cfg #n #clips %regular %level %ep %first %total #wins #positive',take('probe_select_score'))
 page('固定反馈训练','重训时预先扣除后续校准的影响','同一初始化的第十三轮对照。正值表示节省的百分点。','配置 片名 QP 整体 常规 系数 旁路','cfg seq #qp %bits %control %coeff %ep',take('teacher_points'))
 page('分段估计','每 256 个同类事件作一次响应预测','二阶诊断，输入按片源分离。各方向只取已经结束的同类段。','编号 特征 保留率 收缩方式 秩 配置 流数 片源 线性项 二次项 估计增量','k key ~decay cut #r cfg #n #clips %num %den %gain',take('rank_test'))
 page('遗忘时间','单个记忆长度的对照','每个事件都更新，二阶估计。时间为同类事件数。','表示 正则 时间 配置 流数 片源 信号 曲率 净改善 半强度','key ~lam #time cfg #n #clips %signal %cost %gain %half',take('predict_score'))
 page('通道','去掉旧模块后还可回收多少','off 0 保留，1 移除原校准，3 同时移除路径表。own 是恢复量，net 已扣除损失。','编号 off 表示 时间 正则 配置 片源 损失 恢复 净改善','id #off part #time ~lam cfg #clips %loss %own %net',take('ablation'))
 page('映射','整数实现与反馈位置','z 是当前试验编号。off 1 时替换旧校准。span 为更新间隔的二进对数。','编号 off 通道 伸缩 span 位置 补偿 配置 常规 系数 旁路 整体 获益点','z #off #idx #power #span #route #correct cfg %regular %level %ep %total #wins',take('joint_compare'))
 page('共享选择','两组特征在同一通道内竞争','choices 为 2 时读写同一分量，为 4 时允许相互交叉。估计增量以 Current 总码量为分母。','拟合 代号 选择数 正则 交叉 历史输入 原标量 配置 线性项 二次项 净改善','training #mode #choices ~ridge #cross #xz #zz cfg %num %den %net',take('route'))
 for tag,label in [('trial','宽度对照'),('fused','选择对照'),('quick','整数冻结')]:
  page(label,'拟合外四片开发集的名义费用','tiny 1 指 Scale4，shift 指更新间隔的二进对数。正为相对 Scale8 的节省百分点。','代号 tiny shift 配置 点数 获益点 获益片 常规 系数 旁路 整体 最低片 最高片','code #tiny #shift cfg #n #wins #positive %regular %level %ep %total %min_clip %max_clip',take(tag+'_score'))
 page('紧凑权值','新增定向校准表','实际文件含尾数、指数和任务选择位图，weight 只统计尾数。','代号 尾数 指数 位图 总字节 最大绝对权值 平方误差 指纹','tag #weight #exp #mask #total #max_w #error sha',take('precision'))
 page('标量一致性','BVI 标量和 SIMD 逐事件验证','saturated 按坐标写入统计，peak 是第二次点积的最大绝对值。','阶段 方案 流数 帧数 事件 激活 路径 发布 选择历史 通道次数 限幅 饱和 峰值','part label #streams #frames #events #active #path #published #selected #features #clipped #saturated #peak',take('sync'))
 page('读写计数','事件加权的调用密度','per_bin 只含继承的路径计数器。changed 比较新增校准与其内部行。','阶段 配置 方案 总事件 参与 发表次数 路径读数 每事件发表 行改变 参与比例','sample cfg label #n #active #published ~per_bin ~publication #changed ~active_frac',take('load'))
"""
s=s.replace(" cc.save()",pages+" cc.save()").replace("发表次数","更新次数").replace("每事件发表","每事件更新")
put(lab11/'book11.py',s)

