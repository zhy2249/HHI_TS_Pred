from port12 import *
put(lab12/'style12.py',new(src('style11.py')).replace('from eleven import r11','from twelve import r12'))
s=src("book11.py");keep=s[:s.index(" page('费用来源'")]+s[s.index(" page('高容量对照'"):s.index(" page('结构消融'")]+s[s.index(' cc.save()'):]
z=names(new(keep)).replace('style11','style12').replace("take('capacity8')","take('capacity')")
z=z.replace('对Pulse8 名义对Pulse8','对Pulse8 对Pulse4 名义对Pulse8').replace('%vsPulse8 %ideal','%vsPulse8 %vsPulse4 %ideal')
pages=""" page('匹配基线','相对各自原 Pulse 的独立增量','正值表示节省的百分点。CTC 去掉 SEI，BVI 含 SEI，分母均取 Current。','范围 方案 参考 配置 片数 点数 名义 首帧 后续 区内 区外 载荷 文件 对Current 胜点 持平','sample label ref cfg #clips #n %gain %first %later %inside %outside %payload %file %whole #win #ties',take('fee_total'))
 page('独立逐点','不同区域的符号代价','区内仅限超过预测上限的直传符号，预测标志本身不变。','范围 方案 参考 配置 片名 QP 名义 首帧 后续 区内 区外 文件 多省比特','sample label ref cfg seq #qp %gain %first %later %inside %outside %file #delta',take('fee_points'))
 page('覆盖与访问','按实际事件数合并','reads 为每事件逻辑探测数。hits 为每个直传符号有效邻接位置数。','范围 方案 配置 总事件 直传符号 实际命中 转为概率行 分量数 转入比例 直传占比 探测每事件 命中每符号','sample label cfg #n #raw #links #converted #planes %activation %source ~reads ~hits',take('load'))
 page('上下文','同一上下文的跨次误差','仅开发集二阶预测，正为可节省百分点。未并入本版码流。','状态 配置 流数 片源 线性项 二次项 常规 旁路 整体','name cfg #n #clips %num %den %regular %ep %total',take('curves'))
 page('符号方向','各类相对位置的相关性','BVI 开发集，在分量内重置。正值有利。','编号 表示 配置 流数 片源 区外 区内 前十六 后续 总节省 最低 最高','j label cfg #n #clips %outside %inside %early %late %gain %low %top',take('sign_test'))
 page('联合回归','不同方向数和正则项的对照','每项用此前符号预测当前。开发集名义费用。','编号 配置 流数 片源 整体 区外 前十六','j cfg #n #clips %gain %outside %early',take('ml_test'))
 page('通道','符号与限幅幅值的分项作用','a 至 d 分别为区外帧内、区外帧间、区内帧内、区内帧间。','编号 方向 项 规模 配置 a b c d 总节省 最低片 最高片','key #axes terms #weight cfg %a %b %c %d %gain %weak %high',take('link_score'))
 page('缓存对照','实际整数概率行和历史位置表','b 为缓存索引位数，size 含历史、方向状态和临时量。正值有利。','代号 方向 b 字节 配置 流数 片源 总节省 转入比例 最低片 最高片 正向片','k #d #b #size cfg #n #clips %gain %activation %low %high #positive',take('lag_comp'))
 page('轨迹核验','BVI 各组的完整检查','基础模型按历史概率行核对。原始直传位置的总数等于全部事件减去 Pulse 已激活事件。','方案 阶段 流数 片源 事件 帧数 激活量 路径数 发布数 原直传 转入概率行 命中','label sample #count #sources #n #frames #active #paths #published #raw #converted #links',take('verification'))
 page('符号来源','CTC 44 个授权窗口的轨迹来源','来源、采集程序、对应语法和重建日志均保留指纹。','片名 配置 QP 帧数 直传符号 语法轨迹SHA256 原流SHA256 读取程序SHA256 日志SHA256','seq cfg #qp #frames #raw sign_path source reader log',take('captures'))
"""
put(lab12/'book12.py',z.replace(" cc.save()",pages+" cc.save()"))

