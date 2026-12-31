from analysis import *
ref='a1fa504adcbbb56d1b7fb2ef6355ce3a38512c1b'
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode()
assert git('rev-parse','HEAD').strip()==ref and git('branch','--show-current').strip()=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')
target=docs/'atg_e10_mixed';data=directory/'sir_d3';edits={}
def insert(f,token,txt):
 s=git('show',ref+':'+str(f.relative_to(m)))
 assert f.read_text()==s,f
 j=s.rfind('\n',0,s.index(token))+1
 edits[f]=s[:j]+txt+'\n\n'+s[j:]
name=target/'sir_d3.md'
title0,body=(release/'SIR-D3.md').read_text().split('\n',1)
edits[name]=title0+'\n\n[主要结果](../results/atg_e10_mixed/sir_d3/scorecard.csv) · [数据口径与索引](../results/atg_e10_mixed/sir_d3/README.md) · [前期 X14 与 Y11](sir_d2.md) · [原编号](nj3_tasks.md)\n'+body
for k in 'cases availability rank support previous example d2_check'.split():
 edits[data/(k+'.csv')]=(t/(k+'.csv')).read_text()
cand=[old,'cX14','cY11','P1_6-auto','F1_6-auto','F2_6-safe','F2_6-auto','tI_F8-skip','F2_6','F2_6-T3','F2_6-skip']
for k in ['scorecard','sizes','gains','points','whole','by_title','by_qp','cost','breakdown','lift_stats','sensitivity','moments','factorial']:
 rows=[]
 for r in get(k):
  if k=='scorecard':
   if r['part']!='pair'and r['model']not in cand:continue
  elif k in ('lift_stats','moments','factorial'):
   if r['base']not in [old,'F2_6','P1_6']:continue
  elif r['model']not in cand:continue
  if k in ('points','by_title','by_qp')and r['part']!='pair'and r['model']not in [old,'F2_6-safe','tI_F8-skip']:continue
  rows.append(r)
 save(work/(k+'.csv'),rows);edits[data/(k+'.csv')]=(work/(k+'.csv')).read_text()
edits[data/'README.md']='''# SIR-D3　N07 与 N02 的低维联合统计

[数学推导、完整规则和结果](../../../atg_e10_mixed/sir_d3.md) · [SIR-D2](../sir_d2/README.md) · [旧参考](../nj3/q2/points.csv)

复用原事件。无新视频测试，无新 BD-rate 和编解码时间。所有收益值均为名义费用差除以整点 Current 比特，正值表示节省。差值按百分点报告。D3-F 为 F2_6-safe，D3-P 为 P1_6-auto，D3-B 为 F1_6-auto，D3-M 为 tI_F8-skip。tI_F8 为原 567 的等价数值表示。

- [主对照](scorecard.csv) 含 140 个读法的 pair 合计和主要候选的两方向拆分。pre 为初始冻结项，follow 是追加分析。old 为 567 的原贡献，saving 为新贡献，ret 为二者比率，change 是新减旧。total 是只换所列方向的整体名义估算。其余 234 个响应不改。
- [窗口分组](gains.csv) · [工作点范围](cases.csv) · [输入可用性](availability.csv) · [逐点](points.csv) · [按片段](by_title.csv) · [按 QP](by_qp.csv) · [去单片敏感性](sensitivity.csv)。both 按两窗四点共 16 个点在每个配置内平均。N07 只有 36 点可完整替换，四个额外点未混入四点汇总。LB7 和 RAC 仅使用 N02 完整输入。各表的主候选范围见报告。
- [分语法](breakdown.csv) · [独立贡献和交互差](factorial.csv) · [合并索引的解析增量](lift_stats.csv) · [切片分组的梯度与曲率](moments.csv) · [逐事件例子](example.csv)。moments 的 fit 为拟合，dev 用于开发，check 仅作后验证据，系数来自 BVI 记录。
- [代数维数](rank.csv) · [真实可达性](support.csv) · [上轮复核](d2_check.csv) · [X14、Y11 标量运算对照](previous.csv) · [紧凑参数](sizes.csv) · [命中时逻辑成本](cost.csv) · [折回完整模型的费用](whole.csv)。全模型另计统一概率映射。逻辑读包含活跃的校准系数对，静态字段生产与控制逻辑需要继续评估。
- 完整材料由本轮离线复核包交付。仓库文档只保留主要结果及小体积派生表，不上传模型、源码、视频或原始轨迹。
'''
insert(docs/'README.md','(atg_e10_mixed/sir_d2.md)','- 2026-12-28 · [SIR-D3 低维联合统计与 N07、N02](atg_e10_mixed/sir_d3.md) · [费用与容量](results/atg_e10_mixed/sir_d3/README.md)')
insert(target/'README.md','(sir_d2.md)','2026-12-28 · [SIR-D3 解析响应与合并索引](sir_d3.md) · [逐点分析](../results/atg_e10_mixed/sir_d3/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d2/README.md)','- 2026-12-28 · [SIR-D3 的名义费用和逻辑开销](atg_e10_mixed/sir_d3/README.md)')
insert(directory/'README.md','(sir_d2/README.md)','2026-12-28 · [SIR-D3 的低维读出与消融](sir_d3/README.md)')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-28 · SIR-D2','''## 2026-12-28 · SIR-D3 数值复核

N07、N02 复用 LB_HIGH 32 帧及 RA_HIGH 33 帧、QP22/27/32/37 的已有事件。N02 共 64 点，N07 共 36 点，两项联合成套 32 点。无新 Y、U、V、6∶1∶1 BD-rate 和编解码时间。[数据与范围](results/atg_e10_mixed/sir_d3/README.md) · [原始参考点](results/atg_e10_mixed/nj3/q2/points.csv)。''')
for path,txt in edits.items():
 if path==name or path.parent==data:
  assert not path.exists()
  assert not re.search(r'/(home|mnt|tmp)/|password\s*=|api[_-]?key\s*=',txt,re.I)
 if path.suffix=='.md':
  for link in re.findall(r'\]\(([^)]+)\)',txt):
   if not link.startswith('https://')and (path==name or path.parent==data or 'sir_d3' in link):
    assert (path.parent/link).resolve().is_file() or (path.parent/link).resolve()in edits,link
for f,y in edits.items():f.parent.mkdir(exist_ok=True,parents=True);write(f,y)
write(work/'allow',''.join(x+'\n'for x in sorted(str(f.relative_to(m))for f in edits)))
print(len(edits),'review documents')

