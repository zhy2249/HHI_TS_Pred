from results102 import *
def scenario():
    data=rows(fin/'time.csv');clk=rows(fin/'clock.csv')
    def find(tag,grp='overall',b='matched'):
        return next(x for x in data if x['version']==tag and x['benchmark']==b and x['group']==grp)
    def ratio(t,b='matched',g='overall'):
        return float(find(t,g,b)['ratio'])
    def sec(t,b='matched',g='overall'):
        return float(find(t,g,b)['active'])
    def row(w,v,group='overall',b='matched'):
        x=find(v,group,b)
        return [w,val(x['active'],3),*[val(x[k])for k in ('ratio','round0','round1','unweighted','maxpoint')],x['over107']]
    def matrix(tags,b='matched'):
        return tab(['版本','CPU 秒','总比 %','轮一','轮二','点均','最慢','超 107'],[row(x,x,'overall',b)for x in tags])
    z=find('W1')
    items=rows(fin/'per_point.csv')
    seq=['Current','W1','W1_0','U1','U2','V2','V3','E101']
    text=r'''# 时间、稳定性与实际边界

## 测量设计

WSL 内的 Intel Core i7-12700KF，12 个可见逻辑处理器。固定解码核 4。在主编码、编译和重建任务完成后执行，检查高负载进程，启动前等待负载下降。原重训练 Current 使用已核验的独立二进制；候选没有引入 CC-SAO、ALF、划分网格或其他公共提速。核对编译定义、SIMD、Release、GCC 优化与语言标准，关键选项一致。实际二进制哈希、工作树身份和配置摘要均保留。

每个序列、起点、帧数和 QP 组成一层，第一轮按固定散列轮换程序起点，第二轮反转点次序和同点程序顺序。每次单独启动真实解码器，无重建文件写盘，保留 MD5 验证。系统 `wait4` 的用户与系统 CPU 秒数相加，包含程序启动开销；程序内报时另列。每点两轮合计后取比。主汇总为全部候选秒数除以同轮全部 Current 秒数。另列各点比值算术平均、逐片、逐 QP 和最慢点。该时间权重与 BD-rate 的片名等权定义不同。

每个同点同轮程序齐全、正反顺序匹配，并核对码流指纹、核心号与帧数。主对照共 448 次，7 片 × 4 QP × 2 轮 × 8 程序。`E101` 为 E10.1 E2；后缀 `_0` 是同程序解 Current 流的回退路径。时间参考始终是独立 Current。W1 和其他非等价候选使用各自的真实码流，重建与锚点一致。

'''+matrix(seq)
    text+=f"""
W1 主对照为 {val(sec('W1'),3)} / {val(sec('Current'),3)} 秒，比例 {val(ratio('W1'),3)}%。相对本程序回退路径是 {val(100*sec('W1')/sec('W1_0'),3)}%。相对 E10.1 E2 直接少用 {val(100*(1-sec('W1')/sec('E101')))}% CPU，相对 V3 少用 {val(100*(1-sec('W1')/sec('V3')))}%。回退路径快慢不用于修正主分母。若以 102% 为目标，主对照还差 {val(ratio('W1')-102,3)} 个百分点。

## 内容差异

下表为同一 28 点矩阵的分组耗时比。更细的秒数、两轮、异常点和峰值 RSS 见 `Final/per_point.csv`、`time.csv` 和 `clock.csv`。

"""
    labels=['W1','W1_0','U1','U2','V2','V3','E101']
    text+=tab(['分组','基准秒',*labels],[(g,val(sec('Current',g=g),2),*[val(ratio(t,g=g))for t in labels]) for g in ['C','E',*TITLES,'22','27','32','37']])
    text+='\nW1 各点两轮合计相对 Current 的百分比，逐片剔除值使用其余六片的合计秒数。\n\n'
    pts=[x for x in items if x['benchmark']=='matched' and x['version']=='W1']
    def drop(t):
        q=[x for x in pts if x['title']!=t]
        return 100*sum(float(x['active'])for x in q)/sum(float(x['current'])for x in q)
    text+=tab(['片名','22','27','32','37','剔除后'],[(n,*[val(next(x['ratio']for x in pts if x['title']==n and x['qp']==q))for q in ('22','27','32','37')],val(drop(n),3))for n in TITLES])
    edges=[float(x[BD[-1]])for x in rows(top/'primary_curves.csv')if x['scope']=='CE32' and x['method']=='W1']
    assert len(edges)==7
    leave=[(sum(edges)-v)/6 for v in edges]
    text+=f"""
W1 的 28 点比例中位数为 {val(z['median'])}%，最慢点 {z['worst'].replace('_',' ')} 为 {val(z['maxpoint'])}%。{z['over105']} 点超过 105%，{z['over107']} 点超过 107%。逐片剔除时，耗时范围为 {val(z['leave_min'],3)}% 到 {val(z['leave_max'],3)}%，对应短窗 BD-rate 范围为 {pct(min(leave))} 到 {pct(max(leave))}。这些是确定性敏感性试验，没有独立同分布或置信区间的含义。7 个片名和两轮不足以保证换机、换布局、换片名或长片段仍达标。

## 补充工作点和早期对照

压力组固定取 RaceHorsesC、FourPeople 各自 QP22 与 37，共四点，每点 32 帧。再跑两轮 12 程序，共 96 次。本组开启与回退均使用本组独立 Current 作分母。W1 回退已覆盖主矩阵，本压力组未重复。额外列出四点中最慢的候选比。P2 为早期对照，没有混入主矩阵。
 
"""
    text+=tab(['方法','开启秒','回退秒','开启 %','回退 %','最慢 %'],[(t,val(sec(t,'stress'),3),'—'if t=='W1'else val(sec(t+'_0','stress'),3),val(ratio(t,'stress')),'—'if t=='W1'else val(ratio(t+'_0','stress')),val(find(t,b='stress')['maxpoint']))for t in ['W1','U1','U2','V2','V3','P2']])
    text+=f"""
本组 Current 合计 {val(sec('Current','stress'),3)} 秒。早期 pilot 另有 80 次同核检查，不能合并进主矩阵。K0 原始状态与 K1 压缩状态的码流相同；该组 CPU 比例分别为 {val(ratio('K0','pilot'))}%、{val(ratio('K1','pilot'))}%。恢复所需控制和写操作抵消了缓存行的潜在价值。软件未节省对象字节，故未把可恢复性直接当作加速证据。

## 等价实现复查

W2 将 W1 的地址表达式按预算与族分别编译，令编译器只加载该族所需的视图字段。与 W1 共用 0x5d01，参数、累加顺序、概率行、更新相位及比特语义不变。仍使用原版公共解码模块。用经过核验的相同 W1 码流再对照 Current、W1、W2、W2 的原始语法回退，同样取 28 点两轮 224 次。W2 的 48 条输入指纹、逐帧 MD5 及原始重建 SHA-256 均需与 W1 相同。

"""
    text+=matrix(['Current','W1','W2','W2_0'],'specialized')
    p=ratio('W1','specialized');q=ratio('W2','specialized')
    text+=f"""
本组 W1 复测为 {val(p,3)}%，W2 为 {val(q,3)}%，相对同轮 W1 的时间变化为 {pct(100*(q/p-1))}。本组与主对照的绝对秒数和回退路径各自列出，不跨组合并挑选。程序布局、频率变化及缓存可能影响细微差别。W2 是等价实现试验，压缩结果只引用 W1 一次。

## 编码端与构建

同核 11 上合成两帧 256×256、QP37，先顺序后逆序，关闭额外统计，16 次均重新编码、解码。主干 RDO 未启用候选，因此此处只筛查编码开销，绝不用于给出真实视频总体时间结论。独立位置实际内容的进程检查点、并发与恢复会影响计时，原始记录在 `native_points.csv` 中保留并排除出下表。

"""
    text+=tab(['方法','轮一秒','轮二秒','合计秒','相对 %','峰值 KiB','计费 bit'],[(x['version'],*[val(x[k],3)for k in ['t0','t1','sec','ratio']],x['maxrss'],x['bits'])for x in rows(fin/'enc.csv')])
    text+=r'''
宏关闭版和 W1 运行时关闭版均与 Current 逐字节相同。编码器、解码器和分析器重建一致。独立 ZIP 在另一绝对路径执行全工程构建，二进制指纹与冻结构建有差异。已逐文件检查相同源清单，解包后的两种解码器复核真实三帧重建，再用合成两帧复核重编码字节和样本。未断言不同编译环境下程序文件逐字节可复现。
'''
    write(d/'05_timing.md','\n'.join(q.rstrip()for q in text.splitlines())+'\n')
if __name__=='__main__':scenario()
