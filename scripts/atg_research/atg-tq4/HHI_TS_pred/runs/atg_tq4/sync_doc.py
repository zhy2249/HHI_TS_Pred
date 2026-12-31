from ref import *
d=W/'docs/experiments'
def insert(file,key,line):
 p=d/file;t=p.read_text()
 if line not in t:
    assert t.count(key)==1,key
    p.write_text(t.replace(key,line+'\n\n'+key))
insert('README.md','- 2026-12-19 · [TQ3-R2','- 2026-12-20 · [TQ4　变换量化结构与率失真优化](atg_tq4/README.md) · [局部代价、短窗与复核](results/atg_tq4/README.md)')
insert('results/README.md','- [TQ3-R2','- [TQ4　P1 和 U1 原生三帧、局部归因与验证](atg_tq4/README.md)')
insert('TS_Predictor_Experiment_Log.md','## 2026-12-19 · TQ3-R2','''## 2026-12-20 · TQ4　格点几何与量化字选择

[数学推导、两套算法与交接](atg_tq4/README.md) · [数值记录](results/atg_tq4/README.md)。从入口相对价格得到 P1，实际搜索推翻了滤波前的乐观判断。U1 引入按码字自分类的共享重建规则。四个开发工作点等权，规则及标识计费后的格点局部净节省约 0.049%，原格点扩大搜索另有约 0.128%。普通解码及分析器重建均一致。实际闭环呈现码率和分量质量的不同方向，尚无稳定等质量节码证据。''')
insert('TS_Predictor_Results_Ledger.md','## 2026-12-19 · TQ3-R2','''## 2026-12-20 · TQ4　重训练 Current、LB_HIGH

[测点及对照](results/atg_tq4/points.csv) · [逐帧公式输入](results/atg_tq4/frames.csv) · [完整性](results/atg_tq4/curves.csv)。各三帧，P1 的 RaceHorsesC 160、FourPeople 448 分别在 QP27、37 测试，码率差依次为 −0.0180%、+0.9316% 和 +1.0270%、+1.0978%。附加 BQMall 137 和 Johnny 333 的 QP32 为 +0.2135%、+0.5427%。U1 仅 RaceHorsesC 160、FourPeople 448 各 QP37，分别 +0.5016%、−0.2293%。普通解码器与分析器均通过候选 24/24 帧重建核验。无完整曲线，Y/U/V 及 6:1:1 BD-rate 未测。''')
for name in ['TS_Predictor_Experiment_Log.md','TS_Predictor_Results_Ledger.md']:
 p=d/name;p.write_text(p.read_text().replace('最后更新于 2026-12-19','最后更新于 2026-12-20',1))
