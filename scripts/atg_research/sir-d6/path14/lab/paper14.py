from fourteen import *
def rows(v):return '\n'.join('| '+' | '.join(str(k)for k in l)+' |' for l in v)
def make():
 tv={(r['cfg'],r['name']):r for r in tab14('cpu_summary')}
 value={(r['cfg'],r['name']):r for r in tab14('relative')}
 def f(v,k,d=2):return f'{float(v[k]):.{d}f}'
 keys=['Current','567','PrismS','Index','Rank']
 def header(k):
  a=tv['all',k]
  return [k,f(tv['LB',k],'pct'),f(tv['RA',k],'pct'),f(a,'pct'),f(a,'vsPrismS'),f(a,'worst'),int(value['LB',k]['fixed']) if k!='Current'else 0]
 def ratio(k,cfg):
  a=value[cfg,k]
  return [cfg,k,f(a,'bd_ref',5),f(a,'cpu_eff'),f(a,'size_eff'),f(a,'cpu_cap'),int(float(a['size_cap']))]
 body=(lab14/'body14.md').read_text().strip()
 names=[('write','历史写回'),('core','向量点积与历史写回'),('node','节点公共向量'),('online','在线校准'),('bank','任务仿射'),('route','路径更新'),('center','编号均值'),('spatial','空间传递'),('move','条件读出偏移'),('Axis8','末端八维读出')]
 def matrix(k,n):
  def v(tbl,c,key,d):return f(next(r for r in tab14(tbl)if r['drop']==k and r['cfg']==c),key,d)
  return [n]+[v('nominal',c,'loss',5)for c in ('LB','RA')]+[v('times',c,'percent',2)for c in ('LB','RA')]
 body=body.replace('{{isolate}}',rows(matrix(k,n)for k,n in names)).replace('{{variants}}',rows([[k,x['full'],f(x,'lb'),f(x,'ra'),f(x,'ratio')]for k,x in zip(['PrismS','有符号舍入与差量复用','SIMD 末端','两项计算合并','只用位图','Rank','只用短索引','Index'],tab14('shape_summary'),strict=True)]))
 start=f'''# SIR-D6-14　PrismS 的等价计算与压缩布局

## 一　同码流测量

以 SIR-D6-13 冻结的 PrismS 为基础，保留相同概率和状态演化。两套布局使用同一条旧码流。压缩率引用已完成的 PrismS 对 Current 短窗四点结果，LB 七片为 −3.00458%，RA 四片 C 为 −2.08282%。本轮只做实现比较，没有新增编码收益或新增四点曲线。

**Index** 的原生解码时间为 Current 的 {f(tv['all','Index'],'pct')}%，**Rank** 为 {f(tv['all','Rank'],'pct')}%。两者相对同批 PrismS 分别为 {f(tv['all','Index'],'vsPrismS')}% 与 {f(tv['all','Rank'],'vsPrismS')}%。Rank 省去 18,082 B，Index 省去 8,436 B。两者的完整算法成本仍高于 567 同等单位收益对应的预算。

| 实现 | LB 解码 % | RA 解码 % | 六点均值 % | 对 PrismS % | 最差点对 Current % | 固定 B |
|---|---:|---:|---:|---:|---:|---:|
'''+rows(header(k)for k in keys)+'''

同核 CPU 时间，首轮预热后每个程序在五个顺位各一次，同一点中位数比再等权。LB 绑核 2、RA 绑核 6，分别用 BasketballDrill QP22、BQMall QP27、RaceHorsesC QP32。每次核对码流与解码器 SHA-256、身份和逐帧重建哈希，180 次共 5,850 帧。只复用已授权六个工作点，两版的 44 条原短窗没有再次全部解码。时间波动、逐轮和逐点见附表。没有更改通用滤波器、参考程序和原有编码决策。固定 B 指相对 Current 的完整模型紧凑口径，包含 567 和共享的全部额外表。只计常驻参数，不把实验包中的重复文件和可执行文件当成单模型。

'''
 end='''## 四　算法还需要改变什么

| 配置 | 实现 | 引用 BD-rate % | 单位额外时间效率 % | 单位固定存储效率 % | 等效率时间上限 % | 等效率存储上限 B |
|---|---|---:|---:|---:|---:|---:|
'''+rows(ratio(k,c)for c in ['LB','RA']for k in keys[1:])+'''

同配置内以 567 为 100%。效率是平均节码量与额外解码时间或固定模型的比值，单位额外时间以相对 Current 的超出部分计算。预算按已有收益和本批实测 567 反推。受测工作点只有 3 个片名，不能外推全帧。

精确共享只能消除一部分冗余。即使把两个地址表都当作免费，本轮保留下来的两块向量本身已经需要 64,896 B，超过 LB 的整套预算。该观察只约束未改变行精度、仅做完全相同行去重的实现。进一步压缩应让同一个低维方向同时决定读出和历史状态写回，在拟合时直接约束表示成本及更新频率。优先检查面对相同可恢复信息时能否合并均值跟踪、任务校准与末端修正的统计，避免单独取消写回造成严重损失。尚未核验这种重训结构的收益。

## 五　脚本需求交接单

- 轮次 `sir-d6/path14`，PrismS 0xD65D 保持不变。程序 Read14Index 和 Read14Rank，原生对照 Current、567、Read13 PrismS。`fixed.json` 登记冻结身份。
- `fold14.py` 生成布局，`proof14.cpp` 核验地址和预测值。`make14.py` 复用前期 567 原生编译宿主和 Read13 接入对象。恢复基线运行原始 Current 和原流。
- `clock14.py` 读取 SIR-D6-13 `panel.csv` 中已有的 6 个计时点。LB 32 帧和 RA 33 帧，原码流不改。`result14.py` 产出 `measured.csv`、`cpu_summary.csv`、`relative.csv`。四点和逐 QP 资料沿用 SIR-D6-13。未启动新视频编码、正式全帧、服务器或 DQ8。
'''
 put(pub14/'SIR-D6-14.md',start+body+'\n\n'+end)
if __name__=='__main__':make()
