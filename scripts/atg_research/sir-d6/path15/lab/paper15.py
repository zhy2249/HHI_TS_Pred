from fifteen import *
def f(x):return f'{float(x):.5f}'.replace('-','−')
def rows(rs):return '\n'.join('| '+' | '.join(str(v)for v in seq)+' |'for seq in rs)
def build():
 bd={(r['label'],r['ref'],r['scope']):r for r in tab15('bd_summary')}
 tt={(u['label'],u['cfg']):float(u['timepct'])for u in tab15('time_summary')}
 fixed={u['label']:int(u['fixed'])for u in tab15('memory')}
 value=tab15('value567')
 def number(k,s,ref='Current'):return f(bd[k,ref,s]['bd_611_pct'])
 def title(k):
  return [k]+[number(k,z)for z in ['LB7','LBC','LBE','RAC']]+[f"{tt[k,cfg]:.2f}"if(k,cfg)in tt else '未同测'for cfg in ['LB','RA','all']]+[f"{fixed[k]:,}"if k in fixed else'未同计']
 def pair(k,s):
  return [k,s]+[f(bd[k,'Current',s]['bd_'+h+'_pct'])for h in ['y','u','v','611']]
 start='''# SIR-D6-15　用一个索引共同表示概率读出、历史写回与校准

## 一　结果和取舍

**Arc512 相对重训练 Current，LB 七片为 −3.02146%，RA 四片 C 为 −2.09767%。** 同一套参数用于两种配置，六点平均解码时间为 Current 的 118.93%。Arc384 分别为 −3.00715%、−2.09086% 和 119.39%。两版各有 4 条 LB 片达到 3%。Arc512 是当前压缩效率和解码时间更合适的研究主线，Arc384 是存储更小的对照。

从 PrismS 到 Arc512，固定模型由 124,686 B 降到 90,356 B，减少 27.53%。Arc384 用 71,764 B，减少 42.44%。本轮用同一个预先确定的地址取得读出、两组候选写回和静态校准，删除了独立末端修正。两版仍然依赖 567，尚未达到 567 的单位额外解码时间和单位存储收益。RA 距离 3% 仍有约 0.90 个百分点。

| 方案 | LB 七片 | LB C | LB E | RA C | LB 解码 | RA 解码 | 六点解码 | 固定 B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
'''+rows(title(k)for k in ['567','A4','PrismS','PrismH','Arc384','Arc512'])+'''

表中 BD-rate 和解码时间比均用 %。前四列分别对原始重训练 Current 独立积分。每片分别计算 Y、U、V 后以 6∶1∶1 加权，每个范围内逐片等权。LB C 与 RA C 同名，窗口起点和配置不同。时间按配置各 3 点，码率则为 LB 28 个点、RA 16 个点。

| 方案 | 范围 | Y | U | V | 加权 |
|---|---|---:|---:|---:|---:|
'''+rows(pair(k,s)for k in ['Arc384','Arc512']for s in ['LB7','LBC','LBE','RAC'])+'''

| 方案 | 直接参考 | LB 七片 | RA 四片 C |
|---|---|---:|---:|
'''+rows([k,h,number(k,'LB7',h),number(k,'RAC',h)]for k in ['Arc384','Arc512']for h in ['567','A4','PrismS','PrismH','Arc384']if k!=h)+'''

Arc512 相对 PrismS 改善了 LB 的 6 片和 RA 的全部 4 片。Arc384 分别为 4 片和 3 片。Arc512 相对 Arc384 在 11 条短窗曲线上都改善。每次剔除一条 LB 序列，Arc512 对 Current 的均值范围为 −3.14883% 至 −2.94295%，Arc384 为 −3.13327% 至 −2.93121%。规定短窗的均值已经过线，换片或全帧能否保持仍待验证。

**实验范围**　LB_HIGH 为 Class C 和 E 各 32 帧，RA_HIGH 为 Class C 的 33 帧，QP 22、27、32、37。复用已有 Current 决策及符号序列，完整整数算术写出、重新封装后原生解码。未新增视频编码、模式搜索、量化优化、正式全帧或服务器实验。CTC 未用于本轮参数拟合、结构筛选和检查点选择。A4、PrismH 复用同窗记录，D4 只在名义费用表中参考。编码时间未测。

'''
 end='''
## 六　解码效率与后续判断

BasketballDrill QP22、BQMall QP27、RaceHorsesC QP32 分别在 LB 与 RA 各测一次短窗任务。LB 固定核心 2，RA 固定核心 6。五个程序各预热一轮，五轮正式计时每个程序各处于顺位 1 至 5 一次。每点取进程 CPU 中位数再求时间比，最后按点等权。共 180 次，核对 5,850 帧。没有利用公共解码工程优化抵扣。

两版各 30 次正式解码均快于同轮 PrismS。六点均值相对 PrismS 为 Arc384 97.98%、Arc512 97.60%。逐点逐一删除一轮再取各点上下限的平均，分别为 97.71%～98.11%、97.32%～97.77%。最大时间比分别为 Current 的 126.09%、125.43%。四位版省了存储，增加了解包，实际速度略低于八位版。该因果解释仍需独立的机器级剖析。

令 \(g\) 为相对 Current 的正节码量，\(t\) 为额外解码时间百分点，\(b\) 为完整固定字节。在每种配置内，以下两项效率把 \(g/t\) 和 \(g/b\) 分别除以 567 同期值，567 均为 100%。后两列在保持候选当前收益时，反推达到同等效率的预算。

| 配置 | 候选 | 单位时间 % | 单位存储 % | 总解码上限 % | 固定上限 B |
|---|---|---:|---:|---:|---:|
'''+rows([v['cfg'],v['label']]+[f"{float(v[t]):.2f}"for t in ['value_time','value_fixed','limit_time']]+[int(float(v['limit_bytes']))]for v in value if v['label']!='567')+'''

上表解释了为什么合并有效但仍然不够。即使使用 Arc384 并完全免去它的联合记录，剩余固定存储仍达 50,260 B。LB 预算约为 34,000 B，原 567 本身就占 22,235 B。下一步应研究在产生基础概率的同时直接生成联合记录所需的低维统计，或用一组受限状态替代基础表与增量表的重复表示。目标是在 BVI 片源严格隔离下，以同样存储代价比较一次联合拟合与原来的两级生成，并检验路径、仿射与在线三套反馈能否压缩。当前结果支持继续做结构研究，尚不支持直接发起正式标准化性能测试。

## 七　脚本需求交接单

1. 研究目录 `sir-d6/path15`，实现 `SIR-D6-15-R1`。版本 Arc384 0xD65F、Arc512 0xD68F，冻结模型与应用身份见 `frozen.json`、`matrix15.json`。以原始 Current 及其码流恢复基线。
2. `restore15.py` 从 BVI 拟合汇总量恢复两版参数，`make15.py` 连接现有 NJ3-Q2 567 主机工程，生成 Read15。`arc15.hpp` 为实际紧凑执行通路，`replay15.cpp` 完成固定路径写出与独立回读。`example15.cpp` 核对数值算例。
3. 复用 `panel.csv` 指定的 44 个点及 6 个计时点，配置和顺序见第一节与第六节。原生对照 Current、567、PrismS、Arc384、Arc512。A4 与 PrismH 只复用已核验曲线。
4. `verify15.py` 复核资料，`proof15.py timers` 需要原工作区和旧流。逐点、逐片及单点替换见 `ctc.csv`、`bd.csv`、`qp.csv`，计时见 `times.csv`。未启动正式视频编码、全帧和服务器；DQ8 保持原暂停状态。
'''
 put(pub15/'SIR-D6-15.md',start+(lab15/'theory15.md').read_text().strip()+'\n\n'+(lab15/'finish15.md').read_text().strip()+'\n'+end.replace('服务器；','服务器。').strip('\n') .join(['\n','\n']))
if __name__=='__main__':build()
