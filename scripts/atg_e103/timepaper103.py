from results103 import *
def timing():
    data=rows(fin/'time.csv');clk=rows(fin/'clock.csv')
    def find(tag,grp='overall',b='matched'):
        return next(x for x in data if x['version']==tag and x['benchmark']==b and x['group']==grp)
    def ratio(t,b='matched',g='overall'):return float(find(t,g,b)['ratio'])
    def sec(t,b='matched',g='overall'):return float(find(t,g,b)['active'])
    def matrix(tags,b='matched'):
        out=[]
        for n in tags:
            x=find(n,b=b)
            out.append([n,val(x['active'],3),*[val(x[k],3)for k in ('ratio','round0','round1','unweighted','maxpoint')],x['over105']])
        return tab(['版本','CPU 秒','总比 %','轮一','轮二','点均','最慢','超 105'],out)
    pts=rows(fin/'per_point.csv')
    def leave(t):
        z=find(t);return [t,*[val(z[k],3)for k in ('median','minpoint','maxpoint','leave_min','leave_max')],z['worst'].split('_')[1]+' Q'+z['worst'][-2:]]
    counts=Counter(x['boot']for x in clk)
    version=['Current','W1','C1_0',*ship]
    text=r'''# 同核时间、波动与收益代价

## 测量设计

处理器为 Intel Core i7-12700KF，WSL 可见 12 个逻辑处理器。Release 采用 GNU C++17、`-O3` 与 SSE4.1。原始 Current 和 W1 使用独立冻结的程序，核对每个测试程序和输入指纹。关闭无关公共优化。没有从 CC-SAO、ALF、公共滤波及划分计算中挪用时间收益。

主计时固定逻辑核 4，等待原生编码、统计与构建完成，检查高负载任务并在空闲后开始。每个点每天然顺序轮换不同程序起始位置，下一轮反转内容与程序顺序。每点同轮使用相同起点、QP 和帧数。全程运行原生 DecoderApp，不输出大幅面重建文件，保留 SEI 核验。独立正确性环节另行落盘逐样本验证。CPU 秒取子进程 `wait4` 的用户加系统时间，含启动，程序内秒数、RSS、轮次、启动顺序和引导标志另存。短窗无法排除频率、宿主调度及代码布局的影响。

以序列和 QP 的同点同轮为一个完整对照组，要求每个程序有一条记录且进程处于同次系统启动。若系统中断，已核验整组保留，不完整组重新测量。主表每种程序共解码 1,792 帧次。按全部候选 CPU 秒之和除以同组原始 Current 秒之和，另列每点两轮合并比率的算术平均。点均、总比和 BD-rate 片名等权各有不同的分母。

## 主组 28 点正反序

560 次原生解码。`C1_0` 是 C1 程序回退解原始语法，单独列出。候选均解自己的流，工作量为相同的 32 帧、相同语法决策和相同重建。

'''.replace('每个点每天然顺序轮换不同程序起始位置','每个点按固定规则轮换程序起始位置')+matrix(version)
    text+=f"""
C1 对其自身回退路径为 {val(100*sec('C1')/sec('C1_0'),3)}%，对同轮 W1 的时间变化为 {pct(100*(sec('C1')/sec('W1')-1))}，D1 对 W1 为 {pct(100*(sec('D1')/sec('W1')-1))}。不使用回退程序替换正式分母。将时间和主窗相对 Current 的压缩率放在一起，得到下表。

"""
    mm=rows(top/'compare_means.csv');stored={x['version']:x for x in rows(top/'rom/summary.csv')};abi={x['version']:x for x in rows(top/'rom/measure.csv')}
    def value(t,ref):return float(next(x[BD[-1]]for x in mm if x['method']==t and x['reference']==ref and x['category']=='CE'))
    text+=tab(['版','对 Current','对 W1','时间 %','定长 B','动态 B','四项同时'],[(t,pct(value(t,'Current')),pct(value(t,'W1')),val(ratio(t),3),stored[t]['flat'],abi[t]['per_stream'],'是'if value(t,'Current')<=-1.2 and ratio(t)<=102.5 and int(stored[t]['flat'])<=8192 and int(abi[t]['per_stream'])<=384 else '否')for t in ship])
    text+='\n### 分组耗时比\n\n'
    groups=['C','E',*TITLES,'22','27','32','37']
    text+=tab(['组','基准秒','W1',*ship],[(g,val(sec('Current',g=g)),*[val(ratio(t,g=g))for t in ['W1',*ship]])for g in groups])
    text+='\n### 逐点与去除单一片名的稳定性\n\n'
    text+=tab(['版','中位','最低','最高','剔除最低','剔除最高','最慢点'],[leave(t)for t in ['W1',*ship]])
    text+='\n两轮每点 CPU、与基准之比、顺逆序及全部点级变动见 `Final/per_point.csv`、`time.csv`。逐一删除一个标题再按其余六片总秒数重算。这个区间描述内容敏感性，没有独立抽样的置信解释。\n\n'
    for t in ['C1','D1']:
        cr=[float(x[BD[-1]])for x in rows(top/'primary_curves.csv')if x['scope']=='CE32'and x['method']==t]
        sample=[(sum(cr)-x)/6 for x in cr]
        text+=f"{t} 逐片删除后的主窗 BD-rate 范围为 {pct(min(sample))} 至 {pct(max(sample))}，最慢时间为 {val(find(t)['maxpoint'])}%。\n\n"
    text+=r'''## 代表性工作点与回退

RaceHorsesC 起点 32 和 FourPeople 起点 96，各取 QP22、37，每点 32 帧，正反序各一次。压力组 15 程序共 120 次解码，C1 的回退包含在主矩阵，其他六版另设关闭对照。这里的平均值只代表四点。

'''
    text+=matrix(['Current','W1','C1',*[x for t in ship[1:]for x in [t,t+'_0']]],'stress')
    text+='\n早期探路包含同样四点。pilot 与 budget 在不同轮次分别有 32 和 64 次解码，以下列出各自总秒数和本组分母。B3 因派生字段别名保留为依赖诊断，不能归入严格去反馈组。\n\n'
    text+=tab(['实验','版','总秒','基准秒','比例 %'],[(b,x['version'],val(x['active'],3),val(x['reference'],3),val(x['ratio'],3))for b in ['pilot','budget']for x in data if x['benchmark']==b and x['group']=='overall'])
    text+=r'''
## F1 等价执行试验

在观察到成本主要受实际调用影响后，针对 D1 的部署路径独立设计 F1。先把 $[0,65535]$ 限幅移出仅有终端阈值比较的表达式，因为对 $0\le t<65535$ 有 $\operatorname{clip}(x)\le t$ 当且仅当 $x\le t$。对非负整数年龄，位长不超过 $u$ 等价于小于 $2^u$。三位权值从位偏移 $3i$ 开始，最低字节余数至多 7，两字节窗口能完整覆盖。把预算入口放入头文件以便内联。地址集合、得分顺序、概率行和更新方程保持一致。

按 D1 的同一批码流解码，48/48 点与原重建相同。合成双帧实际发码字节相同，普通解码器和分析器均重建一致。F1 与 D1 共用标识。额外的完整中短窗计时为 28 点 × 2 轮 × 4 个程序，单独以本组 Current 为分母。

'''
    text+=matrix(['Current','D1','F1','F1_0'],'equivalent')
    v=json.loads((fin/'F1_version.json').read_text())
    text+=f"""
生成器在两档展开代码中消去 {v['terminal_clips']} 个终端限幅、{v['ages']} 个位长声明。相对同轮 D1 的时间变化为 {pct(100*(sec('F1','equivalent')/sec('D1','equivalent')-1))}。F1 独立对 Current 为 {val(ratio('F1','equivalent'),3)}%。与主组对比时应同时看原 D1 的复测波动，不能将同码流的不同执行结果当成新的压缩增量。

## 编码端与构建

固定逻辑核 11，256×256、两帧合成图案、QP37，第一轮正序，第二轮倒序。11 个版本含独立原版、W1 和控制组，共 22 次。数据只用于排查编码器开销。真实视频新位置任务包含并发、检查点和恢复，保留每点的原始用时记录，排除出以下横评。

"""
    text+=tab(['程序','轮一秒','轮二秒','合计秒','比例 %','峰值 KiB','计费位'],[(x['version'],*[val(x[k],3)for k in ['t0','t1','sec','ratio']],x['maxrss'],x['bits'])for x in rows(fin/'enc.csv')])
    text+=f"""
编译关闭版与运行时关闭版在此图案上均逐字节回到 Current。解包重建 C1 再次发码并匹配冻结样本，程序路径变化可导致二进制哈希不同。全部计时共 {len(clk):,} 条解码记录，覆盖 {len(counts)} 次系统启动，各批数据保留原始标志。候选率失真搜索保持原估计，编码端结论限于所测负载。
"""
    write(d/'05_timing.md',text.strip()+'\n')
if __name__=='__main__':timing()
