from results import *
import cells
from cells import sheet,impact,pct
from pathlib import Path
import zipfile,shutil
pub=root/'release';dst=pub/'csv';dst.mkdir(exist_ok=True)
P=d/'atg_e10_mixed';Z=R/'fd1'
def label(v):return "0.0000%" if v!="" and float(v)==0 else f'{float(v):+.4f}%'.replace('-','−')if v!=''else'—'
def ratio(v):return f'{float(v):.2f}%' if v!=''else '—'
def md(h,a):
 assert all(len(x)==len(h)for x in a)
 return '\n'.join('| '+' | '.join(map(str,row))+' |'for row in [h,['---']+['---:']*(len(h)-1),*a])
def key(v):return (v,5)
def main():
 check=read('check');identity=read('identity');verified=read('decode');p0=read('points')
 assert len(verified)==96 and sum(int(v['md5'])for v in verified)==3120
 assert len({(q['group'],q['scope'],q['case'])for q in verified})==96
 ed=db(verified,'group','scope','case')
 for r in identity:
  v=ed[r['group'],'ALL',r['case']];s=ed[r['group'],'SIX',r['case']]
  assert v['stream']==r['sha256']==r['join20']==r['join7']and s['stream']==r['join9']==r['six']
  assert v['recon']==s['recon']==v['anchor']==s['anchor']==r['original_recon']
  for x in [v,s]:
   assert int(x['status'])==0 and x['md5']==r['frames'] and sha(root/'work'/r['group']/r['case']/(x['scope']+'_decode.log'))==x['log']
 slots=[{int(t['slots'].split()[i]) for t in identity if t['group']=='2'}-{-1}for i in range(6)]
 assert slots==[{5},{10},{11},{12},{13},{17}]
 main=read('main');matrix=read('matrix');tab=db(matrix,'group','cfg','target');ma=docs('ma1/families')
 assert all(float(r[k])==0 for r in main for k in ('delta','check20','check9'))
 assert all(r['parent']==r['reassembled']for r in main)
 assert len(ma)==120
 measures=read('work')
 for row in ma:
  act=[q for q in measures if all(q[k]==row[k]for k in ('group','family','cfg'))]
  assert len(act)==8 and all(t['tables']==row['eligible_tables']for t in act)
  mapping=(meta/(row['group']+'_families.txt')).read_text().split()
  assert int(row['table_B'])==sum(32 if row['group']=='2' or row['group']=='3' and j<292 else 64 for j,n in enumerate(mapping) if n==row['family'])
 rowsx=[]
 for n in [*mask,'SIX','ALL']:
  a=dict(id=n,task=task[n])
  for g in '123':
   for c in cfgs:
    v=tab[g,c,n];a['G'+g+'_'+c]=v['bd'];a['G'+g+'_'+c+'_time']=v['dec_pct']
  rowsx.append(a)
 write(tables/'across.csv',rowsx)
 names={v['family']:v['syntax']for v in ma}
 membership=[]
 for g in '123':
  z=(meta/(g+'_families.txt')).read_text().split()
  for j,f in enumerate(z):
   part=next(n for n,v in mask.items()if v&(1<<int(f)))
   membership.append(dict(group=g,model=gt(g),table_index=j,family=f,syntax=names[f],part=part,weight_bits=4 if g=='2'or g=='3'and j<292 else 8))
  for n in mask:
   tt=[x for x in membership if x['group']==g and x['part']==n]
   assert len(tt)==int(tab[g,'LB',n]['tables'])
   weights=sum(v['weight_bits']*8 for v in tt)
   assert weights==sum(int(r['table_B']) for r in ma if r['group']==g and r['cfg']=='LB' and mask[n]>>int(r['family'])&1)
 write(tables/'membership.csv',membership)
 executable=[]
 for g in '123':
  for i,t in enumerate(['ALL','N1','N2','N3','N4','N5','N6','SIX']):
   r=next(q for q in docs('er1/overview')if q['method']==moth(g)+rate_id[t])
   assert r['profile']==f'{g}/0/{i}'
   executable.append(dict(tag=mark(g,t),model=gt(g),scope=task[t],JVET_BJUT_ATG_E10=g,JVET_BJUT_ER_REFERENCE=0,JVET_BJUT_ER_SCOPE=i,SPS=r['key'],code=r['method']))
 write(tables/'modes.csv',executable)
 tt=read('curves');assert len(tt)==468
 print('verified registrations',len(ma),len(membership),len(executable))
 cells.F=pub/'M1-FD1.xlsx'
 sheet('重组验收','M1 原三组　/　等价拆解核验','每组 16 个原始短窗点。六项覆盖九个语法族。只有加回 Q 里的其余十一族才恢复完整 M1。各版 BD 对重训练 Current，差值列按重组流直接对原版计算。',['组','算法','配置','原完整 BD','六项合开','Q 单开','六项加 Q','完整重组 BD','重组对原版','20 族重组差','9 族对六项','全表','六项表','Q 表','原版解码','六项解码'],[[key('G'+r['group']),r['model'],r['cfg'],*[impact(r[q])for q in ('parent','six','Q','add_Q','reassembled','delta','check20','check9')],*[int(check[int(r['group'])-1][j])for j in ('tables','six_tables','Q_tables')],pct(r['decode']),pct(r['six_dec'])]for r in main],[10,20,12,15,15,13,15,17,16,15,15,10,11,10,14,14],2,33)
 sheet('三组单开横比','冻结权值，按语法目标独立启用','LB 和 RA 各为 BQMall 与 Johnny 两片等权 6∶1∶1 BD-rate，负值代表节码。Q 是其余十一族。ALL 含全部有效语法族。',['编号','范围','G1 LB','G1 RA','G2 LB','G2 RA','G3 LB','G3 RA'],[[key(r['id']),r['task'],*[impact(r['G'+g+'_'+c])for g in '123'for c in cfgs]]for r in rowsx],[13,29,16,16,16,16,16,16],2)
 sheet('独立与条件收益','六项与 Q 分开评价','“完整最后加”按 ALL 对删除该项的剩余版本，“六项最后加”按 SIX 对余下五项。计时复用 ER1-R0 的原版通用程序，同次拆解不重新计时。横线为不适用或未测。',['编号','组','配置','含义','语法族','可用表数','独立 BD','完整最后加','完整删项','六项最后加','六项删项','解码比','最大查表','摊到全部常规位','状态适用位'],[[key(r['id']),r['model'],r['cfg'],r['meaning'],r['families'],int(r['tables']),*[impact(r[k])for k in ('bd','add_full','drop_full','add_six','drop_six','dec_pct')],int(r['peak']),round(float(r['reads_any']),5),int(r['applied'])]for r in matrix],[14,18,9,23,31,12,14,16,15,16,14,14,11,18,16],1,35)
 sheet('语法20族','按原 MA1 编号核对冻结单开和逐项关闭','每个开关的逐点信令、码量和全文件摘要已复现。这里给出既有 MA1 直接四点比较。单开对 Current，去一对 A8。无表的范围只有新增信令等固定代价。',['组','配置','族号','语法','归属','单开','删项','单开 BD','删项损失','表数','权值 B','单开解码'],[[key('G'+r['group']),r['cfg'],int(r['family']),r['syntax'],next(t for t,v in mask.items()if v&(1<<int(r['family']))),r['only'],r['without'],impact(r['solo_bd_611_pct']),pct(r['loss_bd_611_pct']),int(r['eligible_tables']),int(r['table_B']),pct(r['solo_cpu_pct'])]for r in ma],[10,11,10,27,12,14,14,14,14,11,13,15],1)
 sheet('表归属','原 791 张表逐张归属','按原始模型表号登记。三套模型之间不混权值，单个表只属于一个语法族。编号从 0 开始，直接读取原元数据。',['组','算法','表号','语法族','语法','归属','权值位宽'],[[key('G'+r['group']),r['model'],r['table_index'],r['family'],r['syntax'],r['part'],r['weight_bits']]for r in membership],[13,22,13,13,34,14,16],1,23)
 sheet('可运行模式','已有 ER1 工程的原表模式','仅在 ER1-R1-source.zip 的 TypeDef.h 里选择。必须将 ER_REFERENCE 设成 0，原包默认值可能是 2。这里不列仅用于离线计费的 Q 或复合删项。',['编号','模型','范围','ATG_E10','ER_REFERENCE','ER_SCOPE','SPS','历史运行名'],[[key(r['tag']),r['model'],r['scope'],r['JVET_BJUT_ATG_E10'],0,r['JVET_BJUT_ER_SCOPE'],r['SPS'],r['code']]for r in executable],[14,20,27,15,20,16,15,24],1)
 sheet('逐点证明','48 个输入的原始码流与重组码流','三条全覆盖路径的实际整流 SHA-256 一致。另核对九族与六项合开。W1 反馈槽列用 -1 表示当点未触发。完整摘要在右侧。',['组','测试点','帧','常规位','有效位','校准更新','槽对应族','20族','七块','九族','完整码流 SHA-256','重建 SHA-256'],[[key('G'+r['group']),r['case'],*[int(r[k])for k in ('frames','regular','applied','feedback')],r['slots'],'一致','一致','一致',r['sha256'],r['original_recon']]for r in identity],[10,32,9,15,15,14,22,10,10,10,73,73],2)
 sheet('独立解码','96 条完整重组及六项重组的独立解码','每条码流均以已冻结的 R0 解码器解码。完整 10 位 YUV 与 Current 对比，并逐帧核对 MD5。未保存原始重建。',['组','范围','片段','QP','帧数','解码状态','重建','重建 SHA-256','码流 SHA-256'],[[key('G'+r['group']),r['scope'],r['case'],int(r['qp']),int(r['md5']),int(r['status']),'一致',r['recon'],r['stream']]for r in verified],[10,12,34,10,12,15,14,72,72],2)
 sheet('直接比较','逐配置的直接四点比较','ALL 为原完整模型，JOIN7 和 JOIN20 分别为七块与二十族新重组，JOIN9 对 SIX 验证九族合开。no 是从完整关闭，less 是从六项关闭。',['组','配置','候选','参考','加权 BD','Y','U','V','BQMall','Johnny','胜点','比较口径'],[[key('G'+r['group']),r['cfg'],r['trial'],r['reference'],*[impact(r[k])for k in (fields[-1],*fields[:3],'BQMall','Johnny')],int(r['wins']),r['question']]for r in read('direct')],[10,11,16,16,15,15,15,15,15,15,11,25],2)
 sheet('四点数据','对照与复算点','配套 CSV 保留全部有效数字。Q 与复合关断按已有或等长信令计费，未分配新原生身份。所有路径共用相同重建和 PSNR。',['组','配置','片名','QP','起点','帧数','版本','计费 bit','Current bit','信令 bit','kbit/s','Y','U','V','状态'],[[key('G'+r['group']),r['cfg'],r['seq'],*[int(r[k])for k in ['qp','start','frames']],r['name'],*[int(r[k])for k in ['bits','ref_bits','header']],*[round(float(r[k]),6)for k in ['kbps','y','u','v']],r['status']]for r in p0],[10,11,18,9,10,10,15,16,16,12,15,14,14,14,24],1)
 cells.save()
 rx=md(['原版','配置','完整原版','六项合开','Q 单开','补回 Q 的增量','七块重组','对原版'],[[r['model'],r['cfg'],*[label(r[k])for k in ('parent','six','Q','add_Q','reassembled','delta')]]for r in main])
 ry=md(['任务','范围','组一 LB','组一 RA','组二 LB','组二 RA','组三 LB','组三 RA'],[[r['id'],r['task'],*[label(r['G'+g+'_'+c])for g in '123'for c in cfgs]] for r in rowsx[:7]])
 rz=md(['组','总表','N1','N2','N3','N4','N5','N6','六项','Q'],[[gt(g),tab[g,'LB','ALL']['tables'],*[tab[g,'LB',k]['tables']for k in ['N1','N2','N3','N4','N5','N6','SIX','Q']]]for g in '123'])
 document=f'''# M1-FD1　三组原始查表模型的冻结拆解核验

**结论。** VRM-L-M1、W1、J3-Add-M1 在所测 48 个组与输入组合上均可按语法拆开再重组。逐表保留原地址、原权值与缩放，按合法顺序合并评分，重放的完整码流逐字节等于各自的 M1 父版。仅开 N1～N6 不能恢复完整版本，必须保留其余 11 个语法族 Q。

## 各组按相同范围直接比较

{rx}

负值为节码，除增量与对原版两列外均对重训练 Current。Q 的增量用完整模型直接对六项合开。6∶1∶1 先按片计算再等权平均。原组 3 的 Q 在 LB 上还能节省约 0.411%，保留六项以外的技术有实际价值。

## 单开贡献

{ry}

组一在所测两配置中更依赖划分、跳过和合并。组二在末位置和系数幅值上具备独立价值。组三的划分和合并贡献较强。各行之间不直接加和，不混用三种模型的概率、反馈或训练权值。上述单开均保留原组共同采集和状态，不能据此判断裁剪后的最低复杂度。

## 表的归属与复核口径

{rz}

1. 父版取三组混合微调交付包，SHA-256 为 `39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71`。原 M1 的 151、286、354 张表各自按原始语法族分配。每张表只分到一处。组一对族 12、14、16、18 无评分表，组三对族 12 无评分表。未触发不等于信息没有预测价值。
2. N1 为 0、1，N2 为 2，N3 为 9，N4 为 10，N5 为 13，N6 为 3、4、5。Q 包括 6、7、8、11、12、14、15、16、17、18、19。七块构成无重叠的完整划分。以 G1-N1 等组内编号区别于后续独立重训的 N1-全01 等模式。
3. 输入取既有 MA1 原始 CMT 表地址轨迹与 ST2 的 Current 符号流。逐事件核对 Context、真值与概率行。分别从整模型、20 族独立权值数组、七块独立权值数组重新计算分数。各组 11,361,799 个常规位，累计 34,085,397 次对照，未出现分数或概率行差异。每个子流重新初始化。只在所属块上更新反馈，与整模型比较校准状态。
4. W1 六个反馈槽在本窗口对应语法族 5、10、11、12、13、17。累计 4,365,185 次反馈状态更新核对一致。共用历史和原始上下文仍按原规则推进。没有将状态分拆到各自只看局部历史的独立编码器，也没有将不同语法族的输出比特串直接拼接。
5. 逐帧重新执行完整整数算术编码及逆解，核对终止、对齐、转义和 SPS。每组在 16 个输入上同时比对原始 Current、M1、MA1 冻结的 48 个开关及 ER1 R0 的 8 个范围，分别复现 2,304 条 MA1、384 条 R0 既有记录。此处包含别名和重复范围。完整重组与六项合开分别用普通解码器重新解码 48 条，共 3,120 帧，逐帧 MD5 及整条 10 位重建 YUV 摘要均与 Current 相符。
6. BQMall 与 Johnny，QP 22、27、32、37。LB_HIGH 两片从 64 起各 32 帧。RA_HIGH 分别从 256 和 64 起各 33 帧，帧内周期 64 和 32。Johnny 的 RA 为补充范围。各配置两片等权。未使用全帧、未重训、未重新搜索或优化子技术。
7. 完整模型与六项的表内解码时间沿用同窗口 ER1 R0 记录，20 族细分沿用 MA1。仅有离线组合的 Q 及补集不虚构运行时间或可选宏。删项对照按父版相同字节长度的标识计费。此处验证的是冻结评分和组合的等价性。未独立重写特征生成器、剪除共用采集或证明所有未测输入均等价。

## 版本恢复

原有 ER1-R1-source.zip 支持三组六项开关与完整模型。使用各自源码副本，在 `source/Lib/CommonLib/TypeDef.h` 中以 `JVET_BJUT_ATG_E10` 选择 1、2、3，把 `JVET_BJUT_ER_REFERENCE` 设为 **0** 选择原权值，再设 `JVET_BJUT_ER_SCOPE`。0 为完整组，1～6 对应 N1～N6，7 为六项合开。包名中的 R1 不代表默认就是原权值。未给 Q 或补集分配新原生标识。20 族开关另见 MA1 原有工程。
'''
 put(pub/'M1-FD1.md',document)
 print('done',len(p0))
if __name__=='__main__':main()

