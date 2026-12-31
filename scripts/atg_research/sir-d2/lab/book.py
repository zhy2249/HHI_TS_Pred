from base import *
import cells as cc
from xml.etree import ElementTree as ET
from zipfile import ZipFile
def build():
 cc.sheets.clear();sizes=[]
 def page(title,desc,note,keys,names,rows,lock=2):
  h=keys.split();z=names.split();assert len(h)==len(z),(title,len(h),len(z))
  def cv(r,k):
   p=k[0];v=r[k[1:]]if p in '#%~+'else r[k]
   if v=='':return '—'
   if p=='#':assert float(v).is_integer();return int(float(v))
   if p=='~':return round(float(v),6)
   if p=='%':return cc.pct(float(v))
   if p=='+':return cc.pct(float(v),12 if float(v)>.019999 else 7 if float(v)>0 else 6 if float(v)<0 else 13)
   return v
  arr=[[cv(r,key)for key in z]for r in rows];sizes.append(len(arr));ln=lambda x:sum(2 if ord(t)>127 else 1 for t in x)
  widths=[max(13,min(42,max(ln(str(x[i]))if isinstance(x[i],str)else 12 for x in arr)+3),ln(k)+2)for i,k in enumerate(h)]
  cc.sheet(title,desc,note,h,arr,widths,lock,24)
 leaders='tI_F8 rH25_18 uH25_28 cY11 cX14 uH13_17 rR12_18 cY22 rF0_0'.split()
 best=sorted([x for x in get('main')if x['plan']in leaders and x['sample']=='both'],key=lambda r:(leaders.index(r['plan']),r['cfg']))
 page('01 主要结论','完整替换 354 项的单模型取舍','主窗与追加窗每配置各 16 点。相对 Current，正数表示名义节省。↓ 为同口径降幅。没有实测 BD-rate 或耗时。','方案 配置 原567 新节省 保留率 增量百分点 查询数 解析项组 退化常数 响应B 含控制B 布局↓ 判定每bin 判定↓ 读取每bin 累加项 异或','plan cfg %parent %saving %retained ~change ~query ~linear ~fixed ~responses ~packed %packed_drop ~checks %drop_union ~reads ~acc ~xor',best)
 page('02 预算控制','相同条件子空间下的共享价值','kH 对齐响应字节，kA 再考虑局部翻转位。额外读取假设同一 bin 内能免费合并重复编号。','字典 独立对照 窗口 配置 共享响应B 独立响应B 共享全B 独立全B 共享节省 独立节省 差值百分点 共享保留 独立保留 额外读取下限','plan control sample cfg ~shared_B ~control_B #all_B #all_control_B %shared %private ~advantage %ret_shared %ret_control ~code_only_extra',get('matched'))
 page('03 九项分解','按不重叠语法方向分解','每项分母仍为整条 Current 码量。原、现读取均按全部常规 bin 均摊。字典公用部分不重复收费。','版本 配置 方向 名称 原节省 新节省 差值百分点 保留率 查询项 解析项 常数项 原响应B 本地响应B 原比较 新比较 原读取 新读取 累加斜率 异或','method cfg id task %parent %saving ~change %retained #queries #analytic #fixed ~old_B ~local_B ~old_checks ~checks ~old_reads ~reads ~slopes ~xor',[q for q in get('branches')if q['sample']=='both'and q['method']in leaders],3)
 page('04 全部候选','离线方案对照','core 为事先冻结，extension 为看过结果后的补充。开发集为 BVI 事件重加权，右侧 232 项为另一套覆盖范围。','版本 配置 批次 角色 开发保留 508原 567原 主窗 追加窗 合并节省 保留率 差值百分点 最差点差 最佳点差 胜出点数 KL折算 同行率 扩展范围 232原 232新 232保留 混合节省','method cfg stage variant %dev_ret %base508 %parent %main %extra %saving %retained ~change ~worst ~best #better %kl %identical restricted %local_parent %local %local_ret %mixed',get('scorecard'))
 page('05 每片窗口','按四个 QP 等权','full 全替换。common 仅换 232 项，保留 122 项。多个时间窗分别展示。','版本 配置 覆盖 窗口 序列 点数 508原 567原 新节省 差值百分点 保留率 替换区原 替换区新 替换区保留','method cfg scope window seq #points %base508 %parent %saving ~change %retained %old_active %new_active %ret_active',[r for r in get('perseq')if r['method']in leaders])
 page('06 QP分层','各配置和 QP 分层','主窗加追加为 both。扩展 LB7、RAC 只看替换区域的保留率。','方案 配置 覆盖 范围 QP 点数 原567 新节省 差值百分点 保留率 替换区保留','method cfg scope sample #qp #points %parent %saving ~change %retained %ret_active',[q for q in get('perqp')if q['method']in leaders])
 page('07 逐点','记录中的工作点','完整视图另含缺两个 QP 的四个点，汇总已排除。对照未改变旧码流和重建。','方案 配置 覆盖 窗口 序列 QP 原比特 处理bin 567原 新节省 差值百分点 保留率 替换区原 替换区新 同行率 点号','method cfg scope window seq #qp #ref_bits #active_bins %parent %saving ~change %retained %old_active %new_active %identical case',[x for x in get('estimates')if x['method']in leaders])
 page('08 紧凑布局','有实际字节布局的模型','响应与总大小用 B。各细目用 bit。对比相同字段接口，不含字段生成代码或活动历史缓存。','模型 联合项 解析组 常数项 斜率数 条件位 引用去重 响应B 含控制B 降幅 字典bit 索引bit 斜率bit 直接bit 连线bit 比较bit 头部bit 门控bit 偏置bit 映射bit 补齐bit 绝对和界','plan #query #linear #fixed #slopes #conditions #local_tests ~responses #packed %packed_drop #book_bits #refs_bits #slopes_bits #direct_bits #links_bits #predicate_bits #header_bits #routes_bits #bias_bits #odds_bits #pad_bits #max_bound',get('footprint'))
 page('09 逻辑运算','按常规事件数加权','计算每 bin 的判定、查表、累加。判定↓相对于已去重原版。读取含间接字典，不含常驻描述符。','模型 配置 窗口 判定位 比较数 秩位数 比较↓ 一级读 总读取 总读取↓ 斜率 累加项 异或 合并后累加 合并后异或','plan cfg sample ~raw ~checks ~rank %drop_union ~lookup ~reads %drop_reads ~slopes ~acc ~xor ~fused_acc ~fused_xor',get('main'))
 page('10 共享频率','共享响应的实际流量','多方向为有两个或更多 N 方向实际调用。四端口下限忽略冲突和比较开销。','模型 配置 窗口 字典使用 多方向 九方向 多任务流量 一级读取 去重后字典 总读取下限 字典可省率 四端口下限 峰值码字 最少副本 前32覆盖','plan cfg sample #sites #multi #nine %traffic_multi ~requests_per ~unique_per ~min_per %avoided ~min_slots4 #max_different #replicas %top32',get('sharing'))
 page('11 位并行','64 位字平面计算','假定输入位能低成本布线。掩码B 是独立预存所有门控掩码的额外容量。','模型 配置 样本 余下读取 标量项 位组 布线位 异或64 计数64 负号掩码 总掩码B 最坏计数','plan cfg sample ~lookups ~terms ~packets ~wire ~xor64 ~popcount ~neg #weights64_all #maxpc',get('packet'))
 page('12 数值例子','三个真实常规事件的最终概率','raw 为已有 CABAC 概率行。给定路由，从常量累加到最终分数再取整。','模型 语法组 角色 活动掩码 原行 真值 初始分 最终分 档位 分子 分母 结果行 P1 码长bit','plan #group #task #gate #raw #truth #start #score #step #ratio_a #ratio_b #final ~p1 ~bits',get('example'))
 page('13 内容敏感性','按片源或片段逐个排除','content 先在片内平均多个时间窗。横线表示没有排除。','模型 配置 聚合单位 排除项 数量 原节省 新节省 保留率','plan cfg unit omitted #titles %parent %saving %retained',get('sensitivity'))
 page('14 数据覆盖','旧输入覆盖和 Current 身份','full=1 才具有原 354 项完整地址。PSNR 仅登记已存 Current。','工作点 完整覆盖 窗口 配置 片名 起点 帧数 QP 原码量 Y U V 扩展组','case #full window cfg seq #start #frames #qp #ref_bits ~y ~u ~v pools',[dict(r,full=idx(get('availability'),'case')[r['case'],]['full'])for r in get('cases')])
 cc.save()
 with ZipFile(cc.F)as z:
  assert z.testzip()==None
  for f in z.namelist():
   if f.endswith('.xml'):ET.fromstring(z.read(f))
  for i,n in enumerate(sizes,1):
   sh=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));rows=sh.findall('.//{*}row')[3:]
   assert len(rows)==n and not sh.findall('.//{*}f')
   if i==1:
    for r,y in zip(rows,best):
     assert abs(float(r.findall('{*}c')[3].find('{*}v').text)*100-float(y['saving']))<1.e-9
if __name__=='__main__':build()
