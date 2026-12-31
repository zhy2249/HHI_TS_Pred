"""Resource accounting and slice-level sanity checks."""
from paper104 import *
def run():
    import numpy as np
    parent=top/'rom'
    hu=lambda file:{x['version']:x for x in rows(parent/(file+'.csv'))}
    hw=hu('summary');sw=hu('measure')
    groups=rows(top/'families.csv')
    all0=groups+rows(top/'prior_families.csv')
    aa={(x['version'],int(x['group'])):x for x in all0}
    abc=[]
    for sc,k,n,p in sources(PRIMARY):
        path=R/'quad/trace'/k;meta=json.loads((path/'result.json').read_text())
        z=np.fromfile(path/'records.bin','u1').reshape(-1,36)
        assert len(z)==meta['points'] and int(z[:,0].min())==1 and int(z[:,0].max())==n
        geom=z[:,14:16]
        attempts=((geom>0)&(geom<9)).sum(axis=1);ok=(z[:,8:10]>1).sum(axis=1)
        assert int(ok.sum())==meta['contacts']and np.all(attempts>=ok)
        abc.append(dict(case=k,nodes=len(z),probes=int(attempts.sum()),success=int(ok.sum()),two=int((attempts==2).sum()),max=int(attempts.max())))
    dump(parent/'queries.csv',abc)
    n=sum(x['nodes']for x in abc);calls=sum(x['probes']for x in abc);hits=sum(x['success']for x in abc)
    b=rows(top/'contacts.csv')
    text='''# E10.4　计算结构、存储与硬件可行性

## 复杂性从哪里来

以 32,291,633 个 C/E 主窗常规事件为分母。计入停用预测的事件。一次读取指一张五位地址表的逻辑行选择。比较数剔除了对输出恒无影响的条件，同一条件跨包重复引用时仍按出现次数计。访问模板按程序实际分支和每帧激活次数汇总，没有将估算次数写成 CPU 性能计数器结果。

'''
    r0=hu('e103_summary');r1=hu('e103_measure');w0=hu('e102_summary')['W1'];w1=hu('e102_measure')['W1']
    runs=[[ 'W1',w0['packets'],206,1716,val(w0['reads_mean']),w0['max_reads'],val(w0['comparison_mean']),w0['comparison_max']]]
    for t in ['C1','D1','E2',*profiles]:
        v=(hw if t in hw else r0)[t]
        runs.append([t,v['packets'],v['fields'],v['tests'],val(v['reads_mean']),v['reads_max'],val(v['cmp_mean']),v['cmp_max']])
    text+=tab(['版本','表数','字段','条件槽','均读','最多读','均比较','最多比较'],runs)
    text+='L1 的 156 个字段追溯到 107 个基础输入槽，涉及 978 种不同谓词。依赖槽的数量不等于信息维数。M4 的字段与谓词分别为 '+hw['M4']['fields']+'、'+hw['M4']['unique']+'。高收益档未减少条件总量。W1 可在部分事件上跳过模型，单看总表数无法解释 CPU 时间。E2 以极低访问数保住了主要结构性收益。K2、M2、L3 在不同计算预算下恢复更多观察能力。\n\n'
    text+='## 各语法贡献\n\n表内为按编码顺序累积的实际整数区间对数费用下降，单位为千 bit。每一项用旧、新路径各自的当前区间做比较，包含继承的区间差异。它可以描述节省集中位置，无法等同于独立删除该族后的 BD-rate。末端字节、填充和 SPS 另计。族 0 至 2 是划分，10 包含末位置，12、13 为高密度系数相关族，其他分组以 `Family.h` 的编号范围为准。\n\n'
    text+=tab(['族','事件占比','W1','C1','D1','E2','K2','L1','M4'],[[i,pct(int(aa['L1',i]['events'])/32291633*100,2),*[val(float(aa[t,i]['price'])/1000,2)for t in ['W1','C1','D1','E2','K2','L1','M4']]]for i in range(20)])
    text+='E2 的主要缺口分布在树划分、部分预测模式和系数决策。末位置仍有较强信号。L1 在族 10、12、13 上的费用下降超过 W1，族 7 等处仍有损失。由于各组的流内相互作用，章四另有等预算删减重训及整流直接积分。\n\n'
    text+='## 模型表示与实装\n\n所有容量单位均为字节。定长逻辑描述每包 14 B 记录五个字段号与阈值、零点和移位，另有 12 B 权值。紧凑描述 CRV 使用变长阈值。实际 C++ 将测试和部分常数写成指令中的立即数。模型只读数据为独立编译的引擎目标文件所有 .rodata 段之和，包括族表、权值和编译器常量。代码列是该目标文件的 .text 合计。另记录完整解码器的二进制大小及静态反汇编指令条目，均不代表逐事件退休指令数。\n\n'
    counts=[]
    for t in ['W1','C1','D1','E2',*profiles]:
        a=w0 if t=='W1'else r0[t]if t in r0 else hw[t]
        v=w1 if t=='W1'else r1[t]if t in r1 else sw[t]
        counts.append([t,a['flat'],a.get('compact','—'),v['static_table'],v['compiled_rodata'],v['compiled_code'],v['per_stream']])
    text+=tab(['版本','定长','紧凑','实装权值','只读段','代码','每子流'],counts)
    text+=r'''
**紧凑布局的可逆性。** 基础头 288 B，含 48 B 配置、78 B 族边界、42 B 包偏移、40 B 短档长度及校准槽、80 B 两档偏置。紧凑版另有 42 B 分族位偏移。令 $F$ 为使用字段数，$b_f$ 为该字段最大阈值的二进制位数，零阈值允许零位。用 8 位保存 $F$，每字段 9 位原编号和 4 位宽度，每个条件 8 位局部编号及 $b_f$ 位阈值。每包另有 6 位零点与指数，以及独立的 96 位权值区。总共 $N$ 包，地址槽编号为 $i$，字节数为

$$
330+\left\lceil(8+13F+6N+\sum_i(8+b_{f_i}))/8\right\rceil+12N.
$$

依次回读字典、族起止位置、参数和每个权值。程序逐项与原代码表对比。使用相同的观测语义与整数算子，压紧后无量化变化。逻辑头定义必要选择量，观测和舍入的固定运算由规范给出，不能把一整套 C++ 对象文件或门级电路都算作 8 KiB。L1 的 8143 B、M4 的 7899 B 满足紧凑描述目标，而展开为定长时分别为 9284 B、8972 B。变长描述若在逐 bin 阶段解压会引入字典和边界依赖。硬件可在配置期展开，但须承担展开寄存器或布线。没有证明包括这些资源的多端口实现也能限定在 8 KiB。

**软件访问。** J、K 版按 3 位连续排列。L、M 版把部分密集语法的值预先移位展开为单字节，其他包读取相邻 4 字节并提取目标三位。最后保留 3 字节安全填充。展开方式只改变读取，不改变逻辑权值。每个语法族究竟使用哪种布局由各版本 `version.json` 的 `direct` 指定。族表在软件中为 1362 B。M 版还将仅作阈值比较的裁剪与位长比较化成等价不等式，按需要从当前状态中直接取值。所用阈值合法且小于 65535，因此 $\operatorname{clip}_{[0,65535]}(x)\le t$ 与 $x\le t$ 等价。对于 $y\ge0$，其零取零的二进制位数不超过 $t$ 等价于 $y<2^t$。

'''
    calls0=[]
    for t in profiles:
        v=json.loads((R/t/'version.json').read_text())
        direct=set(v.get('direct',[]))
        g0=[int(aa[t,i]['packets'])for i in range(20)]
        total=sum(g0);N=int(hw[t]['regular'])
        assert total==int(hw[t]['reads']) and N==32291633
        amt=sum((1 if i in direct else 4)*x for i,x in enumerate(g0))
        gw=rows(parent/(t+'_groups.csv'))
        mx=max((1 if int(x['group'])in direct else 4)*int(x['count'])for x in gw)
        calls0.append(dict(version=t,cell_bytes=amt,cell_bytes_per_bin=amt/N,peak_bytes=mx,static_insns=sw[t]['disassembly'],decoder_text=sw[t]['decoder_text'],decoder_rodata=sw[t]['decoder_ro'],image=sw[t]['decoder_file']))
    dump(parent/'loads.csv',calls0)
    text+=tab(['版本','均载入 B','峰值 B','静态指令','解码器代码 B','解码器文件 B'],[[q['version'],val(q['cell_bytes_per_bin']),q['peak_bytes'],q['static_insns'],q['decoder_text'],q['image']]for q in calls0])
    text+='表内载入字节是当前小端实现对权值的源码级宽度合计，未含额外字段读取、缓存行放大和代码流取指。一次逻辑行读取与一次外部存储器事务没有固定比例。\n\n'
    text+='## 动态量与邻域访问\n\n'
    text+=tab(['版本','视图','邻块证据','分族历史','公共历史','6 个校准器','整个状态'],[[t,sw[t]['view'],sw[t]['evidence'],sw[t]['trail'],sw[t]['past'],6*int(sw[t]['moment']),sw[t]['per_stream']]for t in ['J1','K2','L1','L3','M1','M2','M4']])
    text+='状态总量是 `sizeof(State)`，包括模式、局部摘要、校准选择器和对齐填充。与禁用构建的实际二进制编解码对象大小差逐版相等。每上下文的原始概率对象仍为 12 B，没有删除原状态。额外 SPS 结构为 8 B，每个 CABACWriter 多一个 8 B 指针。临时观察对象类型为 58 B，是否物化由编译器决定。编码侧另有每递归层的影子记录和一次临时节点预测对象，均不驻留在解码子流中。未增加跨帧辅助存储或独立行缓存。\n\n'
    text+='28 个主窗在 '+f'{n:,}'+' 次划分入口中实际尝试 '+f'{calls:,}'+' 次第二邻块查询。其中 '+f'{hits:,}'+' 次取得可用的额外接触，平均 '+val(calls/n,4)+' 次查询/节点，最大 '+str(max(x['max']for x in abc))+' 次。首个邻块由原上下文推导给出。这是轨迹观察计数，搜索的重复访问另计。\n\n'
    text+=r'''## 串行依赖与标准化风险

- 原上下文编号与候选观察可并行准备。所有本轮正式版的地址都不需要本次原有效概率行，亦未直接读取紧邻 bin 的真值标签。原上下文编号仍可受语法分支影响，名义概率有同上下文的读后写入依赖。保存上一行和历史编号的路径也仍需前一事件。不能据此声称相邻符号独立。
- 带族时钟的版本保存编号与模 256 时间戳，每次按时钟另检查一条槽。真实年龄到 192 后至多再等 31 步即被压到 192，早于回绕。所有有效年龄判断的阈值至多 190，位长判断至多 7，因此未改变真值。空槽由编号零识别。对应硬件有本族写入与轮询槽写入的端口冲突，需要同地址合并或分时处理。
- 理想的完全并行实现可让同族谓词同时比较，每个地址读取一次权值，再走平衡加法树。最宽 40 个地址需要约六级二输入加法和相应并行带宽。若只有 $p$ 个独立读端口，即使没有冲突也至少需 $\lceil b/p\rceil$ 轮访问。该下界只针对直接查表实现。预译码、复制和多 bank 设计均需计入资源。
- 行映射只需一个可变乘积，活跃校准另有方向乘积，CABAC 本身的区间乘法仍在。角点、尺寸、频带可在块级准备。两次合法接触有先后关系。末位置依赖已解码邻块首 TU，硬件若不保留这些元数据可能需要额外重排或片上缓存。零新增软件行缓存不等价于芯片零成本。
- 每个实际子流重置新增历史。WPP 与 Tile 的两帧合成图通过对照，但没有覆盖所有切片布局、并发线程、随机接入点、色度格式和变换工具组合。实验 SPS 扩展需要标准化分配，新流不能交给未扩展的解码器。对完整硬件吞吐和时钟频率不作保证，未做 RTL 综合。

固定模型的价值在可以冻结、逐项复算及给出确定的最坏计算量。要发展为单项提案，还需要更小的高频路径、跨训练集复现、位精度与配置期展开规范，以及独立软件和实际多端口实现验证。'''
    write(d/'05_hardware.md',text.strip()+'\n')
    seal(top,dict(cases=sha(R/'cases.csv'),baseline=sha(R/'identity.json'),model=sha(R/'independent/freeze_L1.json')));sync()
if __name__=='__main__':run()
