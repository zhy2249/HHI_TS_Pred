from report101 import *
def text_tables():
    def s(n):return rows(dir0/n)
    q={(u['method'],u['category'],u['scope']):u for u in s('primary_means.csv')}
    code={p['version']:p for p in s('rom_summary.csv')};state={p['version']:p for p in s('rom_measure.csv')}
    table=['|版本|C|E|七片|三帧开发|三帧异位|32 帧异位|','|---|---:|---:|---:|---:|---:|---:|']
    src=['|版本|Y|U|V|加权|完整片名|','|---|---:|---:|---:|---:|---:|']
    resource=['|档|表数|常规布局 B|压紧 B|编译只读 B|指令 B|状态 B|','|---|---:|---:|---:|---:|---:|---:|']
    for m in methods:
        get=lambda c,sc='CE32':pct(q[m,c,sc]['bd_611_pct'])
        table.append(f"|{m}|{get('C')}|{get('E')}|{get('CE')}|{get('CE','CE3')}|{get('CE','alt3')}|{get('CE','alt32')}|")
        x=q[m,'CE','CE32'];assert x['wins']=='7'
        src.append(f"|{m}|"+val(x)+'|7/7|')
        a=code[m];b=state[m]
        resource.append(f"|{m}|{a['packets']}|{a['plain_bytes']}|{a['packed_bytes']}|{b['compiled_rodata']}|{b['compiled_code']}|{b['per_stream']}|")
    curves={(x['title'],x['method']):x for x in s('primary_titles.csv')if x['scope']=='CE32'}
    titles=['|片名|C1|D1|E1|E2|F2|G1|','|---|---:|---:|---:|---:|---:|---:|']
    for t in TITLES:titles.append('|'+t+'|'+'|'.join(pct(curves[t,m]['bd_611_pct'],3)for m in ['C1','D1','E1','E2','F2','G1'])+'|')
    ref=['|参考|片名数|参考对 Current|E2 对参考|G1 对参考|','|---|---:|---:|---:|---:|']
    rel={(x['reference'],x['method']):x for x in s('direct.csv')}
    for n in ['E4.1','E85-H','E85-M','A0-NT','U3-syntax','U3p-deep']:
        a=rel['Current',n]
        ref.append(f"|{n}|{a['titles']}|"+'|'.join(pct(y['bd_611_pct'])for y in [a,rel[n,'E2'],rel[n,'G1']])+'|')
    qual=['|QP|D1 位差|E2 位差|E2 最差|E2 节省点数|','|---|---:|---:|---:|---:|']
    z={(x['model'],x['qp']):x for x in s('rates.csv')}
    for j in ['22','27','32','37']:
        a=z['E2',j];qual.append('|'+j+'|'+pct(z['D1',j]['rate_mean'])+'|'+pct(a['rate_mean'])+'|'+pct(a['worst'])+'|'+a['wins']+'/7|')
    bs=['|窗口|C1|D1|E1|E2|','|---|---:|---:|---:|---:|']
    b={(x['title'],x['method']):x for x in s('ClassB_curves.csv')}
    for title in ['BasketballDrive','Cactus','RitualDance']:
        bs.append('|'+title+(' 8 帧' if title=='RitualDance'else ' 3 帧')+'|'+'|'.join(pct(b[title,methods[m][1]]['bd_611_pct'])for m in ['C1','D1','E1','E2'])+'|')
    summary=[]
    for m in methods:
        g,k=methods[m];sg=[x for x in s(g+'_segments.csv')if x['scope']=='CE32'and x['name']==k]
        n=sum(int(x['first_delta'])for x in sg);later=sum(int(x['later_delta'])for x in sg)
        z1=[x for x in s('syntax.csv')if x['method']==m]
        total=sum(int(x['events'])for x in z1);test=sum(int(x['tests'])for x in z1)
        assert total==32291633
        summary.append(dict(version=m,events=total,first=n,later=later,net=n+later,signalling=sum(int(x['header_bits'])for x in sg),tests=test,mean_reads=test/total/int(code[m]['arity']),max_reads=max(int(u.split()[1])for u in [(R/profiles[m][0]/profiles[m][1]/f'{i}.code').read_text().splitlines()[0]for i in range(20)])))
    dump(dir0/'usage.csv',summary)
    bid=['|版本|平均读取|最多读取|首帧位差|后续位差|','|---|---:|---:|---:|---:|']
    for a in summary:bid.append(f"|{a['version']}|{a['mean_reads']:.2f}|{a['max_reads']}|{a['first']:,}|{a['later']:,}|")
    return ['\n'.join(u)for u in [table,src,resource,titles,ref,qual,bs,bid]]
