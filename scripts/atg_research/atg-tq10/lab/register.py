from core import *
import shutil,re
base=P(os.environ['S']);study=base/'atg_tq10';dest=base/'results/atg_tq10'
def add(p,ref,s):
 t=p.read_text()
 if 'atg_tq10/'in t:return
 i=t.index(ref);p.write_text(t[:i]+s+'\n\n'+t[i:])
def register():
 for v in 'summary points exitfit matched pooled path pathmeans risk hindsight limits dual exact_bound primal repeat budget decision decision_model'.split():
  shutil.copy(out/(v+'.csv'),dest)
 shutil.copy(data/'cases.csv',dest)
 xs=read(out/'points.csv');ys=read(out/'path.csv')
 z=[]
 for r in points():
  i=r['i'];q=next(x for x in xs if x['i']==i and x['method']=='X2');u=next(x for x in ys if x['i']==i and x['name']=='X2')
  z.append(dict(i=i,name=r['case'],role=r['role'],config=r['cfg']+'_HIGH',title=r['title'],first_frame=r['start'],frames=r['frames'],QP=r['qp'],bits=r['whole_bits'],eligible=r['ordinary'],X2=q['gain'],pooledPart=q['delta'],reserved=q['reserve'],first=q['first'],other=q['later'],forced=q['always'],oracle=q['free'],Q12=u['Q12'],Q12post=u['Q12post'],status='offline; no new stream or PSNR'))
 save('window',z,dest)
 save('catalog',[dict(model=m,comparison='Current geometry',cfg=cfg+'_HIGH',points=21 if cfg=='LB'else 5,frames=32 if cfg=='LB'else 33,kind=kind,source='cases.csv',detail=name)for cfg in ['LB','RA']for m,kind,name in [('X2','primary offline','window.csv'),('X1 X3 Xfree Xbroad','comparisons','points.csv'),('Givens bank','finite hindsight bound','exact_bound.csv'),('collective','joint tags','pooled.csv')]],dest)
 add(base/'README.md','- 2026-12-21 · [TQ9','- 2026-12-22 · [TQ10 可恢复自由度与低频变换基](atg_tq10/README.md) · [逐点与共享表边界](results/atg_tq10/README.md)')
 add(base/'results/README.md','- [TQ9','- [TQ10 变换基、联合标签及有限库上界](atg_tq10/README.md)')
 add(base/'TS_Predictor_Experiment_Log.md','## 2026-12-21 · TQ9','''## 2026-12-22 · TQ10　可恢复表示自由度与低频变换基

[研究报告及交接](atg_tq10/README.md) · [数据索引](results/atg_tq10/README.md)。由可用第二标签的价格推导变换选择，检查载体联合补偿、出口复用与计算决策。X2 的 LB 八个留出点按旧局部投影等权节省 0.00481%，固定 Q12 路径换旧滤波误差投影为 −0.01640%。允许四出口独立选基的事后有限模型上界为 0.01097%。未证实 0.20% 收益及 2% 复杂度。62 条 Lean 命题与独立数值检查通过。未修改编解码器，没有新编解码。''')
 add(base/'TS_Predictor_Results_Ledger.md','## 2026-12-21 · TQ9','''## 2026-12-22 · TQ10　低频基与共同表示

[目录](results/atg_tq10/catalog.csv) · [历史位置与来源](results/atg_tq10/cases.csv) · [逐点离线量](results/atg_tq10/window.csv) · [上界证据](results/atg_tq10/exact_bound.csv)。重训练 Current 旧档，LB_HIGH 32 帧 21 点，RA_HIGH 33 帧 5 点。量化表示与既有误差投影的数学比较，普通基与固定支撑覆盖相交。无新增码流、分量 PSNR、分量或 6∶1∶1 BD-rate、计时或补点。''')
 for f in [*study.glob('*.md'),*dest.glob('*.md')]:
  for ref in re.findall(r'\]\(([^)]+)\)',f.read_text()):
   if '://'not in ref:assert (f.parent/ref).exists(),ref
 print('checked',len(list(study.glob('*.md'))),len(list(dest.glob('*'))))
if __name__=='__main__':register()
