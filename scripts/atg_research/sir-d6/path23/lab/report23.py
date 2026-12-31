from twentythree import *
def render():
 tags=['Pulse23','Trim23','Small23','Mini23']
 select=lambda rows,**keys:next(u for u in rows if all(u[k]==v for k,v in keys.items()))
 bd=tab23('bd_summary');tm=tab23('time_summary');mem=tab23('memory')
 fmt=lambda v,d=5:(('%.'+str(d)+'f')%float(v)).replace('-','−')
 def body(n):return (lab23/n).read_text().strip()+'\n\n'
 def curve(k,g,ref='Current'):return select(bd,label=k,ref=ref,scope=g)
 def text(cells):return '|'+'|'.join(map(str,cells))+'|\n'
 s='''# SIR-D6-23　让同一组观测完成概率读出与误差写入

## 一　结论与选择

**Pulse23 在 LB 七片上达到 −3.04731%，RA 四片为 −2.09737%。** 相比直接参考的 Fuse22，六点解码平均相对用时 99.372%，末级长期向量由 6,016 B 降至 1,504 B。新算法减少了末级状态，编码收益略有退步，离实验 567 的单位时间和单位存储收益仍有差距。保留主原型 Pulse23 和存储取舍版 Trim23，不以它们取代现有高收益参考。

### 1.1　同窗直接比较

统一参考为重训练 Current，表内四点 6∶1∶1 BD-rate 为百分比，负数表示节省。LB_HIGH 32 帧，Class C 四片和 Class E 三片分别计算，七片等权。RA_HIGH 33 帧使用同名 Class C。QP 为 22、27、32、37。以实际重写码流计费，剔除 SEI，计入版本信令和防竞争字节。固定决策及重建。计时列为同批实测解码 CPU 时间百分比。Fuse22 和 Split21 格式、码率及重建一致，计时用上一轮优化的 Fuse22。

|实现|LB 七片|LB C|LB E|RA C|六点时间|固定 B|
|---|---:|---:|---:|---:|---:|---:|
'''
 for k in ['567','A4','Sum512','Wave18','Fuse22','Thin21','Share21',*tags]:
  name='Split21'if k=='Fuse22'else k
  m=next((u for u in mem if u['label']==k),None);p=next((v for v in tm if v['label']==k and v['cfg']=='all'),None)
  s+=text([k,*[fmt(curve(name,g)['bd_611_pct'])for g in ('LB7','LBC','LBE','RAC')],fmt(p['time'],3)if p else '未同测',f"{int(m['fixed']):,}"if m else '未同计'])
 s+='''
|候选|范围|Y|U|V|6∶1∶1|对 567|对 Split21|
|---|---|---:|---:|---:|---:|---:|---:|
'''
 for tag in tags:
  for z in ('LB7','RAC'):
   a=curve(tag,z)
   s+=text([tag,z,*[fmt(a['bd_'+v+'_pct'])for v in ('y','u','v','611')],*[fmt(curve(tag,z,w)['bd_611_pct'])for w in ('567','Split21')]])
 s+='''
最后两列为直接用相应参考曲线积分。Pulse23 对 Split21 在 LB 和 RA 分别退步约 0.0160 和 0.0230 个百分点。七条 LB 中四条达到 −3%，同名四条 C 的均值仍未达到。每次去掉一条 LB，Pulse23 平均结果在 −3.17097% 至 −2.96516% 之间。不能把这些短窗当成全帧结论。没有使用 CTC 修改参数。

### 1.2　六点时间与资源

计时按配置固定物理环境和逻辑核，LB 核 2，RA 核 6，沿用 BasketballDrill QP22、BQMall QP27、RaceHorsesC QP32。每点七程序预热一遍，随后七轮平衡轮换，每个程序在每个顺位各一次。取每点进程用户态与系统态 CPU 秒数之和的中位数，先求比再按点等权。没有使用滤波器或通用代码优化抵扣本算法开销。六点只覆盖 Class C。

|实现|LB 时间|RA 时间|六点时间|最慢点|相对 Fuse22|快于 Fuse22 的配对次数|
|---|---:|---:|---:|---:|---:|---:|
'''
 for k in ['567','Fuse22',*tags]:
  a=select(tm,label=k,cfg='all')
  s+=text([k,*[fmt(select(tm,label=k,cfg=g)['time'],3)for g in ['LB','RA','all']],fmt(a['worst'],3),fmt(a['vs22'],3),a['wins']+'/42'if k in tags else '—'])
 s+='''
Pulse23 在 6 个点中的 5 个点上快于 Fuse22。同步去掉任一计时轮，平均时间比为 99.211% 至 99.420%。这是同批删轮敏感性，没有跨机器置信区间的含义。

以同一配置相对 Current 的节省正值 G、时间 T、固定存储 B 计算 G/(T−100) 和 G/B。以同批 567 的数值作为 100%。LB 七片收益配三个 C 类时间点，RA 四片配三个时间点。两者仅作工程筛选。

|版本|配置|单位额外时间收益 %|单位存储收益 %|保持当前收益需降到的时间 %|对应固定 B 约值|
|---|---|---:|---:|---:|---:|
'''
 for v in tab23('unit'):
  if v['label']=='567':continue
  s+=text([v['label'],v['cfg'],*[fmt(v[t],3)for t in ['unitTime','unitROM','goalTime']],f"{float(v['goalROM']):,.0f}"])
 s+='''
新模型的优势主要体现在末级记忆，整机开销仍高。即使减少到 168 张基础表，六点时间仍超过 115%，且 LB 跌破 −3%。按 Pulse23 当前收益，追平 567 的 LB 单位额外时间收益需要把解码时间从 117.82% 降至约 109.73%。几轮结果说明应重新考虑哪些信息值得逐事件计算。

'''
 s+=body('theory23.md')+body('rule23.md')+body('limits23.md')
 s+='''## 五　工程身份与下一步

|方法|身份|基础表|反馈位置|固定总计 B|末级长期状态 B|运行对象 B|
|---|---|---:|---:|---:|---:|---:|
'''
 for q in tab23('cards'):
  m=select(mem,label=q['name']);s+=text([q['name'],q['code'],q['tables'],q['width'],q['fixed'],int(q['width'])*94,m['object_extra']])
 s+='''
表数只统计基础模型的多条件查询表。16 路版的紧凑主参数 27,344 B、反馈参数 2,256 B、符号等辅助数据 108 B，另有刻度 272 B、边界 637 B、路径 796 B、分组 45 B，再加各自基础表。Mini23 的反馈参数为 1,128 B。运行对象含部分模型和状态，其余参数也可能编进程序，不能与固定总计相加。上下文编号与控制地址的编码均有边界校验。四个冻结程序分别绑定唯一身份并校验主参数及反馈文件。Current 仍由原始解码程序处理。44 个缺失、未知和交叉使用身份的测试在输出第一帧前全部拒绝。

完整预检含八条开发流四版 784 帧。35 条旧 BVI 复核流分别写出并回读，另在 44 条已获授权的 CTC 短窗上复用十个参考版本，新增四版共 176 点、5,696 帧。完整新旧矩阵共 616 点。写出和回读时逐事件核对概率行和真值，回读入口扰动已记录真值以防泄漏。原生解码逐帧与独立 Current MD5 记录相符。六点定时共 336 次，含预热 10,920 帧。所有曲线均为原生整数重放后码量，未开展原生编码器闭环、服务器测试或大规模全帧测试。

**建议。** 进一步研究时，把基础表、共享向量及逐事件中间概率作为一个计算预算问题。当前结果不支持仅靠继续压缩末级或删除更多基础表就能追平 567。尤其需要寻找能够直接减少不同阶段重复读取和重复概率映射的构造，保留对误差进行闭环反馈的优势。RA 还需单独验证低时间层覆盖和训练数据支持，现有历史 BVI 的 RA 第二个编码位置全为 CRA，不能代表全部 CTC 参考结构。对照的高收益实现和轻量机制均保留。当前没有满足正式目标的同一版本，不启动正式全帧。

### 脚本需求交接单

1. 研究目录 `sir-d6/path23`，版本 SIR-D6-23-R1，实验文档分支 `codex/atg-e10-mixed`。源码、压紧模型、训练统计与复核程序位于本地材料包，文档仅同步小型派生表。
2. 顺序与版本见上表。原型独立链接。宏值 CODE23、WIDTH23、REPS23、VAR23、PACK23 由 `cards.csv` 和 `make23.py` 唯一确定。保留原有实验 567 工程构建开关。
3. 主锚点为重训练 Current，资源参考 567，直接对照为 0xD699 的 Split21 码流及 Fuse22 解码。复用已冻结的同窗同 QP 数据。
4. 仅运行指定的 44 个既有短窗，各版 44 点。定时范围见 1.2 节。训练数据、开发与历史复核按 BVI 片源隔离，CTC 不用于结构和检查点选择。
5. `restore23.py` 恢复参数，`make23.py` 构建原生解码器，`replay23.cpp` 核对算术读写，`clock23.py` 与 `proof23.py` 校验时间和重建。最多两路，不启动 DQ8。
6. 保留 `tables`、`release` 及脚本指纹。`verify23.py` 复算费用和四点曲线。保留预检、错标、各分量及逐点信息。
7. 上述短窗已执行，无需新建或提交服务器任务。未授权正式全帧。'''
 put(pub23/'SIR-D6-23.md',s+'\n')
if __name__=='__main__':render()