def main():
    tbl=text_tables();v=body()
    for i,a in enumerate(tbl):v=v.replace('@'+str(i)+'@',a)
    write(d/'03_results.md',v.strip().replace('；','，')+'\n')
    index('Core','''# E10.1 · 短窗、模型和对照数据

原始重训练 Current，LB_HIGH，QP22/27/32/37，步长 1。统计排除哈希 SEI，另列全文件位数。各分量采用项目 PCHIP 对数码率积分，再逐片作 6∶1∶1 加权。没有补点。模型表和源码包只保留在本机交付目录。

优先查 primary_points、primary_titles、primary_means。各阶段前缀给完整消融。A1 对应 A/pair，C1 对应 C/strong，D1 对应 D/edge，E1 和 E2 为 E/history 和 E/carry，F1 和 F2 为 F/width 和 F/compact，G1 为 G/width。integer_replay 表示仅离线逆过程，replay_decoded 还核对原生帧哈希和样本。主组 CE32 共七片，CE3 和 alt3 为两片，alt32 只含 RaceHorsesC。ClassB 单列。

各 qp 表按一次只把一个 QP 的率失真点替换进参考曲线计算。rates 是单 QP 位差，二者不可相加。segments 首帧已经包括 SPS 差值。families、syntax 记录常规位动作和区间价格，正价格差表示节省。usage 为主组实际访问统计和总位差。direct 包含同窗直接对照及限定范围，legacy 提供参考点。E85-H 仅匹配两片。rom_summary 和 rom_measure 为压紧格式与编译测量，D_menu 的 storage 是分配器当时的初算，最终完整布局见 rom_summary。catalog.json 固定派生数据哈希。''')
    for p in (D/'README.md',D/'results/README.md'):
        insert(p,'main','## E10.1　非时域统一熵编码\n\n'+('[研究与交付](atg_e101/README.md) · [分量和逐点记录](results/atg_e101_20261218/README.md)' if p.parent==D else '[E10.1 实验查询](atg_e101_20261218/README.md)'))
    write(d/'README.md','''# E10.1　非时域统一熵编码

- [算法和作用边界](01_design.md)
- [数学推导与核验](02_proofs.md)
- [短窗验证、存储与比较](03_results.md)

## 验证资料

[逐项数据](../results/atg_e101_20261218/Core/README.md) · [E10 参照](../atg_e10/README.md)
''')
    write(M/'README.md','''# E10.1　数据查询

[短窗主表与全部对照](Core/README.md) · [研究记录](../../atg_e101/README.md)

## 计算口径

三帧、八帧、32 帧与全帧不可混用。无正式全帧实验。
''')
    head='## 2026-12-18 · E10.1　非时域独立熵编码\n\n'
    insert(D/'TS_Predictor_Results_Ledger.md','core',head+'原始重训练 Current，LB_HIGH，C/E 七片各 32 帧，QP22/27/32/37，步长 1。固定路径整数重放和原生解码。各版 28/28 点完整，无补点，B 类另列。\n\n'+tbl[1]+'\n\n[分量、逐 QP、来源和其他窗口](results/atg_e101_20261218/Core/README.md)。')
    insert(D/'TS_Predictor_Experiment_Log.md','core',head+'删除新增时域访问及逐级查表依赖。用同一分数上的整数概率变换和按族批量校准实现八个不同取舍的候选。八位地址获得更高收益且存储较重。C1 初次实验标识错误已排除，冻结版本重新解码核对。\n\n[方法](atg_e101/01_design.md) · [证明](atg_e101/02_proofs.md) · [结果](atg_e101/03_results.md)。')
    for name in ('TS_Predictor_Results_Ledger.md','TS_Predictor_Experiment_Log.md'):
        p=D/name;write(p,p.read_text().replace('最后更新于 2026-12-17','最后更新于 2026-12-18',1))
    sync()
