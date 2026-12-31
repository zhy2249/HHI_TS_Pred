from init import *
import shutil,re
d=P(os.environ['S']);f=d/'atg_tq11';v=d/'results/atg_tq11'
for name in 'cases alignment history'.split():shutil.copy(data/(name+'.csv'),v)
for name in 'window comparison summary points breakdown cross ablation contrast_axes visible coverage enum packets mass model checks budget cost kernels kernel'.split():shutil.copy(out/(name+'.csv'),v)
write('catalog',[dict(anchor='Current 6d0082bf',configuration='LB_HIGH',frames=32,case=r,n=N,metric='nominal, no new bitstream or YUV',table=t)for r,N,t in [('R0 R2 R4 R6 R8',40,'points.csv'),('cross by title',28,'cross.csv'),('K-H ranked support',40,'enum.csv'),('R2 R4 R6 numeric core',28,'kernel.csv'),('common archived projection',21,'alignment.csv')]],v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq11/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(d/'README.md','- 2026-12-22 · [TQ10','- 2026-12-22 · [TQ11 稀疏支撑与联合幅值表示](atg_tq11/README.md) · [历史轨迹和互换核验](results/atg_tq11/README.md)')
add(d/'results/README.md','- [TQ10','- [TQ11 条件费用、联合符号及互换训练](atg_tq11/README.md)')
add(d/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ10','''## 2026-12-22 · TQ11　稀疏系数支撑与幅值联合表示

[报告与交接](atg_tq11/README.md) · [逐点口径](results/atg_tq11/README.md)。在相同旧字上核验两轴同步、七类头部与幅值延续，形式化核验 89 条命题。假设每窗付 24 bit，R4 的主 28 点名义节省 0.24858%，其中留出八点为 0.21755%。整片互换的 R4 为 0.18928%，R6 为 0.20546%。固定条件价格时分组本身不节码。表查找计时仅为独立数值核，不代表整机开销。没有实际编解码或码流重写。''')
add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ10','''## 2026-12-22 · TQ11　支撑集合、幅值层及逻辑符号

[目录](results/atg_tq11/catalog.csv) · [旧流身份](results/atg_tq11/cases.csv) · [分析点](results/atg_tq11/window.csv) · [互换](results/atg_tq11/cross.csv)。原始重训练 Current，LB_HIGH 32 帧，七片 28 点与三个异位片段 12 点。仅历史系数和概率记录分析，另有独立整数查表微基准。无新增实际码流、分量 PSNR、分量与 6∶1∶1 BD-rate 或整机计时，无补点。''')
for path in [*f.glob('*.md'),*v.glob('*.md')]:
 for ref in re.findall(r'\]\(([^)]+)\)',path.read_text()):
  if '://'not in ref:assert (path.parent/ref).exists(),ref
print('links checked',len(list(f.iterdir())),len(list(v.iterdir())))
