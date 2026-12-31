from metrics import *
ref='02b5139d1237ef73050c3f8a8008d51190b5477c'
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode()
assert git('rev-parse','HEAD').strip()==ref and git('branch','--show-current').strip()=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')
target=docs/'atg_e10_mixed';data=directory/'sir_d4';edits={}
def insert(f,token,txt):
 s=git('show',ref+':'+str(f.relative_to(m)))
 assert f.read_text()==s,f
 j=s.rfind('\n',0,s.index(token))+1
 edits[f]=s[:j]+txt+'\n\n'+s[j:]
name=target/'sir_d4.md'
title,body=(release/'SIR-D4.md').read_text().split('\n',1)
edits[name]=title+'\n\n[五片及其他范围](../results/atg_e10_mixed/sir_d4/summary.csv) · [结果与计量口径](../results/atg_e10_mixed/sir_d4/README.md) · [前一轮](sir_d3.md) · [原编号](nj3_tasks.md)\n'+body
for k in 'summary short matched contrast nine epochs direction resources checked_models panel targets'.split():
 edits[data/(k+'.csv')]=(t/(k+'.csv')).read_text()
for k in ['overall','all_tasks','by_window','qp','sensitivity']:
 if k=='sensitivity':continue
 if k=='overall':rows=[x for x in get(k)if x['scope']=='audit']
 elif k=='qp':rows=[x for x in get(k) if x['model']in ['B8','H16','L4','LiteOnly']and x['scope']in ['build','audit']]
 else:rows=[x for x in get(k)if x['model']=='B8']
 save(work/(k+'.csv'),rows);edits[data/(k+'.csv')]=(work/(k+'.csv')).read_text()
edits[data/'README.md']='''# SIR-D4　完整 567 的跨任务条件预测与误差共享

[理论、算法和计算边界](../../../atg_e10_mixed/sir_d4.md) · [原参考点](../nj3/q2/points.csv) · [前一轮低维统计](../sir_d3/README.md)

只重新分析已有常规事件。所有增量均是名义费用差，未实际编码、解码、计时或生成新 BD-rate。

## 范围与指标

- [切分与原始工作点](panel.csv) 有 64 个记录。audit 是固定的四训练片名模型在另外五个片名上的 24 点。build 是开发集内按片名轮换的 40 点。pooled 是多份折外预测的合并，仅供检查稳定性。按片名切分，配置、起点和 QP 不跨入对侧。历史研究已经见过这些内容。
- [主要双配置结果](summary.csv) 中 gain 为 567 名义费用减去候选名义费用，除以 Current 整点比特并乘 100。host_share 换用旧 567 整点比特作分母。total 是沿同一条常规事件路径相对 Current 的合计节省，不能当作实测 BD-rate。正值为节省。
- [留出全部对照](overall.csv) · [逐点主结果](short.csv) · [逐片结果](by_window.csv) · [逐 QP 费用](qp.csv) · [首段和其余段](epochs.csv)。LB_HIGH 32 帧和 RA_HIGH 33 帧，四个 QP 等权。B8、H16、L4、D8、S4 采用概率和历史联合读出，P4 在表中对应 LiteOnly，仅用四个动态来源。NoLag1 延迟动态统计更新，仍保留即时短历史。

## 收益归因

- [同读数比较](contrast.csv) · [同读数逐点](matched.csv)。net 对比允许跨方向互读与限制在各方向内部时的名义节省差值。两个控制的静态与动态读取次数分别配平。interaction 为 B8 共同读出减去两部分单独贡献，值为负反映重复预测。不是等面积或等时钟比较。
- [方向汇总](nine.csv) · [B8 子任务](all_tasks.csv) · [37 项名称](targets.csv)。按接收事件分组，贡献可加。[移除单一提供方的损失](direction.csv) 为留出数据上的边际诊断。各提供方可能共享同一信息，边际值不可直接相加。
- [资源](resources.csv) 和 [复核](checked_models.csv) 列出紧凑参数、动态状态、读取与独立数值核对。软件时间及硬件代价仍需单独测量。包内数值实现和历史材料未上传至此目录。
'''
insert(docs/'README.md','(atg_e10_mixed/sir_d3.md)','- 2026-12-29 · [SIR-D4 完整 567 的跨任务预测与误差共享](atg_e10_mixed/sir_d4.md) · [离线验证](results/atg_e10_mixed/sir_d4/README.md)')
insert(target/'README.md','(sir_d3.md)','2026-12-29 · [SIR-D4 全部九方向的条件预测](sir_d4.md) · [留出结果及同读数对照](../results/atg_e10_mixed/sir_d4/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d3/README.md)','- 2026-12-29 · [SIR-D4 全部 37 项的离线复核](atg_e10_mixed/sir_d4/README.md)')
insert(directory/'README.md','(sir_d3/README.md)','2026-12-29 · [SIR-D4 任务共享与来源诊断](sir_d4/README.md)')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-28 · SIR-D3','''## 2026-12-29 · SIR-D4 常规事件复核

以完整 567 为技术对照，复用 LB_HIGH 32 帧、RA_HIGH 33 帧，QP22/27/32/37 的 64 个旧点。40 点开发轮换，24 点固定参数留出。只登记名义费用，无新 Y、U、V、6∶1∶1 BD-rate 或实际时间。[历史来源](results/atg_e10_mixed/nj3/q2/points.csv) · [范围和记录](results/atg_e10_mixed/sir_d4/README.md)。''')
for path,txt in edits.items():
 if path==name or path.parent==data:
  assert not path.exists()
  assert not re.search(r'/(home|mnt|tmp)/|password\s*=|api[_-]?key\s*=',txt,re.I)
 if path.suffix=='.md':
  for link in re.findall(r'\]\(([^)]+)\)',txt):
   if not link.startswith('https://')and (path==name or path.parent==data or 'sir_d4' in link):
    assert (path.parent/link).resolve().is_file() or (path.parent/link).resolve()in edits,link
for f,y in edits.items():f.parent.mkdir(exist_ok=True,parents=True);write(f,y)
write(work/'allow',''.join(x+'\n'for x in sorted(str(f.relative_to(m))for f in edits)))
print(len(edits),'review documents')

