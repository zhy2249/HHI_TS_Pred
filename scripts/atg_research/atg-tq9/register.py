from pathlib import Path as P
import csv,os,re,shutil
root=P(__file__).resolve().parent
u=P(os.environ['U'])/'docs/experiments';docs=u/'atg_tq9';dest=u/'results/atg_tq9';dest.mkdir(exist_ok=True)
for k in 'points summary ops effects graphs stress wide slope_inputs risk matched signed rivals dual scale p8 free gscore robust model ceiling'.split():
 shutil.copy(root/'tables'/(k+'.csv'),dest)
shutil.copy(root/'data/sources.csv',dest)
with (dest/'catalog.csv').open('w')as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['model','base','config','count','frames','scope','details','state'])
 for cfg,n,frames,part,k in [('LB_HIGH',6,3,'Q','points.csv'),('LB_HIGH',21,32,'L','points.csv'),('RA_HIGH',5,33,'L','points.csv'),('LB_HIGH',21,32,'L both projections','wide.csv'),('RA_HIGH',5,33,'L both projections','wide.csv'),('LB_HIGH',6,3,'Q historical host alternatives','p8.csv')]:
  w.writerow(['P8'if k=='p8.csv'else 'A B G', 'Current 6d0082bf',cfg,n,frames,part,k,'offline only'])
def ins(path,key,txt):
 s=path.read_text()
 if 'atg_tq9/' in s:return
 a=s.index(key);path.write_text(s[:a]+txt+'\n\n'+s[a:])
ins(u/'README.md','- 2026-12-21 · [TQ8','- 2026-12-21 · [TQ9 依赖量化的候选、状态与重建集合](atg_tq9/README.md) · [数学验证及逐点结果](results/atg_tq9/README.md)')
ins(u/'results/README.md','- [TQ8','- [TQ9 依赖量化的离线证据与原入口候选](atg_tq9/README.md)')
ins(u/'TS_Predictor_Experiment_Log.md','## 2026-12-21 · TQ8','''## 2026-12-21 · TQ9　依赖量化重构

[理论、算法与交接](atg_tq9/README.md) · [历史数据核对](results/atg_tq9/README.md)。枚举四状态转移，构造末端读出、候选门限和整数重建规则。B 的六窗前向代理受搜索输入差异影响，扩大覆盖后八个 LB 复核点固定支撑重选为 −0.08819% 等效节省。G2 为 +0.00449%。旧格点上的 P8 局部复核为 +0.20753%，其中首帧贡献 +0.19991 个百分点，未证实跨帧收益或 2% 复杂度。完成 58 条 Lean 命题及独立枚举。保留 Current，不启动编解码。''')
ins(u/'TS_Predictor_Results_Ledger.md','## 2026-12-21 · TQ8','''## 2026-12-21 · TQ9　四状态 DQ、整数格点与旧入口价格

[分析目录](results/atg_tq9/catalog.csv) · [逐点信息](results/atg_tq9/points.csv) · [原候选局部代价](results/atg_tq9/p8.csv) · [数据指纹](results/atg_tq9/sources.csv)。重训练 Current 已有数值记录，LB_HIGH 三帧六点、32 帧二十一点，RA_HIGH 33 帧五点。旧候选仅对应三帧六点，普通变换及宽覆盖样本嵌套。无新原生结果、分量与 6∶1∶1 BD-rate 或耗时，无补点。''')
for p in [*dest.glob('*.md'),*docs.glob('*.md')]:
 for name in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if '://'not in name:assert (p.parent/name.split('#')[0]).exists(),(p,name)
print(len(list(docs.iterdir())),len(list(dest.iterdir())))
