from twenty import *
wk=work20;dist=pub20;srcdir=lab20;take=tab20;export=save20;tb=tb20
import style20 as cc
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
   if p=='+':return cc.pct(float(v),12 if float(v)>.05 else 7 if float(v)>0 else 6 if float(v)<0 else 13)
   return v
  arr=[[cv(r,key)for key in z]for r in rows];sizes.append(len(arr));ln=lambda x:sum(2 if ord(t)>127 else 1 for t in x)
  widths=[max(13,min(42,max(ln(str(x[i]))if isinstance(x[i],str)else 12 for x in arr)+3),ln(k)+2)for i,k in enumerate(h)]
  cc.sheet(title,desc,note,h,arr,widths,lock,24)

 note='BVI 逐片源等权。以 Current 原文件为分母，相对 Wave18 多付为正。整数载荷和名义费用均不是 BD-rate。'
 page('冻结复核','保留 Z4 的必要性和可压缩部分',note,'样本 版本 配置 片源数 流数 名义 整数载荷 首帧 其余 旁路 保留比例 最低损失 最高损失','part model cfg #clips #n %loss %fee %first %later %ep %restored %low %high',take('final_summary'))
 page('逐源','候选在各片源的整数差额',note,'样本 配置 片源 模型 点数 名义 载荷 首帧 其余 旁路','part cfg seq model #n %loss %fee %first %later %ep',take('final_clips'))
 page('逐点','逐流相对 Wave18 的差异',note,'样本 编号 配置 片源 QP 模型 名义 载荷 载荷差bit 首帧 其余','part #i cfg seq #qp model %loss %fee #change %first %later',take('final_points'))
 page('分数可恢复性','加权平方误差的变化','stock 保留原历史，blank 从子流入口取消全部基础分数。可恢复比例与实际节码分列。','版本 历史 配置 片源数 流数 原能量 残差 可解释量 恢复比例','tag state cfg #clips #n %energy %unexplained %restored %fraction',take('energy'))
 page('因果重放','从清零状态起算真实预测',note,'模型 配置 点数 名义 载荷 二次代价 首帧 其余 旁路','label cfg #n %nominal %fee %energy %first %later %ep',take('recover_avg'))
 page('任务误差','线性重建后仍有多少费用','开发集。任务号对应固定语法。贡献按事件归属分配，不能视为独立开关。','版本 配置 任务0 任务1 任务10 任务11 任务13 任务17 任务28 任务31','label cfg %t0 %t1 %t10 %t11 %t13 %t17 %t28 %t31',take('recover_tasks'))
 page('删除和补偿','不同信息预算下的删除和补偿','判断和查表为拟合轨迹上的调用比例。资源为紧凑字节。逐点载荷变化采用开发集。','版本 总量B 基表B 补偿B 表数 判断比例 查表比例 LB名义 LB载荷 RA名义 RA载荷','label #storage #fixed #charge #tables %test_pct %lookups_pct %LB_nominal %LB_fee %RA_nominal %RA_fee',take('trial_summary'))
 page('保留表重估','用剩余的表解释丢失的信息','A、B、C 为三种拟合权衡。两套复核参数在开发数据上确定。','版本 总量B 表数 判断比例 查表比例 LB名义 LB载荷 RA名义 RA载荷','label #bytes #tables %test_pct %lookup_pct %LB_nominal %LB_fee %RA_nominal %RA_fee',take('realloc_scores'))
 page('结构','实际整数响应及索引预算','字节含基表结构。tests 与 lookups 按 77 条拟合流的全部常规事件累计。','版本 索引 真值项系数 基表B 响应B 独立条件 实际判断 实际查表 表数','label #idx ~signal #fixed ~responses #distinct #tests #lookups #tables',take('realloc'))
 page('模型身份','用于复算的参数与汇总矩阵','用于验证统计和恢复定点参数。','文件 Bytes SHA256','name #size sha',take('artifacts'),1)
 cc.save()
 with ZipFile(cc.F)as h:
  assert h.testzip()is None
  for f in h.namelist():
   if f.endswith('.xml'):ET.fromstring(h.read(f))
  for j,n in enumerate(sizes,1):
   x=ET.fromstring(h.read(f'xl/worksheets/sheet{j}.xml'));rr=x.findall('.//{*}row')[3:];assert len(rr)==n
   if j==1:
    for r,src in zip(rr,take('final_summary')):assert abs(float(r.findall('{*}c')[6].find('{*}v').text)*100-float(src['fee']))<1.e-8
if __name__=='__main__':build()
