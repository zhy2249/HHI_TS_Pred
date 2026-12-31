from core import *
import shutil
where=P(os.environ['S']);f=where/'atg_tq17';v=where/'results/atg_tq17'
for nm in ['origin','inputs','inputs_q']:shutil.copy(data/(nm+'.csv'),v)
for nm in 'report public_mean titles statistics census_mean points_mean ablation_mean decompose_mean bounds_mean qbound placements limit sensitivity_mean splice_mean gate_mean witness resources checks'.split():shutil.copy(out/(nm+'.csv'),v)
shutil.copy(root/'kernel.csv',v)
a=[dict(anchor='Current 6d0082bf',cfg=c+'_HIGH',frames=n,part=g,points=len([i for i in ids(g)if rows[i]['cfg']==c]),status='frozen historical arrays, offline numeric proxy, no new BD-rate or codec time',table='report.csv')for g in ['learn','select','eval']for c,n in [('LB',32),('RA',33)]]
a.append(dict(anchor='Current 6d0082bf',cfg='LB_HIGH',frames=3,part='archived Q',points=6,status='fixed original transform, measured historical prices, no new coding',table='qbound.csv'))
write('catalog',a,v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq17/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(where/'README.md','- 2026-12-22 · [TQ16','- 2026-12-22 · [TQ17 量化路径隐式传递变换基选择](atg_tq17/README.md) · [历史样本、联合读出与开销](results/atg_tq17/README.md)')
add(where/'results/README.md','- [TQ16','- [TQ17 原编号、单 TU 隐式传递与变换基选择](atg_tq17/README.md)')
add(where/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ16','''## 2026-12-22 · TQ17　量化路径隐式传递变换基选择

[研究与交接](atg_tq17/README.md) · [逐点及依据](results/atg_tq17/README.md)。以三周期幅值奇偶标签和 DQ 终态在 TU 内恢复两位核心地址。9 个留出窗口中，D0 的主估计节省 0.20337%，旧最终误差复核 0.11750%。D0 相对同密度条件换基的 Cg 节省 0.15001 个百分点。26 窗等权 D0 为 0.16910%。换价、真实旧入口和筛选样本体现较大不确定性。一次前驱替换在 9 窗为 0.17620%。保留原重训练 Current，暂不认定达到 0.20% 与 2% 整机开销。57 条 Lean 命题与 44 张数值复算表。未运行视频编解码、重放或服务器作业。''')
add(where/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ16','''## 2026-12-22 · TQ17　单个 TU 内的变换基隐式选择

[范围](results/atg_tq17/catalog.csv) · [逐点](results/atg_tq17/report.csv) · [旧价](results/atg_tq17/qbound.csv)。重训练 Current，六个 LB_HIGH 三帧旧窗口，21 个 LB_HIGH 32 帧及 5 个 RA_HIGH 33 帧历史窗口。I 帧分组为既有窗口内的诊断。无独立 AI 点，无新增原生码量、分量 PSNR、Y/U/V 或 6∶1∶1 BD-rate、整机时间或补点。''')
for p in [*f.glob('*.md'),*v.glob('*.md')]:
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://' not in link:assert (p.parent/link).is_file(),link
print('verified',len(list(f.iterdir())),len(list(v.iterdir())))
