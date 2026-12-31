from prepare_docs import *
def edit(f,tag,section):
 s=f.read_text()
 if 'atg_e10_mixed/' not in s:
    assert s.count(tag)==1
    put(f,s.replace(tag,section.rstrip()+'\n\n'+tag,1))
def register():
 lines=rows(data/'summary.csv')
 ext=rows(data/'external_summary.csv')
 def add(d):
    by=next(x for x in rows(data/'clock_summary.csv')if x['config']=='LB'and x['title']=='all'and x['method']==d)
    return '%.2f%%'%float(by['ratio'])
 edit(D/'README.md','- 2026-12-20 · [DQ8-R1','- 2026-12-20 · [E10-M1 组 1、3 混合训练](atg_e10_mixed/README.md) · [短窗和原工作簿](results/atg_e10_mixed/README.md)')
 edit(D/'results/README.md','- [DQ8-R1','- [E10-M1 四点短窗和原版三个工作簿](atg_e10_mixed/README.md)')
 a=[]
 for cfg in ('lb','ra'):
    for i in ('1','2','3'):
        old=next(q for q in ext if (q['config'],q['group'],q['cl'])==(cfg,i,'all'))
        cur=next(q for q in lines if (q['config'],q['anchor'],q['variant'])==(cfg.upper()+'_HIGH','ref','prod'+i))
        a.append(['外部 v'+i,cfg.upper(),'C/E 七片'if cfg=='lb'else'C/D 八片',*bd(old)])
        a.append(['M1 组 '+i,cfg.upper(),'BQMall、Johnny',*bd(cur)])
 edit(D/'TS_Predictor_Results_Ledger.md','## 2026-12-20 · DQ8-R1',f"""## 2026-12-20 · E10-M1 和用户原版工作簿

[外部表及来源](results/atg_e10_mixed/workbooks.md) · [原版与微调版短窗](results/atg_e10_mixed/README.md) · [逐 QP](results/atg_e10_mixed/points.md)。上报工作簿共 180 对实测 RD 点，只复核表值。M1 本地 LB_HIGH 32 帧、RA_HIGH 33 帧，四个 QP 均齐全，按对应 Current 计算。固定路径重写后原生解码，BQMall QP37 的组 1 RA 和组 3 LB 另有原生复编码。两套口径分列，不补点。M1 没有全帧结果。

{table(['来源','配置','集合','Y','U','V','6:1:1'],a)}""")
 edit(D/'TS_Predictor_Experiment_Log.md','## 2026-12-20 · DQ8-R1',f"""## 2026-12-20 · E10-M1 参考几何与权值微调

[方法与结论](atg_e10_mixed/README.md) · [数值记录](results/atg_e10_mixed/README.md)。三工作簿复核后保留组 2 原 W1。组 1、3 用 360 帧 LB 和 363 帧 RA 分别拟合，去掉根据允许重排选采样器的逻辑。新旧各四档构建通过。两片 RA 短窗相对对应原版，组 1 节省 0.6752%，组 3 节省 0.6425%。LB 两片 BD-rate 近似持平，组 1 和 3 的解码 CPU 时间分别为独立参考的 {add('prod1')}、{add('prod3')}。无正式全帧实验。""")
if __name__=='__main__':register()
