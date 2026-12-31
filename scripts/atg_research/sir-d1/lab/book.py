from means import *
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
   if p=='#':return int(v)
   if p=='~':return round(float(v),6)
   if p=='%':return cc.pct(float(v))
   if p=='+':return cc.pct(float(v),12 if float(v)>.019999 else 7 if float(v)>0 else 6 if float(v)<0 else 13)
   return v
  arr=[[cv(r,key)for key in z]for r in rows];sizes.append(len(arr));ln=lambda x:sum(2 if ord(t)>127 else 1 for t in x)
  widths=[max(13,min(42,max(ln(str(x[i]))if isinstance(x[i],str)else 12 for x in arr)+3),ln(k)+2)for i,k in enumerate(h)]
  cc.sheet(title,desc,note,h,arr,widths,lock,24)
 w=lambda r:r['scope']in ('LB7','RAC','main','outside')
 page('01 结论','D4-P 名义增量','绿色为节省，红色为损失。分母是 Current 对应点实际计费总比特。主窗与扩展有交叠。没有新码流、BD-rate 或整机时间。','集合 配置 片数 点数 对508 对567 显著性贡献 其余贡献 改善片数 改善点数 强先验低 强先验高','scope cfg #seqs #points +gain508 +gain567 +567_sig +without_sig #seqs_better #better +adv_lo +adv_hi',get('main'))
 page('02 读者贡献','相对 567 的增量来源','滤波与控制、联合色度改为历史预测。末位置和预测模式保留旧打分。LFNST 不变。名义费用按互斥事件分解。','集合 配置 总增量 N08.5滤波 N06.3联合色度 N09.5显著性 N04末位置 N07预测模式 其余净正点','scope cfg +gain567 +567_filter +567_joint +567_sig +567_last +567_pred #extra_pos',get('main'))
 page('03 分片','按序列复核 D4-P','各片在集合内等权。outside 排除 BQMall 与 Johnny，重复时段先在片内平均。','集合 配置 片名 点数 对508 对567 显著性 改善点数','scope cfg seq #points +gain508 +gain567 +567_sig #better',get('perseq'))
 page('04 工作点','全部 64 点的名义费用','分母为当点 Current 的实际计费量。强先验两列为高资源方案一次概率映射范围，没有不确定性时两列相同。','配置 片名 起点 帧数 QP 参考bit 对508 对567 显著性 联合色度 末位置 预测模式 滤波控制 强先验低 强先验高','cfg seq #start #frames #qp #current_bits +gain508 +gain567 +567_sig +567_joint +567_last +567_pred +567_filter +adv_lo +adv_hi',get('individual'))
 page('05 语法分解','已有预测与历史方向','前两列收益对原始概率。其余为已有输出行后的增量。仅作重复使用信息的诊断。Active 排除 N09.5。','宿主 范围 配置 任务 事件数 宿主对原 E4.1对原 全量追加 二分之一 四分之一 仅未改行 删首位真值 局部步长','version scope cfg section #n +parent_vs_raw +hist_vs_raw +naive +half +quarter +neutral +delay1 ~step',[r for r in get('values')if w(r)],4)
 page('06 状态','历史可恢复性的分区计数','只计四个标签。混合进位为构造位数。不是完整解码器的全局下界。','响应范围 第1龄 第2龄 第3龄 第4龄 逐龄位宽 分槽总位 混合进位','tag #classes1 #classes2 #classes3 #classes4 widths #width #radix',get('quotients'),1)
 page('07 条件代价','附加读者需要区分多少历史','附码为保留原编号后单独提供额外区别的位数。重编号一列是对原槽宽度的增量。','读者 年龄 原类数 新项单独 联合类数 最大细分 需拆分的类 附码bit 重编号增量bit','test #age #current #extra_alone #combined #max_refinements #split_classes #extra_conditional_bits #width_change',get('conditional'))
 page('08 遗忘','生存区间优化与固定预算','weighted prior 是既有表的加权评分保留率，只用于候选排序。分配预算针对历史槽。','方案 源范围 入选前 保留项 目标数 有效行 评分保留率 四龄占用 回复类数 槽位 显著性记录','method pool #available #records #targets #rows %weighted_prior_kept first_ambiguous sizes #bits #sig_records',get('lifetimes'))
 page('09 实现选择','把历史编号和真值分开递推','转换只在指定年龄执行；0 表示 48 位原标签，无附加转码。所有字节数均为额外转码和还原开销。'.replace('；','。'),'方案 掩码 转换年龄 各龄类数 槽位bit 边界B 代表B 合计B 更新次数','profile #mask levels groups #slots #rank_bytes #rep_bytes #actual_B #updates',get('trade'))
 page('10 共享强度','因果混合与后见对照','实值概率下的相对 567 名义收益。最后三列事后知道各子流的最佳固定强度，无法直接部署。','集合 配置 固定两档 共一份 分两份 分九份 分37份 层次共享 事后一份 事后九份 事后37份','scope cfg +fixed_two +one_state +two_state +nine +private37 +tree +best_one +best_nine +best_private',get('evidence'))
 page('11 近似自适应','整数双统计量与反馈延迟','all 使用全 E4.1 方向。D4 只读选中项。prior 为延迟 8 步并缩小更新量。一次映射的上下界按各事件可能的原打分计算。','范围 配置 字典 策略 二次映射 一次低 一次高 确保正向点 零档占比 四分之一档 二分之一档 全档','scope cfg mode rule +gain +lo +hi #positive ~zero ~quarter ~half ~all',[r for r in get('states')if w(r)],3)
 page('12 轻量消融','替换弱项和修正强项','D4-P 的完整读出与开销见下一页。D4y 逐事件结果等于双答案 D4-Y。净读取只计权值，不计目录。','方案 范围 配置 对508 对567 改善点数 最差片 最差片增量 每位新增 每位减少 净读表 读表峰值','method scope cfg +gain508 +gain567 #improved567 weakest +minseq ~filter ~removed ~net #peak',[r for r in get('replacement')if w(r)],3)
 page('13 打包验证','三种查表实现','pairFilter 即 D4-P，pairAll 即 D4-Y。选择比例为真值确实改变附加结果的常规事件占比。控制按 1 字节目录和触发后 20 字节计。','方案 集合 配置 对508 对567 表项触发比 每位读表 净增读表 峰值 选择比例 记录B每位 控制B每位','model scope cfg +gain508 +gain567 ~active ~lookups ~net #peak ~select ~data_B ~metadata_B',get('packed_check'),3)
 page('14 固定存储','布局与大小','净增加按释放 N08.5 的 480 B 权值计算。配对方案额外条目另列。','方案 上下文数 有效行 记录数 物理槽 目录B 控制B 掩码B 布局B 净增B','method #active #rows #records #entries #route_B #control_B #filter_B #bytes #net_B',get('packing'),1)
 page('15 来源隔离','按历史拟合和开发内容排除','每片等权。other_content 仅两片 RA。因早期研发已观察过 CTC，本表不代表真正盲测。','范围 配置 片数 点数 对508 对567 非显著性 改善点 强先验低 强先验高 内容','scope cfg #seqs #points +gain508 +gain567 +other #wins +adv_lo +adv_hi contents',get('separation'))
 page('16 BVI局部','以已有分层记录检测反例','2 表示预测模式，3 表示 LFNST。仅最近两级历史可见。按每百万本族事件的名义节省 bit 计，非整流百分数。','配置 宿主 读者 方法 总事件 保留数 节省bit 每百万节省bit 改善片 片数','cfg version reader policy #events #sample ~saved_bits ~per_million #better #seqs',[q for q in get('bvi')if q['role']=='bvi_check'],3)
 cc.save()
 with ZipFile(cc.F)as z:
  assert z.testzip()==None
  for k in z.namelist():
   if k.endswith('.xml'):ET.fromstring(z.read(k))
  for i,n in enumerate(sizes,1):
   sheet=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));items=sheet.findall('.//{*}row')[3:]
   assert n==len(items) and not sheet.findall('.//{*}f')
   if i==1:
    for r,y in zip(items,get('main')):
     assert abs(float(r.findall('{*}c')[5].find('{*}v').text)*100-float(y['gain567']))<1e-10
if __name__=='__main__':build()