def body():
    return r'''# E10.1　主组、消融与存储开销

## 一　固定路径的直接验证

原始重训练 Current，LB_HIGH，NumSignPred=4，步长 1，QP22、27、32、37。四点分别在 Y、U、V 上用 PCHIP 对数码率积分，合成 $(6Y+U+V)/8$，七片等权。计费位数排除哈希 SEI，同一张表还保留完整文件长度。候选均写入实验 SPS 标识，算术终止、对齐与转义按实际重封装计。无跨集合加和，无补点，不是正式全帧实验。

每版固定路径在 48 个已有点上逐位反解和原生解码，共 1,072 帧次。每个主组点都与原始 Current 码流指纹和重建文件 SHA-256 对照。预测器完全独立地从原行输出新请求，没有叠加 E10 时间模型。独立从视频编码的结果单列，不把本节称为七片全原生重编码。

@0@

@1@

@3@

异位 32 帧只有 RaceHorsesC 128 一个位置，三帧两片也不代表整类。七片都有节省，内容差异依然显著。PartyScene、RaceHorsesC 较弱，BasketballDrill、Johnny 较强。第一帧是帧内图像，样本长度变化会改变冷启动和首帧占比。

@5@

此处按每 QP 的实际位数相对变化逐片等权。另有逐个替换率失真点再积分的 primary_qp.csv。该量与单点位差不同，也不能在四个 QP 上相加。

## 二　哪些操作真正有效

- 概率行。A 组从相同联合条件出发，对三种输出分别重训。单步为 −1.16293%，两半步为 −1.18960%，连续几率平移后量化为 −1.18590%。结果支持用两半步消除原先 99,328 字节的全行查表。误差并未处处消失，个别格点可相差 32 行。模型必须针对新输出训练。
- 选择性跳过。单步在显著性和幅值族完全沿用原行降到 −1.04678%。两族共 14,674,405 次访问，全面跳过付出的损失可见，适合减少单次访问而非一律舍弃。轻量 one 的缩短对照为 −0.98589%，未达到 1%。
- 在线校准。固定 B 高收益档，关闭、逐次、八次、三十二次更新的结果为 −1.33328%、−1.37102%、−1.37045%、−1.36939%。增强偏置的八次方案为 −1.37696%。强度变化改变了状态转移；校准并非无损省略。逐次与八次的差很小，不能据此断言差异显著。
- 联合预算。B 的平均读取预算按 23、12、6、3 次设置，静态结果分别为 −1.33328%、−1.21064%、−1.07280%、−0.87190%。D 的四个双预算对照分别为 −1.30827%、−1.22740%、−1.15050%、−1.33390%。D1 取总数上限 350 和拟合平均读取上限 15。对不同预算、反馈规则或位移精度的两个方案不能直接归因于单个结构。
- 同族历史。在相同分组和读取数量下重新生成条件与参数，E1 直接相对 C1、E2 直接相对 D1 的结果见 direct.csv。两对均支持加入较长的同族间隔和上一事件内容。新增状态仅留在本子流。某些语法族贡献下降，不能从总量推出处处有效。
- 地址分辨率。保持高收益档的 564 组读取及相同原始候选轴，六、七、八位的结果为 −1.43038%、−1.47451%、−1.50530%。每增加一位，原始行长度翻倍，净增量缩小。G1 说明 1.5% 在这组短窗内可达，但还需计入实际存储、延迟与功耗。没有继续不加约束地扩大表。

### 同一窗口的前代对照

@4@

其中 E85-H 仅有 RaceHorsesC 和 FourPeople 两片 32 帧四点匹配，单独列出。其余为七片。列“对参考”一律拿该旧方法的实际码率和质量作分母重算。A0-NT 为 E10 的 PHSFAK 原生可解联合诊断版。U3 syntax 仍读参考块标签。E2 对它只有约 0.0082% 的平均优势，且仅 3/7 取胜，适合描述为接近。U3p deep 的时域收益仍明显，留作独立储备。与 E85-M 相比，E2 无需四级大历史修正表和概率行表，跨语法仍可共享相同运算。不能由此推断在所有内容或相同硬件上都更快。

## 三　资源及硬件含义

@2@

单位均为字节。常规布局按每个判据两项 16 位、所有实际单元的有符号字节表、1,362 项族索引、21 个族起始位置和 8 字节标识头计。A1 的原始估算 24,418、D1 的分配器初算 32,182 等值没有计入同等完整的首部，以本表为准。压紧布局包含第 2 卷的全部索引、原点及位宽描述，并逐单元核验全部可达地址。编译只读和指令分别统计当前编译器生成的 E101Engine 翻译单元的只读节和代码节。软件将判据编入指令，并未部署压紧 ROM。不同存储表示不应相加或彼此替代。表中也未把公共编解码指令、栈上临时量和程序峰值 RSS 算作固定模型。

每个子流动态状态按本机 `sizeof(State)` 计，包含视图、观察摘要、四步语法后缀、激活的在线误差与同族记忆。E 系列新增 176 字节。E1 和 E2 的 968 字节低于 1 KiB，同时存在的独立子流需要各自状态。额外参考图片存储为零。程序另有 SPS 的一个模式字段。完整版本从未引入 E10 的标签图、像素梯度、运动场配准或参考帧结构存储。

@7@

平均按主组 32,291,633 个常规事件计算。每次读取至多 $w$ 个比较，读取一个 8 位值。最宽的 G1 最多 256 次比较和 32 个表项。若有足够并行端口，32 项可用五层加法树归约。地址互相不依赖，新的整数行映射也不需要一次串行概率表查找。相反，原算术区间、先前真值的移位历史、最近同族访问及周期间发布依旧有反馈。八次只延迟慢变量的发布，每个有效事件的误差和点积仍要累加。最宽版需要两步各两次乘法，动态版本还有可信度和误差乘法。源字段读入、移位、截断及比较的开销没有在“读取”列中消失。软件中的分支和缓存失配与硬件端口成本也不相同。

空间边界扫描只访问合法左侧、上侧同图邻块，随着边长和邻块碎片数增加。每次成功处理一个接触段至少前进一个分量样点，某矩形宽高 $W,H$ 时至多处理 $W+H$ 个成功段。无法继续的边各至多一次终止检查。这一工作发生在划分节点，不宜并入每个 bin 的常数成本。两阶段流水可先形成几何、历史和系数可用性，再取表、归约、修正并驱动算术引擎。最坏吞吐率和工艺面积仍需 RTL 或门级评估，不给出未经测量的每周期 bin 数。

## 四　B 类留出检查

@6@

三档位置分别为 192、96、256，QP22、27、32、37。BasketballDrive 与 Cactus 各 3 帧，RitualDance 8 帧。四个候选共 48 条码流、224 帧次，原生解码核对哈希及重建文件。只在 C/E 模型冻结之后使用历史 B 类输入，没有把 B 用于训练或排序。两个三帧片名的 E1 平均 −1.00713%，E2 平均 −0.95174%。不同长度不合并。F 和 G 本轮未在 B 类扩展，BQTerrace、MarketPlace 未测。

## 五　样本、失败和复算

原实验记录的 C1 第一次手填 SPS 标识与 frozen 清单不匹配，在 SPS 解析时被拒绝。修正为从清单取 0x7406，原错误版隔离，所有数值来自通过复核的版本。A 的单步和两半步、B 菜单、C 校准、D 调度、E 历史、F 和 G 宽度共 45 个研发对照见 [查询资料](../results/atg_e101_20261218/Core/README.md)。未生成对应原生程序的中间行仅作离线比较。

## 六　脚本需求交接单

1. 轮次与源码　test_ATG_E101，codex/atg-e101，冻结快照 versions/各编号/HHI。
2. 方法与顺序　原始 Current，A1、C1、D1、E1、E2、F1、F2、G1 独立程序，JVET_BJUT_ATG_E101=1。
3. 对照与通道　e25ebd6 的重训练 Current，身份见 Core/identity.json。无服务器队列任务。
4. 测试矩阵　LB_HIGH，C/E 七片 32 帧四点。B 类分开检查。
5. 程序与产物　核对版本、SPS、计费位、PSNR、样本及 CPU，正常编解码器和分析器均须构建。
6. 写表与回传　全部明细和局限随资料包交付。
7. 本轮验收　仅本地短窗，不发起正式实验。'''
if __name__=='__main__':main()
