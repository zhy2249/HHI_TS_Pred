from verifyport19 import *
def gen():
 s=copyfrom(source('book18.py')).replace('style18','style19').replace("'Wave18':0,'Byte18':1,'Swift18':2","'Gate19':0,'Wave18':1")
 s=s.replace('六轮','八轮')
 prev=[]
 for line in s.splitlines():
  if " page('资源效率'" in line:break
  if any(" page('"+k+"'" in line for k in ['解码时间','时间汇总','BVI整数重放','BVI整数明细']):
   line=line.replace('Pair17','Wave18')
  prev.append(line)
 mid="""
 page('贡献分离','入口费用与后续状态传播','正数表示比 Wave18 多付的码量。select 仅计载荷，check 和 ctc 另给出计费文件差值。','集合 配置 片源 点数 触发占比 继续占比 其它行改变 更新次数比 名义 入口 后续 首帧 载荷 文件','sample cfg #clips #n %hit %continued %alter %updates %loss %direct %carried %first %payload %file',take('by_phase'))
 page('逐点传播','逐点使用相同语法路径','按各点 Current 比特归一。名义费用为入口与后续之和。','集合 配置 片名 QP 触发占比 继续占比 其它行改变 更新次数比 名义 入口 后续 首帧 载荷 文件','sample cfg seq #qp %hit %continued %alter %updates %loss %direct %carried %first %payload %file',take('phase_points'))
 page('方案比较','路径不可直接丢弃','开发集。读出与转移按相同入口规则比较，整链删除还会跳过后续输出。时间仅为预测部分。','配置 规则 入口 整链 继续 仅读出 整链删 限定终点 无输入 留转移 加空间 补算 预测时间','cfg cut %head %chain %resume %read %drop %terminal %no_input %early %spatial %escape %time',take('diagnosis'))
 page('频率','各任务的调用比例及名义贡献','相对 Current 与相对 Z4 分列。直接符号单列。','配置 任务 调用 入口 终点 对Current 对Z4 散度 相同行 每事件路径单元','cfg label %visits %first %end %wave %host %div %match ~cells',take('traffic'))
 page('预测计时','BVI 开发点的实际预测时间','固定同核，顺序交替。时间包含预测、更新及轨迹访问，未包含完整解码器。','方案 配置 点数 预测ns 参考ns 比值 删轮最低 删轮最高 更快轮数','code cfg #n ~ns ~base %pct %lower %upper #wins',take('timing_summary'))
 page('接口计时','保持码流的接口对照','同一份 Wave18 码流，未将这个改动叠入 Gate19。','编号 片名 配置 QP 原秒 新秒 时间比 更快轮数 删轮最低 删轮最高','#i seq cfg #qp ~base ~test %ratio #faster %low %high',take('Shared19_points'))
 page('资源效率','固定存储与额外时间的单位收益','按配置以同期 567 的收益除以单位额外成本归一。gain 为负 BD-rate 的相反数。','配置 方案 节码 时间 固定B 时间效率 存储效率 同效时间 同效字节','cfg label %gain %time #bytes %relative_time %relative_storage %equivalent_time ~equivalent_storage',take('efficiency'))
 page('片源敏感性','每次剔除一条序列','Gate19 对对应基线。负值为改善。','配置 参考 片数 平均 最低 最高 获益片数','cfg ref #points %avg %min_deleted %max_deleted #wins',take('stability'))
 page('时间敏感性','八轮同序号配对','分母为同期 Wave18 的 CPU 时间中位数。','配置 片名 QP 更快轮数 比值 删轮最低 删轮最高','cfg seq #qp #faster %pct %low %high',take('sensitivity'))
 page('完整性','码流及解码器身份','计入模型标识和头部。已逐帧核对重建结果。','片名 配置 QP 方案 标识 帧数 通过帧数 原流SHA256 当前流SHA256 解码程序SHA256','seq cfg #qp label identity #frames #checked source stream decoder',take('ctc'))
"""
 put(lab19/'book19.py','\n'.join(prev)+mid+s[s.index(' cc.save()'):])
 put(lab19/'style19.py',source('style18.py').replace('from eighteen import r18','from nineteen import r19').replace('SIR-D6-18','SIR-D6-19'))
if __name__=='__main__':gen()
