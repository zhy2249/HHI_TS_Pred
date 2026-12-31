from report import *
def precision_report():
 results=idx(get('precision'),'stage','ref','cfg')
 values=lambda b:[float(results['combined',b,c]['pct'])for c in countries]
 pair=lambda bb:'、'.join(pc(t,2)for t in values(bb))
 rows0=[]
 for tag,desc in [('ext','首轮4次'),('balance','独立复测6次'),('combined','逐点合并10次')]:
  for c in countries:
   g=results[tag,'FD2',c];u=results[tag,'C',c]
   scope=lambda q:pc(q['leave_low'],2)+'～'+pc(q['leave_high'],2)
   rows0.append([desc,c,pc(g['pct'],2),pc(u['pct'],2),g['faster']+'/8',u['faster']+'/8',scope(g),scope(u)])
 result=table('批次 配置 对原FD2 对同程序C 快于FD2 快于C 去一点对FD2 去一点对C',rows0)
 condition=max(values('FD2'))<=100
 claim='合并点估计在两种配置下均未超过原 FD2 程序。'if condition else '合并点估计未在两种配置下同时满足不超过原 FD2 程序的要求。'
 first=f'按逐点合并的十轮 CPU 中位数，U6 对原 FD2 三组中联合版的耗时为 LB、RA 各 {pair("FD2")}，对同构建 C 为 {pair("C")}。{claim} 分轮结果有交叉，无法据此确认严格的复杂度上限。'
 body=f"""### 主要复杂度结论 · 扩展版 U6 十轮

{first}

{result}

首批四轮包含更多模式，随后对 U6、原 FD2 的 C 和本轮程序的 C 做独立六轮。同一测试点上跑遍三者的六种排列，每个版本在每个位置各出现两次。十轮合并先在每个点内取全部十次 CPU 秒的中位数，再对同配置的 8 点求和相除。最后两列分别省去一个工作点重新算比值，属于敏感性分析。原 FD2 和同构建 C 均解码同一条原组三 SplitFlag 码流，后六轮不重测 Current，不跨批次拼接对 Current 的时间。

"""
 f=release/'SF1.md';s=f.read_text()
 s=s.replace('### 扩展工程，主窗四轮',body+'### 扩展工程，主窗四轮')
 s=s[:s.index('。',s.index('RA 0.00543%'))+1]+first+s[s.index('\n\nU6 对原 C'):]
 s=s.replace('各批使用同核','各批使用同核').replace('原始 SplitFlag 三路概率逐 bin 相同','原始 SplitFlag 三路各自的概率与其原版逐 bin 一致')
 s=s.replace('## 2　为什么','首版 149 个模式包含原始对照、单表与多表交叉、分块消融和放回其它语法范围的方案。扩展版增加 1 个纯信令对照、36 个表级归因模式及 28 个 U 系列模式，合计 214 个。U6 与 T9 是 A+C 两来源，三种来源共同参与的代表为 T7。\n\n## 2　为什么')
 put(f,s)
def audit():
 f=rd(meta/'dependencies.json')
 problems=[]
 for tag in f['failed']:
  path=root/'work/first'/(tag+'.err');q=next(r for r in get('decode')if r['id']==tag and r['cfg']=='LB')
  assert 'Got an invalid split' in path.read_text() and q['status']=='0'
  problems.append(dict(method=tag,case=q['case'],old_error='invalid split at first attempt',cause='B22 reads q241 via trail.stamp[1]',log_before=sha(path),after=q['status'],log_after=q['log'],plan_before=f['plan_before'],plan_after=f['plan_after'],same_score_plan=f['score_plan']))
 write(tables/'correction.csv',problems)
if __name__=='__main__':build();precision_report();audit()
