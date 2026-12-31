from dataset import *
import shutil,re
d=P(os.environ['S']);f=d/'atg_tq13';v=d/'results/atg_tq13'
for name in 'inputs inputs_q costs wide_inputs orbit_inputs'.split():shutil.copy(data/(name+'.csv'),v)
for name in 'main raw check_w shortcuts example cross exhaustive selector mapping entrance compare scores0 scores1 small_mean reprice stepmean celllimit reach resource cost checks'.split():shutil.copy(out/(name+'.csv'),v)
write('price_points',[t for t in read(out/'grade.csv')if t['price']=='old'and t['branch']=='free'and t['name'] in ('T32','S4','free')],v)
write('delayed',[t for t in read(out/'small.csv')if t['mode']=='hold'and t['tag']in ('none','T','prev3','tri')],v)
write('catalog',[dict(anchor='Current 6d0082bf',cfg=cfg,frames=frames,scope=r,points=N,status='offline, no new bitstream PSNR BD-rate or timing',table=t)for cfg,frames,r,N,t in [('LB_HIGH',3,'Q archived candidate paths',6,'entrance.csv'),('LB_HIGH',3,'W matched scale candidates, prefilter',4,'raw.csv'),('LB_HIGH','1 of 3','J seven reconstructions, common price',4,'selector.csv'),('LB_HIGH',32,'L projections',21,'price_points.csv'),('RA_HIGH',33,'L projections',5,'price_points.csv')]],v)
def add(p,k,t):
 s=p.read_text()
 if 'atg_tq13/'in s:return
 i=s.index(k);p.write_text(s[:i]+t+'\n\n'+s[i:])
add(d/'README.md','- 2026-12-22 · [TQ12','- 2026-12-22 · [TQ13 单 TU 内隐式传递与 DQ 重建集合](atg_tq13/README.md) · [旧候选定价与核查](results/atg_tq13/README.md)')
add(d/'results/README.md','- [TQ12','- [TQ13 单 TU 路径状态、格点选择与候选费用](atg_tq13/README.md)')
add(d/'TS_Predictor_Experiment_Log.md','## 2026-12-22 · TQ12','''## 2026-12-22 · TQ13　单个 TU 内的 DQ 转移与重建集合

[报告和交接](atg_tq13/README.md) · [逐点与范围](results/atg_tq13/README.md)。仅数学分析。T32 在 TU 内累积幅值次低位，联合决定是否提供新格点和倍率。四个 LB 三帧点按旧滤波前价格扣除原中心搜索与分支位后，局部等效节省 0.10342%，原四态 S4 为 0.09754%。普通 DCT 长窗代理与固定支撑检查均有退化。免信令的相邻转移规则在按片名留一的 LB 21 窗局部投影节省 0.00473%。82 条 Lean 命题和 390625 种规则枚举通过核验。没有修改概率或 HHI，未运行编解码、重放、整机时间测试。保留 Current。''')
add(d/'TS_Predictor_Results_Ledger.md','## 2026-12-22 · TQ12','''## 2026-12-22 · TQ13　单 TU 内隐式传递与 DQ 重建集合

[目录](results/atg_tq13/catalog.csv) · [W 价格](results/atg_tq13/raw.csv) · [J 选择器](results/atg_tq13/selector.csv) · [代理逐点](results/atg_tq13/price_points.csv)。重训练 Current，沿用六个 LB_HIGH 三帧点，其中四点有滤波前候选及首帧配对价格。另有 LB_HIGH 21 个 32 帧、RA_HIGH 五个 33 帧旧窗口。仅使用历史数值，无新增码流、分量 PSNR、分量及 6∶1∶1 BD-rate、时间或补点。''')
for path in [*f.glob('*.md'),*v.glob('*.md')]:
 for ref in re.findall(r'\]\(([^)]+)\)',path.read_text()):
  if '://'not in ref:assert (path.parent/ref).exists(),ref
print('links checked',len(list(f.iterdir())),len(list(v.iterdir())))
