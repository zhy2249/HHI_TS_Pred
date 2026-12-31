from dataset import *
import shutil,re
d=P(os.environ['S']);f=d/'atg_tq14';v=d/'results/atg_tq14'
for name in 'inputs inputs_q costs wide_inputs ingest residuals paired'.split():shutil.copy(data/(name+'.csv'),v)
for name in 'priced qsum front pricefee anchor pairs after markers allowance suffixmean mainPoints scale illustration margin_mean ringmean actual cross project_mean work check'.split():shutil.copy(out/(name+'.csv'),v)
write('primary',[r for r in read(out/'mean.csv')if r['tag']in ('R','J','N','Rscalar','Jscalar')and r['split']in ('Q6','Q2','Q4','LB8','LB21','RA5','L26')],v)
write('rescore',[r for r in read(out/'project.csv')if r['path']=='actual' and r['width']=='4'],v)
write('catalog',[dict(anchor='Current 6d0082bf',cfg=cfg,frames=frames,scope=r,points=N,status='offline, no new bitstream PSNR BD-rate or timing',table=t)for cfg,frames,r,N,t in [('LB_HIGH',3,'Q old paths',6,'priced.csv'),('LB_HIGH',3,'W scale check on Q subset',4,'anchor.csv'),('LB_HIGH',3,'Q four-position shape and support',6,'mainPoints.csv'),('LB_HIGH',32,'L projections',21,'rescore.csv'),('RA_HIGH',33,'L projections',5,'rescore.csv')]],v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq14/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(d/'README.md','- 2026-12-22 · [TQ13','- 2026-12-22 · [TQ14 同一后继状态下的联合支撑量化](atg_tq14/README.md) · [旧池估价与新表示](results/atg_tq14/README.md)')
add(d/'results/README.md','- [TQ13','- [TQ14 旧候选、支撑联合选择和价格界](atg_tq14/README.md)')
add(d/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ13','''## 2026-12-22 · TQ14　同一后继状态下的联合支撑量化

[理论、实现边界与交接](atg_tq14/README.md) · [证据索引](results/atg_tq14/README.md)。旧候选六点同 DQ 出口、同一系数组内的局部等效节省为 0.06816%，固定非零数后 0.02029%。新的 P4-J 在前向代理上为 0.17631%，重新选字只占 0.00228 个百分点。固定存档出口后 L 普通 DCT 子集的最终投影为 −0.01879%，保守 P4-R 为 0.00166%。核验 102 条 Lean 命题及 96472 条穷举向量。无新跨 TU 依赖，未运行 HHI、码流回放或计时。继续保留 Current。''')
add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ13','''## 2026-12-22 · TQ14　同出口的支撑与幅值联合选择

[目录](results/atg_tq14/catalog.csv) · [旧价格](results/atg_tq14/priced.csv) · [新表示](results/atg_tq14/mainPoints.csv) · [误差投影](results/atg_tq14/rescore.csv)。原始重训练 Current，复用 LB_HIGH 六个三帧点及其中四点尺度记录、LB_HIGH 21 个 32 帧与 RA_HIGH 五个 33 帧历史窗口。仅数学与旧数据核验，无新增实际码流、分量 PSNR、分量及 6∶1∶1 BD-rate、时间或补点。''')
for p in [*f.glob('*.md'),*v.glob('*.md')]:
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' not in link:assert (p.parent/link).is_file(),link
print('checked',len(list(f.iterdir())),len(list(v.iterdir())))
