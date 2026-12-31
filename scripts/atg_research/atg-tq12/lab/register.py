from base import *
import shutil,re
d=P(os.environ['S']);f=d/'atg_tq12';v=d/'results/atg_tq12'
for name in 'inputs inputs_q costs active signs aligned ledger'.split():shutil.copy(data/(name+'.csv'),v)
shutil.copy(data/'cohort.csv',v/'series.csv')
for name in 'test summary frames trace certified consistency fair stability deadline budget stress repair exposure options limits signbudget long long_summary perbit horizon linked cohort'.split():shutil.copy(out/(name+'.csv'),v)
write('catalog',[dict(anchor='Current 6d0082bf',cfg=cfg,frames=frames,scope=r,points=N,unit='offline numeric, no new bitstream PSNR BD-rate or timing',table=t)for cfg,frames,r,N,t in [('LB_HIGH',3,'priced endpoints and constrained trajectories',6,'test.csv'),('LB_HIGH',32,'positions and raw labels',21,'long.csv'),('RA_HIGH',33,'positions and raw labels',5,'long.csv'),('LB_HIGH',32,'overlapping regular group count only',40,'cohort.csv')]],v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq12/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(d/'README.md','- 2026-12-22 · [TQ11','- 2026-12-22 · [TQ12 固定概率下的跨变换块符号隐式传递](atg_tq12/README.md) · [候选实价与长窗位置](results/atg_tq12/README.md)')
add(d/'results/README.md','- [TQ11','- [TQ12 固定概率的量化选择与符号恢复](atg_tq12/README.md)')
add(d/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ11','''## 2026-12-22 · TQ12　固定概率下的跨变换块符号隐式传递

[分析与交接](atg_tq12/README.md) · [数值记录](results/atg_tq12/README.md)。仅分析旧量化字、旧分数位和失真，未训练或修改概率，未运行编解码或重放。六个 LB 三帧点扣除同池搜索后，B12、P4、D12 分别节省 0.19611%、0.20432%、0.21097% 局部等效码率。B12 有 0.18759 个百分点来自首帧，4591 次符号读出逐项核对一致。D12 每启用帧另预留一次纠错地址时为 0.19669%。完成 83 项 Lean 命题核验。长窗只作覆盖、旁路及价格敏感性分析。独立实际 0.20% BD-rate 和 2% 复杂度目标未证实。''')
add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ11','''## 2026-12-22 · TQ12　固定概率的变换系数表示与恢复

[目录](results/atg_tq12/catalog.csv) · [六点入口](results/atg_tq12/inputs_q.csv) · [离线逐点](results/atg_tq12/test.csv) · [长窗](results/atg_tq12/long.csv)。原始重训练 Current，LB_HIGH 六个三帧点的存档候选，21 个 LB_HIGH 32 帧与五个 RA_HIGH 33 帧的旧系数记录，另有与之重叠的 40 个 LB 常规段记录。无新增实际码流、分量 PSNR、分量与 6∶1∶1 BD-rate、计时或补点。''')
for file in [*f.glob('*.md'),*v.glob('*.md')]:
 for ref in re.findall(r'\]\(([^)]+)\)',file.read_text()):
  if '://'not in ref:assert (file.parent/ref).exists(),(ref,file)
print('links checked',len(list(f.iterdir())),len(list(v.iterdir())))
