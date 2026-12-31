from twentyfour import *
def render():
 tags=['Axis24','Fold24','Band24','Joint24']
 def pick(tbl,**keys):return next(r for r in tab24(tbl)if all(r[k]==v for k,v in keys.items()))
 def pc(x,d=5):return ('%.*f'%(d,float(x))).replace('-','−')
 def body(k):return (lab24/k).read_text().strip()+'\n\n'
 def row(a):return '|'+'|'.join(str(k)for k in a)+'|\n'
 def curve(m,s,ref='Current'):return pick('bd_summary',label=m,scope=s,ref=ref)
 def clock(m,cfg='all'):return pick('time_summary',label=m,cfg=cfg)
 def rom(m):return f"{int(pick('memory',label=m)['fixed']):,}"
 s='''# SIR-D6-24　直接生成概率方向与共享系数路径强度

## 一　结果与取舍

**原有中间概率行可以从主预测链移除。** 一种方法是直接把基础表分数和原始 CABAC 行映射到条件方向，单独构造路径终点实际用到的档位。由真实系数路径推导出的共同强度，能补回部分方向简化损失。四版都保留了 LB 七片平均 3% 以上的短窗收益。新增压缩收益很小，RA 和单位资源目标仍有明显差距。

首选验证结构为 Axis24，低存储对照为 Fold24，保留粗概率档的对照为 Band24 和 Joint24。使用 BVI-DVC 19 个拟合片源 77 条流、另 4 个开发片源 25 条流和另 6 个历史复核片源 35 条流。各片源只属于一个分区。CTC 已有短窗曾经被观察，本轮只在冻结后评价，没有用于拟合、参数、结构或检查点选择。固定决策整数写出器重建实际码流，计费剔除 SEI，保留头部增量与防竞争字节。原生独立解码复核逐帧重建。无全帧重编码。

### 1.1　四点结果

基线为重训练 Current。LB_HIGH 七片各 32 帧，四片 C 和三片 E 另列，RA_HIGH 同名四片 C 各 33 帧。QP 22、27、32、37。按片内 Y、U、V 直接积分后以 6∶1∶1 加权，再按片名等权，单位 %。解码时间和存储采用 R2，初次构建 R1 的差异见第 4 节。

|实现|LB 七片|LB C|LB E|RA C|六点时间 %|固定模型 B|
|---|---:|---:|---:|---:|---:|---:|
'''
 for label in ['567','A4','Sum512','Split21','Pulse23','Trim23','Small23','Mini23',*tags]:
  clk=pc(clock(label)['time'],3)if label in ['567','Pulse23',*tags]else '未同测'
  budget=rom('Fuse22'if label=='Split21'else label)if label!='A4'else '未同计'
  s+=row([label,*[pc(curve(label,scope)['bd_611_pct'])for scope in ('LB7','LBC','LBE','RAC')],clk,budget])
 s+='''
|方案|范围|Y|U|V|6∶1∶1|对 567|对 Pulse23|优于 Pulse23 片数|
|---|---|---:|---:|---:|---:|---:|---:|---:|
'''
 for tag in tags:
  for k in ('LB7','RAC'):
   u=curve(tag,k);p=curve(tag,k,'Pulse23')
   s+=row([tag,k,*[pc(u['bd_'+r+'_pct'])for r in ('y','u','v','611')],pc(curve(tag,k,'567')['bd_611_pct']),pc(p['bd_611_pct']),p['wins']+'/'+p['clips']])
 s+='''
最后两组 BD-rate 直接以对应方案积分。负数表示节码。Joint24 对 Pulse23 的进一步改善为 LB 0.00209、RA 0.00380 个百分点，分别有 5/7 和 3/4 的序列改善。它还没有超过更早的高收益参考 Split21。每次去掉一片时，Joint24 相对 Current 的 LB 均值在 −3.17201% 至 −2.96851% 之间。表中七片平均超过门槛不代表同名 C 或任意新片源也达到 3%。

### 1.2　时间及单位资源收益

每配置固定 BasketballDrill QP22、BQMall QP27、RaceHorsesC QP32 三个既有工作点。LB 核 2，RA 核 6。相同设备和原始构建条件下，Current、567、Pulse23 和四个新程序各预热一次，七次正式轮换中每个程序在每个顺位出现一次。采用子进程的用户和系统 CPU 秒数之和，先按点取中位数再按点等权。六点均为 Class C，不能外推至整套序列或其它设备。

|实现|LB 时间 %|RA 时间 %|六点时间 %|最慢点 %|相对 Pulse23 %|快于 Pulse23 的配对数|同步删轮范围 %|
|---|---:|---:|---:|---:|---:|---:|---:|
'''
 for k in ['567','Pulse23',*tags]:
  u=clock(k)
  s+=row([k,*[pc(clock(k,c)['time'],3)for c in ('LB','RA','all')],pc(u['worst'],3),pc(u['vs23'],3),u['wins']+'/42'if k in tags else '—',pc(u['low'],3)+'～'+pc(u['high'],3)])
 s+='''
同步删轮范围指相对 Pulse23 的六点平均时间比。该范围反映本批敏感性，没有跨机器统计置信含义。所有计时都使用原生输入与各自冻结的码流。既有点数、帧数、编译条件和时间统计口径不变。

将编码节省取正值 G，时间百分比为 T，固定存储为 B。两列单位收益分别将 G/(T−100) 和 G/B 与同配置同批 567 的对应量相比。追平条件用各自实际收益换算。LB 的计时点仅含 C，收益仍以七片为准。

|实现|配置|单位额外时间收益 %|单位存储收益 %|追平时间 %|追平存储约 B|
|---|---|---:|---:|---:|---:|
'''
 for v in tab24('unit'):
  if v['label']!='567':s+=row([v['label'],v['cfg'],*[pc(v[k],2)for k in ['unitTime','unitROM','goalTime']],f"{float(v['goalROM']):,.0f}"])
 s+='\n'+body('derivation24.md')+body('boundary24.md')+body('practice24.md')
 s+='''## 五　复核与研究判断

### 5.1　开发和历史验证

|实现|开发 LB|开发 RA|历史复核 LB|历史复核 RA|历史 RA 节码点|
|---|---:|---:|---:|---:|---:|
'''
 for name in tags:
  u,v=[pick('bvi_summary',label=name,cfg=c)for c in ['LB','RA']]
  s+=row([name,*[pc(pick('effects',part='short/16',name=name,cfg=c)['payload'])for c in ['LB','RA']],pc(u['vs23']),pc(v['vs23']),v['wins']+'/'+v['n']])
 s+='''
这里用正数表示相对 Pulse23 的新增节省，单位为 Current 文件比特的百分点。开发列使用整数算术载荷，历史列计入真实文件变化。不与 CTC 四点 BD-rate 混算。Joint24 在历史复核中 16 条 RA 流都较好，但绝对变化依然小。该分区只有五个 RA 片源，编码顺序第二个图像均为 CRA，与部分 CTC 参考结构不同。

### 5.2　分帧定位

以下数值为同 QP 文件上相对 Pulse23 的新增节省，按 Current 的计费码量归一，再按片源等权，单位为百分点。按编码顺序划分前两帧与其它帧，按图像类型另作一次划分，不能跨两种划分相加。

|实现|配置|前两帧|其余帧|帧内图像|其它图像|完整窗口|
|---|---|---:|---:|---:|---:|---:|
'''
 for v in tab24('frame_summary'):s+=row([v['label'],v['cfg'],*[pc(v[k])for k in ['start2','later','intra','other','file']]])
 s+='\n'+body('decision24.md')
 put(pub24/'SIR-D6-24.md',s.rstrip()+'\n')
if __name__=='__main__':render()
