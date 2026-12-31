from dataset import *
import shutil,re
d=P(os.environ['S']);f=d/'atg_tq15';v=d/'results/atg_tq15'
for name in 'inputs inputs_q wide_inputs orbit_inputs ingest residuals paired signs frozen'.split():shutil.copy(data/(name+'.csv'),v)
for name in 'summary qmean q balance j ideal dual policies gram plane integer integer_mean regret_mean r8 rmean flip flip_mean cap_mean samples work budget verification'.split():shutil.copy(out/(name+'.csv'),v)
write('catalog',[dict(anchor='Current 6d0082bf',cfg=cfg,frames=frames,scope=r,points=N,status='offline only, no new bitstream PSNR BD-rate or timing',table=t)for cfg,frames,r,N,t in [('LB_HIGH',3,'Q same-state prices',6,'q.csv'),('LB_HIGH',3,'W same-word actions on Q subset',4,'ideal.csv'),('LB_HIGH',1,'J first picture only, full 3-frame denominator',4,'j.csv'),('LB_HIGH',32,'L old signal projections',21,'summary.csv'),('RA_HIGH',33,'L old signal projections',5,'summary.csv')]],v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq15/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(d/'README.md','- 2026-12-22 · [TQ14','- 2026-12-22 · [TQ15 同一后继状态下的近价联合表示](atg_tq15/README.md) · [选择费、互补性与原符号代价](results/atg_tq15/README.md)')
add(d/'results/README.md','- [TQ14','- [TQ15 旧入口价格、付费双中心与符号共享](atg_tq15/README.md)')
add(d/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ14','''## 2026-12-22 · TQ15　同一后继状态下的近价联合表示

[理论、算法与交接](atg_tq15/README.md) · [逐点和证据](results/atg_tq15/README.md)。同一 DQ 出口并限价差 0.25 位，原候选六点局部等效节省 0.007018%。26 个旧长窗中 G8 固定双中心扣费后为 0.005508%，比同信息单中心多 0.002227 个百分点，旧最终误差复核为 −0.008295%。R8 固定原旁路符号为 0.000796%，允许原符号重选的局部增量上界为 0.000840%。用 Lean 核验 55 条命题，离线复算 41 张表。继续保留 Current。仅处理已存数值，未运行实际编解码、码流重放或整机计时。''')
add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ14','''## 2026-12-22 · TQ15　同一后继状态下的近价与互补读出

[范围与来源](results/atg_tq15/catalog.csv) · [原价差](results/atg_tq15/q.csv) · [误差复核](results/atg_tq15/summary.csv)。重训练 Current，复用 LB_HIGH 六个三帧点及其中四点的存档动作、21 个 LB_HIGH 32 帧与五个 RA_HIGH 33 帧窗口。仅数值投影与边界核验，无新增原生码率、分量 PSNR、Y/U/V 或 6∶1∶1 BD-rate、实测时间及补点。''')
for p in [*f.glob('*.md'),*v.glob('*.md')]:
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' not in link:assert (p.parent/link).is_file(),link
print('checked',len(list(f.iterdir())),len(list(v.iterdir())))
