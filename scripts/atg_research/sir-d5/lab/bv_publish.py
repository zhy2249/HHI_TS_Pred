from base import *
ref='fc0b35edd1ac1f5578cc2ab47065c7745227803f'
def git(*args):return subprocess.check_output(['git','-C',m,*args]).decode()
assert git('rev-parse','HEAD').strip()==ref and git('branch','--show-current').strip()=='codex/atg-e10-mixed'
assert not git('diff','--cached','--name-only')
target=docs/'atg_e10_mixed';data=directory/'sir_d5';edits={}
def insert(f,token,txt):
 s=git('show',ref+':'+str(f.relative_to(m)))
 assert f.read_text()==s,f
 j=s.rfind('\n',0,s.index(token))+1
 edits[f]=s[:j]+txt+'\n\n'+s[j:]
name=target/'sir_d5.md'
title,body=(release/'SIR-D5.md').read_text().split('\n',1)
edits[name]=title+'\n\n[汇总与口径](../results/atg_e10_mixed/sir_d5/README.md) · [逐点](../results/atg_e10_mixed/sir_d5/bv_primary.csv) · [前一轮](sir_d4.md) · [原编号](nj3_tasks.md)\n'+body
for k in 'bv_show bv_summary bv_sequence bv_primary bv_qp bv_scope bv_guard bv_measure bv_epochs bv_selection bv_effects bv_development bv_drift'.split():
 edits[data/(k+'.csv')]=(t/(k+'.csv')).read_text()
save(work/'bv_units.csv',[r for r in get('bv_units')if r['scope']=='core'])
edits[data/'bv_units.csv']=(work/'bv_units.csv').read_text()
save(work/'bvi.csv',[{k:x[k]for k in ['i','fold','seq','cfg','qp','frames','bits','source','frames_ok','regular','ep','aligned','reads']}for x in get('bvi')])
edits[data/'bvi.csv']=(work/'bvi.csv').read_text()
edits[data/'README.md']='''# SIR-D5　BVI-DVC 从零训练与离线费用复核

[报告、方法和交接](../../../atg_e10_mixed/sir_d5.md) · [旧 567 来源](../nj3/q2/points.csv) · [较早的研究](../sir_d4/README.md)

## 结果

- [冻结版本汇总](bv_show.csv) · [五种读出](bv_summary.csv) · [范围与点编号](bv_scope.csv) · [分片](bv_sequence.csv) · [各 QP](bv_qp.csv) · [逐点](bv_primary.csv)。正数表示节省。base、total、inc 为以原始 Current 流比特为分母的名义费用节省、候选总节省及其差值。relative 用原始比特扣去 567 名义节省后的估计值归一。所有列都不是新测的 BD-rate 或原生编码结果。
- [接收任务归因](bv_units.csv)按主范围分别列出 37 项及旁路。首帧与后续、常规与旁路、各接收任务各自构成完整分解。不同维度的分解不重复相加。core 是 LB 七片各四点和 RA 四片 C 各四点，old_audit 为此前较少探索的窗口，all 按片名等权，main、extra 为原窗标签。
- [历史码量](bv_measure.csv)按 case 与旧 NJ3-Q2 的 Current 和 V-F 两条记录关联，沿用原 PSNR 和重建核验。diff 为 567 旧码量节省减去名义节省。[历史轨迹复核](bv_guard.csv)含地址、因果扰动及第一帧旧费用。
- [BVI 清单](bvi.csv) · [训练轮次](bv_epochs.csv) · [完整开发集选择](bv_selection.csv) · [开发集逐点](bv_development.csv)。开发集选择的 LB/RA 各自按片源等权，再对配置等权。开发组未用作新参数拟合，历史 R1 见过该组。CTC 只进入冻结后的数值验证，早期探索不进入最终训练。
- [读出干预](bv_effects.csv)中 small、h、addr、full 为基础、增加历史、增加地址、完整读出。memory_effect 和 address_effect 为另一项已开启时的边际值。interaction 为差中差。[诊断实现和主评估的计费漂移](bv_drift.csv)为 bit 及百分点。
'''
insert(docs/'README.md','(atg_e10_mixed/sir_d4.md)','- 2026-12-29 · [SIR-D5，BVI-DVC 从零训练与 567 整体预测](atg_e10_mixed/sir_d5.md) · [冻结后离线复核](results/atg_e10_mixed/sir_d5/README.md)')
insert(target/'README.md','(sir_d4.md)','2026-12-29 · [SIR-D5，A4 与独立预测对照](sir_d5.md) · [逐点及任务贡献](../results/atg_e10_mixed/sir_d5/README.md)')
insert(docs/'results/README.md','(atg_e10_mixed/sir_d4/README.md)','- 2026-12-29 · [SIR-D5，137 条 BVI 采集与 64 点离线评价](atg_e10_mixed/sir_d5/README.md)')
insert(directory/'README.md','(sir_d4/README.md)','2026-12-29 · [SIR-D5，BVI 从零训练及冻结评价](sir_d5/README.md)')
insert(docs/'TS_Predictor_Results_Ledger.md','## 2026-12-29 · SIR-D4','''## 2026-12-29 · SIR-D5 离线评价

BVI-DVC 137 条 Current 旧流只读回放，3,110 帧重建哈希一致。LB_HIGH 32 帧、RA_HIGH 33 帧，QP 22、27、32、37，冻结 A4 后复核 64 个既有数值点。LB 七片 28 点及 RA 四片 C 16 点相对 Current 名义节省 2.60059%、1.68606%。无新增 Y/U/V、6∶1∶1 BD-rate、候选码流或原生时间。[范围和原始来源](results/atg_e10_mixed/sir_d5/README.md) · [逐点](results/atg_e10_mixed/sir_d5/bv_primary.csv)。''')
insert(docs/'TS_Predictor_Experiment_Log.md','## 2026-12-27 · N1-V6','''## 2026-12-29 · SIR-D5 逐流采集和独立训练

[完整方案与结论](atg_e10_mixed/sir_d5.md) · [采集与选型](results/atg_e10_mixed/sir_d5/README.md)。BVI 23 源拟合、6 源开发，冻结 A4 后评价 64 个既有短窗数值点。两次 WSL 中断后按校验记录恢复，全部原流哈希和重建均通过。历史读出提供主要新增节省。尚缺整数协议、候选重放及原生验证，未安排全帧测试。''')
for path,txt in edits.items():
 if path==name or path.parent==data:
  assert not path.exists()
  assert not re.search(r'/(home|mnt|tmp)/|password\s*=|api[_-]?key\s*=',txt,re.I)
 if path.suffix=='.md':
  for link in re.findall(r'\]\(([^)]+)\)',txt):
   if not link.startswith('https://') and (path==name or path.parent==data or 'sir_d5' in link):
    assert (path.parent/link).resolve().is_file() or (path.parent/link).resolve()in edits,link
for f,y in edits.items():f.parent.mkdir(exist_ok=True,parents=True);write(f,y)
write(work/'allow',''.join(x+'\n'for x in sorted(str(f.relative_to(m))for f in edits)))
print(len(edits),'review documents')
