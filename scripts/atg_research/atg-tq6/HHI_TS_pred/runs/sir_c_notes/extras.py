from pathlib import Path as P
root=P.cwd().parents[1]
d=root/'docs/experiments/atg_sir_c'
def fix(name,a,b):
 p=d/name;s=p.read_text();assert a in s;p.write_text(s.replace(a,b))
fix("32_end.md","若真实偏差换向频繁，可把共享读出从单一方向改为由合法语法切换的局部方向，同时保留独立的参考保护。","附录 B 已推导受保护的局部方向切换，剩余问题是实际可预测的持续时间能否支付切换费用。")
fix("32_end.md","若大部分额外工作发生在候选搜索，优先考虑对价格包络给出无需保存全部后继的判别式。","若主要开销来自候选搜索，附录 C 的判据还需廉价的后继费用界，附录 D 区分只报价与提交状态的代价。")
fix("06_Afailure.md","本轮把它作为不同表示自由度的候选保留。","本轮把它作为不同表示自由度的候选保留。对 A 的外部格式，约定在已对齐片头后放独立一字节版本 0xA1，沿用原停止和转义。若填充按实际旁路数核算，应重计最低字节数。第 5 节的局部移位不含这些费用。")
fix("10_invariant.md","累计","累计") if False else None
fix("14_procedure.md","先导格式限定每图一条子流，只允许末端终止一。","先导格式限定每图一条完整子流，只允许末端终止一。C3-R 的分配和信用检查用第 22、23 节替换通用规则，详见附录 A。")
fix("15_decodability.md","原 RDO 不变时，重建由原量化字及原符号恢复。","固定决策时，重建由原量化字及原符号恢复。")
fix("25_coverage.md","原计费总数 1,061,472 bit","按其第 4 节六个已报告原码量相加，计费总数 1,061,472 bit")
fix("19_quantity.md","若历史比较整体","若历史比较整体") if False else None
fix("22_guard.md","令实际答案 $i$ 对应的带符号量","令每个假设答案 $i$ 对应的带符号量")
fix("01_problem.md","本轮只进行推导、静态源码核对、旧结论审查与文献对照。","本轮只进行推导、静态源码核对、旧结论审查与文献对照。全篇节省为正，额外费用另行扣除。")
f=P('typeset.py');s=f.read_text()
if '理论路径与证据范围' not in s:
 s=s.replace("def convert(md):",'''front+=r"""
#pagebreak(weak:true)
#heading(level:1)[理论路径与证据范围]
#text(size:12pt)[阅读时先判断问题属于原始移位、封装后总长度还是整机时间。三个量分别需要不同的证据。]
#v(12pt)
#let stage(title,body,num)=grid(columns:(43pt,1fr),gutter:11pt,
text(fill:teal,size:11pt,weight:"bold")[#num],
block(width:100%,inset:(bottom:9pt))[
#text(size:13pt,weight:"bold")[#title]
#v(4pt)
#text(size:10.7pt)[#body]
#line(length:100%,stroke:0.4pt+light)])
#stage("旧规则的损失","按动作能否共同恢复以及原区间是否必须立即归还，区分信息损失和整数损失。","1–3")
#stage("两个竞争方案","旁路首位的集合表示与常规区间重构。分析可逆性、覆盖范围和结构反例。","4–7")
#stage("用整数份额承担多个任务","推导整数分配、位宽、取整损失和终止释放。第 16 节给出手算示例。","8–16")
#stage("整条码流的费用","核算封装和旧强模型的条件保证。第 20 节单独解释为何不能把它当成新增收益。","17–21")
#stage("受保护版本 C3-R","优先保护参考份额，证明原始一位界，推导重启条件、输入覆盖和实现限制。","22–28")
#stage("技术判断","与等价旧实现及其他规范性机制比较。给出不可辨识的量和最小必要证据。","29–32")
#stage("可执行定义与边界","推荐规则、交错内容、搜索排除条件、按需更新和解析门槛。","A–E")
#v(10pt)
#block(inset:11pt,width:100%,radius:3pt,fill:rgb("#e7f3f1"))[
#text(size:11pt)[*建议先读*　第 16、20、23、29、32 节。术语“每子流一位”只约束同一语义路径的原始载荷，不能覆盖对齐、头部、零字与时间。]]
"""
def convert(md):''')
f.write_text(s)
