from base import *
import bv_cells as cc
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
 s=get('bv_show')
 labels={'core':'LB 七片或 RA 四片 C','old_audit':'较少探索的五片','all':'全部旧点按片等权','C':'Class C','E':'Class E','D':'Class D','extra':'补充时间窗','main':'原主窗'}
 def scope(r):return dict(r,span=labels[r['scope']])
 note='正数表示名义节省。增量以相同 Current 总比特为分母。未经原生编码和 BD-rate 测量。'
 keys='567整体 新版整体 对567增量 常规贡献 旁路贡献 首帧贡献 后续帧贡献 距3%差额'
 codes='%base %total +inc +reg +ep +first +later %gap'
 page('整体','冻结后的离线评价',note,'范围 配置 版本 片数 点数 '+keys+' 获益点 总量达3%点 最低增量 最高增量','span cfg model #clips #n '+codes+' #win #over %min_inc %max_inc',[scope(r)for r in sorted(s,key=lambda r:(r['scope']!='core',r['scope'],r['cfg']))])
 page('模型对照','同一输入上的固定版本比较','A 保留 567 概率。D 从 Current 直接生成。中间三项为离散化的概率混合，入选完全由 BVI 决定。','配置 模型 入选 点数 '+keys,'cfg model #picked #n '+codes,[r for r in get('bv_summary')if r['scope']=='core'])
 page('分片','每片每个时间窗取四个 QP 均值',note,'片名 配置 时间窗 '+keys+' 获益点 最差点增量','seq cfg window '+codes+' #win %min_inc',get('bv_sequence'))
 page('按QP','主范围的分 QP 名义费用','同配置内各片等权。分 QP 结果不能作为 BD-rate。','配置 QP 片数 '+keys,'cfg #qp #clips '+codes,get('bv_qp'))
 page('逐点','全部 64 条既有轨迹','前期探索片保留 build 标识。audit 仅为较少探索片名，不构成新的盲测。','片名 配置 窗口 历史组 起点 帧数 QP 码流比特 '+keys+' 相对567归一 原始名义 567名义 新版名义','seq cfg window split #start #frames #qp #bits '+codes+' %relative ~raw ~old ~cost',get('bv_primary'))
 page('九方向','按照接收事件归因','列值在同一点上可相加。删去某任务会影响后继状态，因此这些数值不能当作独立启用收益。','范围 配置 增量 N01 N02 N03 N04 N05 N06 N07 N08 N09 旁路','span cfg +inc +N01 +N02 +N03 +N04 +N05 +N06 +N07 +N08 +N09 +EP',[scope(r)for r in s])
 page('任务','37 个常规任务与旁路事件','主范围内同片各点先平均。实际事件数与改变概率行的次数直接求和。','配置 任务 名称 事件 改行 567整体 对567增量 新版整体','cfg key label #n #switched %base +inc %total',[r for r in get('bv_units')if r['scope']=='core'])
 page('BVI选型','完整 BVI 开发组的五种读出','以各条原码流实际比特作分母。按配置、片名分层等权。胜出次数按 35 条实计。','模型 入选 综合增量 LB增量 RA增量 获益条数','tag #picked +score +LB +RA #wins',get('bv_selection'))
 page('BVI开发','35 条开发码流的增量','各模型的增量均独立与 567 比较。此表参与选型。','片名 配置 帧数 QP 567整体 A A75D25 A50D50 A25D75 D','seq cfg #frames #qp %base +A +A75D25 +A50D50 +A25D75 +D',get('bv_development'))
 page('轮次比较','四轮拟合与开发子流预选','只对开发子流计算。分母为所抽子流内的 Current 名义费用。完整开发集评价另列。','方案 轮次 常规缩放 旁路缩放 常规贡献 旁路贡献 合计 LB RA 入选轮次','method #epoch ~reg ~ep +cr +ce +score +LB +RA #chosen',get('bv_epochs'))
 page('采集清单','BVI-DVC 原码流只读核验','fit 只拟合，dev 只选型。两组按片名隔离。旧 567 的 R1 部分历史上见过开发片。','片名 配置 用途 QP 帧数 通过帧数 常规 旁路 地址复算 地址读取 码流SHA256','seq cfg fold #qp #frames #frames_ok #regular #ep #aligned #reads source',get('bvi'))
 page('轨迹核验','历史轨迹与因果性检查','对抽中的事件翻转当步标签并改变旧 B8 槽位，验证预测不变。D 还翻转 567 行。','编号 帧数 事件 抽样核验 地址复算 地址读取 B8异于567','id #frames #n #masked_trials #matched #reads #b8_changed',get('bv_guard'))
 names=dict(small='基础读出',h='增加历史读出',addr='增加地址读出',full='完整读出',memory_effect='历史的边际作用',address_effect='地址的边际作用',interaction='交互项')
 page('读出对照','历史读出与地址读出','均在完整 BVI 开发集上。保持写入和状态演化不变，只屏蔽当步读出。前四项相对 567，后三项比较不同读出。','试验 综合 LB RA 正收益条数','note +score +LB +RA #wins',[dict(v,note=names[v['key']])for v in get('bv_effects')],1)
 page('旧码量核查','历史 Current 与 567 的整数重放','旧码量用于检验 567 名义费用的偏差。新版尚未整数重放，禁止将偏差用于修正其成绩。','片名 配置 窗口 QP Current比特 567比特 567码量节省 567名义节省 偏差 新版名义 新增名义','seq cfg window #qp #current_bits #old567_bits %old567_packet %old567_nominal %diff %new_nominal +extra_nominal',get('bv_measure'))
 cc.save()
 with ZipFile(cc.F)as z:
  assert z.testzip()is None
  for f in z.namelist():
   if f.endswith('.xml'):ET.fromstring(z.read(f))
  for i,n in enumerate(sizes,1):
   sh=ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'));rows=sh.findall('.//{*}row')[3:]
   assert len(rows)==n
   if i==1:
    assert abs(float(rows[0].findall('{*}c')[6].find('{*}v').text)*100-float(s[0]['total']))<1e-8
if __name__=='__main__':build()
