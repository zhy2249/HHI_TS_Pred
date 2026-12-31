import re
from records import *
doc=P(os.environ['U'])/'docs/experiments';dst=doc/'results/atg_tq8';root=doc/'atg_tq8'
def insert(p,key,t):
    s=p.read_text()
    if 'atg_tq8/'in s:return
    assert key in s
    i=s.index(key);p.write_text(s[:i]+t+'\n\n'+s[i:])
def main_index():
    import shutil
    rows=[]
    for key,cfg,count,source,name,tag in [
     ('Q-main','LB_HIGH',4,'inputs_q.csv','layers.csv','stored DQ candidate prices'),
     ('Q-extra','LB_HIGH',2,'inputs_q.csv','layers.csv','stored DQ candidate prices'),
     ('U-subset','LB_HIGH',4,'inputs_q.csv','grid_rules.csv','first picture only; overlaps Q-main'),
     ('H-subset','LB_HIGH',2,'inputs_q.csv','twin_rules.csv','overlaps Q-extra'),
     ('P2 P4 B2','LB_HIGH',6,'short_pairs.csv','phase_all.csv','fixed terminal model; Q windows'),
     ('P2 P4 B2','LB_HIGH',21,'long_pairs.csv','long_envelope.csv','32 frames; DCT-II proxy'),
     ('P2 P4 B2','RA_HIGH',5,'long_pairs.csv','long_envelope.csv','33 frames; DCT-II proxy')]:
        rows.append(dict(model=key,config=cfg,anchors=count,base='retrained Current',inputs=source,results=name,status=tag))
    write('catalog',rows);shutil.copy(Z/'catalog.csv',dst)
    insert(doc/'README.md','- 2026-12-21 · [TQ7','- 2026-12-21 · [TQ8 可恢复的变换与联合量化](atg_tq8/README.md) · [数学模型及历史记录分析](results/atg_tq8/README.md)')
    insert(doc/'results/README.md','- [TQ7','- [TQ8 原路径费用、共同规则和新量化集合的离线核验](atg_tq8/README.md)')
    insert(doc/'TS_Predictor_Experiment_Log.md','## 2026-12-21 · TQ7','''## 2026-12-21 · TQ8 可恢复表示与联合量化

[报告与交接](atg_tq8/README.md) · [离线证据](results/atg_tq8/README.md)。只对旧数据做数学推导、有限动态规划与 Lean 形式检查。两路 P2 的新旧位置次序在等价条件下可复用，但与非脉冲族的竞争需要重算。六个 Q 窗口代理等权毛值 0.04987%，假设每窗扣 24 bit 后 0.03212%。真实候选非等位置价和状态耦合未解决。保留理论构造，未启动实际编解码。''')
    insert(doc/'TS_Predictor_Results_Ledger.md','## 2026-12-21 · TQ7','''## 2026-12-21 · TQ8 可恢复表示与联合量化

[分析清单](results/atg_tq8/catalog.csv) · [逐点口径](results/atg_tq8/points.csv) · [材料索引](results/atg_tq8/README.md)。重训练 Current 既有数据，LB_HIGH 三帧 6 点、32 帧 21 点，RA_HIGH 33 帧 5 点。U 和 H 复用上述短窗。只有数学与局部等效诊断，未新增实际编解码、分量曲线、6∶1∶1 BD-rate 或时间数据，无补点。''')
    for d in [root,dst]:
        for p in d.glob('*.md'):
            for path in re.findall(r'\]\(([^)]+)\)',p.read_text()):
                if '://'not in path:assert (p.parent/path).exists(),(p,path)
    print('links pass')
if __name__=='__main__':main_index()
