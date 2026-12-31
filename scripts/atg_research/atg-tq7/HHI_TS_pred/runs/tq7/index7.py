from launch7 import *
import json
doc=proj/'docs/experiments';D7=doc/'atg_tq7';R=doc/'results/atg_tq7';R.mkdir(exist_ok=True)
def register():
 for name in ['fullres','pilot']:
    for ds in ['signals','changes','curves','results','qps','points','frames','nal']:shutil.copy(f/(name+'_'+ds+'.csv'),R)
 names='train_obs hold_obs exact transfer net_long summary_long response2 proxyC2 coverage smoke identity binary changes changesC2 decode_rounds decode_summary decode_more decode_pairs decode_medians decode_all encode_rounds encode_summary banks_dev lattice_dev'
 for label in names.split():shutil.copy(f/(label+'.csv'),R)
 for label in ['bundle.json','bundleC2.json','candidate.json','policy.md','freeze.txt','freezeC2.txt','fixed.sha','fixedC2.sha']:shutil.copy(f/label,R)
 base=f/'oracle/shadow'/feedback4.cases()[6]
 for label in ['bills','units']:shutil.copy(base/(label+'.csv'),R/('shadow_'+label+'.csv'))
 for k in test:shutil.copy(f/'oracle/train'/k/'bills.csv',R/('pilot_'+k+'.csv'))
 meta=[]
 def add(key,method,start,qp,n,side,scope,pts,stat):
    meta.append(dict(scope=key,channel='RA_HIGH'if key.startswith('RA')else'LB_HIGH',method=method,baseline='retrained Current',titles=side,start=start,qp=qp,n=n,measured=scope,file=pts,status=stat))
 for k,scope in [('fullres','native full resolution 832x480 and 1280x720'),('pilot','independent center 128x128')]:
    for tag in (['C2']if k=='fullres'else['N1','C2']):
        add(k,tag,'160 / 448','22 27 32 37',3,'RaceHorsesC / FourPeople',8,k+'_points.csv',scope)
 for tag in ('N1','C2'):
    add('LB32',tag,'96 / 32','22 27 32 37',32,'FourPeople / RaceHorsesC',8,'net_long.csv'if tag=='N1'else'proxyC2.csv','fixed q and reference; not BD-rate')
    add('RA33',tag,'128','32',33,'RaceHorsesC',1,'net_long.csv'if tag=='N1'else'proxyC2.csv','fixed q and reference; not BD-rate')
 add('shadow','N1','160','37',3,'RaceHorsesC',1,'shadow_bills.csv','real search, frozen choice; local J')
 add('smoke','N1 and macro 0','137','32',3,'BQMall',1,'smoke.csv','256x128 functional test')
 write(R/'catalog.csv',meta)
 dirs=['groups','lift','axis','contrast','directions','ranking','peel','perms','error_cost','pairs']
 for name in dirs:
    s=f/(name+'.csv')
    if s.exists():shutil.copy(s,R)
 def insert(file,key,content):
    p=doc/file;t=p.read_text()
    if 'atg_tq7/' in t:return
    idx=t.index(key);synced(p,t[:idx]+content+'\n\n'+t[idx:])
 insert('README.md','- 2026-12-21 · [SIR-C','- 2026-12-21 · [TQ7 量化字分层与重建中心](atg_tq7/README.md) · [原生短窗、成本与独立诊断](results/atg_tq7/README.md)')
 insert('results/README.md','- [SIR-A','- [TQ7 原始分辨率与中心裁剪、固定路径与同核计时](atg_tq7/README.md)')
 insert('TS_Predictor_Experiment_Log.md','## 2026-12-21 · SIR-C','''## 2026-12-21 · TQ7 真实信号统计和量化字分层

[已确认目标](../external_inputs/TQ7.md) · [数学、实现与交接](atg_tq7/README.md) · [结果和身份](results/atg_tq7/README.md)。N1 用完整 DQ 轨迹合成单位层，LB 两片各 32 帧四点固定字的局部等效节省估计 0.17384%，中心裁剪原生四点 +0.21050%，额外复杂度过高。核对低成本的相位、边缘、符号与末位置表示，改用 C2 在已有反量化计算中读 64 字节条件表。原分辨率 LB 两片各三帧四点平均 −0.03210%，主要依赖 RaceHorsesC 的 V 分量。四批解码时间相对原始 Current 和同包关闭分别 99.419% 与 100.543%，裁剪配对编码时间 101.151%。未证实稳定收益或符合按节码比例计的时间上限，建议保留 Current。未做正式全帧。''')
 insert('TS_Predictor_Results_Ledger.md','## 2026-12-21 · SIR-A','''## 2026-12-21 · TQ7 量化字分层与条件反量化

[清单和来源](results/atg_tq7/README.md) · [原分辨率逐点](results/atg_tq7/fullres_points.csv) · [中心裁剪逐点](results/atg_tq7/pilot_points.csv)。重训练 Current 为对照。LB_HIGH，RaceHorsesC 从 160、FourPeople 从 448 各连续三帧，QP22、27、32、37，NumSignPred 4。两序列等权，均无补点。

| 模式 | 分辨率 | 点数 | Y % | U % | V % | 6:1:1 % |
|---|---|---:|---:|---:|---:|---:|
| C2 | 原始 | 8/8 | +0.02620 | +0.02491 | −0.43889 | −0.03210 |
| C2 | 中心 128×128 | 8/8 | +0.34384 | −0.75693 | −0.75870 | +0.06842 |
| N1 | 中心 128×128 | 8/8 | +0.09709 | +2.88411 | −1.78265 | +0.21050 |

N1 无完整原分辨率原生曲线。32 帧 LB 和 33 帧 RA 为既有码流的固定路径分析，单列，不作候选 BD-rate。无全帧结果。''')
 print('file count',len(list(R.iterdir())),sum(p.stat().st_size for p in R.iterdir()))
if __name__=='__main__':register()
