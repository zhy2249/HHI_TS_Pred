from paper104 import *
def perf(complete=True):
    a=rows(fin/'time.csv');main={q['version']:q for q in a if q['benchmark']=='main' and q['group']=='overall'}
    pt=rows(fin/'per_point.csv')
    bd=rows(top/'compare_means.csv')
    order=['Current','L1_0','W1','E2','K2','L3','M2','M1','L1','M4']
    def point(t,grp='overall',b='main'):
        return next(x for x in a if x['benchmark']==b and x['group']==str(grp)and x['version']==t)
    text='''# E10.4　独立计时与性能取舍

## 可比性

重训练 Current 原始解码程序为 100%。主组每版 28 个 32 帧点，两个方向各一次。共 560 次进程 CPU 计时，17,920 帧次。CPU 为 Intel Core i7-12700KF 的 WSL 环境，绑定逻辑核 4。使用 Release 构建，GCC 11.4，基础编译配置一致。公共解码优化关闭。未从其他滤波器或划分实现中抵扣任何耗时。

各点按确定顺序轮换起始版本，第二轮将点的顺序和同点方法顺序均反转。同组以用户态加内核态 CPU 秒数计量，包含启动和哈希检查，不写重建视频。处理的图像与基准相同，各候选解码各自码流。每点先检查输入与程序指纹、32 帧及逐帧 MD5。主计时开始前等候编译、编码及其他解码负载退出。可见字符串 `L1_0` 表示用同一个 L1 解码程序读取无扩展的 Current 码流，此数据只用于布局检查。

总比以所有点两轮的总 CPU 秒数相除。点均值对各点的两轮总秒数比等权平均。主组不因噪声删点。程序布局、频率、热状态和宿主调度会影响小幅差异。两轮不能给出可靠的总体置信区间。

'''
    assert set(order)==set(main)
    text+=tab(['版','秒','总比 %','正序 %','反序 %','点均 %','最慢 %','超 105 点数'],[[t,val(main[t]['active'],3),*[val(main[t][k],3)for k in ['ratio','round0','round1','unweighted','maxpoint']],main[t]['over105']]for t in order])
    text+='主组回退 L1_0 为 '+pct(main['L1_0']['ratio'],3)+'，与原始参考的布局差异不可忽略。验收一律采用原始 Current。K2 的正序和反序处在阈值两侧。低复杂度参考 E2 在 BasketballDrill 的 QP27 也出现异常高的单次时间。保留这些点，并提供逐点、轮次和去掉任意一个片名后的敏感性。\n\n'
    text+=tab(['版','C %','E %','QP22','QP27','QP32','QP37','去一片最小','去一片最大'],[[t,*[val(point(t,g)['ratio'],2)for g in ('C','E',22,27,32,37)],val(main[t]['leave_min']),val(main[t]['leave_max'])]for t in order[2:]])
    text+='### 按片名汇总的解码时间比（%）\n\n'
    text+=tab(['片名',*ship],[[q,*[val(point(t,q)['ratio'],2)for t in ship]]for q in TITLES])
    text+='## 压力点与重复实验\n\n独立计时还包括 RaceHorsesC 和 FourPeople 的 QP22 与 QP37，仍各 32 帧。pilot 和 pressure 各两轮，固定核与主组相同，分别列出，不能替代 28 点结果。J1、K1、K3、L2、L4、M3 仅有该口径的隔离解码计时。\n\n'
    text+=tab(['批次','版本','CPU 秒','总比 %','最慢 %','最慢点'],[[x['benchmark'],x['version'],val(x['active'],3),val(x['ratio'],3),val(x['maxpoint'],2),x['worst'].split('_')[1]+' Q'+x['worst'].split('_q')[1]]for x in a if x['benchmark']!='main'and x['group']=='overall'])
    if complete:
        rep=json.loads((fin/'replica.json').read_text())
        two=rows(fin/'replica_totals.csv')
        text+='**K2 追加验证。** 主组距离 102% 约 0.054 个百分点，因此在不改源码、输入或挑选点的前提下，登记同一 28 点再测两轮，只测 Current、K2 和 K2 自身回退。主组数值保持原样。追加组如下。\n\n'
        text+=tab(['版','两轮 CPU 秒','相对原始 Current'],[[x['tag'],val(x['cpu'],4),pct(x['rel'],4)]for x in two])
        text+='追加点中最慢为 '+pct(rep['maximum'],3)+'。把四轮 K2 与四轮 Current 的 CPU 各自合计再相除为 '+pct(rep['combined'],3)+'。'+('追加组与主组均值都在目标内，余量依然很小。'if rep['ratio']<=102 else '追加组超过 102%，不能声称这一版本稳定处于阈值内。')+'这组也没有解决所有低 QP 点的最坏情况。\n\n'
    text+='## 编码端与判决变化\n\n计时用 256×256 两帧可再生合成图案、QP37，绑定逻辑核 11，正反各一轮。使用相同配置、输入和重建输出方式。普通及分析器解码已核验。该测试用于衡量程序路径和确定性，不代表完整 C/E 编码复杂度。独立原生视频测试使用了检查点恢复，跨 WSL 重启的累计耗时不可用于比较，故未直接按该日志报速度收益。\n\n'
    e=rows(fin/'enc.csv');serial=rows(fin/'serial.csv')
    text+=tab(['方案','编码秒','相对 Current','解码秒','峰值 MiB','bit','重建同 Current'],[[x['version'],val(x['sec'],3),pct(x['ratio'],2),val(sum(float(q['decode_cpu'])for q in serial if q['candidate']==x['version']),4),val(float(x['maxrss'])/1024,1),x['bits'],'是'if x['same']=='1'else'否']for x in e])
    text+='J1_s 的影子价格不改变码流，J1_half 和 J1_full 改变了搜索路径与重建。搜索次序和剪枝的变化可能同时改变编码时间及后续解码工作量，不能把合成图中的时间差归因于单次概率计算。算法没有给反馈模式增加解码器开关。`off` 为重新编译的关闭版本，`L1_zero` 为运行时回退，二者的编码结果均与原始 Current 逐字节相同。\n\n'
    text+='## 同一版本的联合评价\n\n'
    hw={q['version']:q for q in rows(top/'rom/summary.csv')}
    state={q['version']:q for q in rows(top/'rom/measure.csv')}
    text+=tab(['版','对 Current','对 W1','解码时间','紧凑 B','动态 B','四项目标'],[[t,pct(gain(bd,t)),pct(gain(bd,t,'W1')),pct(main[t]['ratio'],3),hw[t]['compact'],state[t]['per_stream'],'是' if gain(bd,t)<=-1.2 and float(main[t]['ratio'])<=102 and int(hw[t]['compact'])<=8192 and int(state[t]['per_stream'])<=256 else '否']for t in ship])
    text+='压缩优先的 M4、L1 在主组达到 1.20% 降幅，平均 CPU 开销超过目标。K2 相对 E2 进一步提高压缩率，但还差约 0.144 个百分点。M2 和 L3 利用小于 200 B 的额外状态，时间略高于 102%。没有一个已完整对照的版本同时达成四项目标。\n\n'
    text+=r'''### 进一步降低复杂度的可达性

第三章的资源价格给出一个有限菜单内的定量检查。按拟合与开发记录的事件计数，K2 对应的负荷代理为 8.80844，名义收益为 1.09870。去掉族时钟、表数不超过 336 时，`unit` 的惩罚最优值是 1.002589，取 $\eta=0.015$，将负荷限制到 K2 的水平后，任一可行选项的名义收益不超过 1.13472。允许族时钟、表数不超过 332 时，`light` 给出的相应界为 1.16983。计算允许约 $10^{-5}$ 的显示舍入。

这是对既定菜单、拟合与开发目标和该负荷代理的界。它不等于指令下界、软件百分比或真实七片 BD-rate 上限。继续以相同菜单换族的空间有限。更有意义的突破需要重新训练成本显著更低的高频地址、跨事件复用已比较的条件，或提高有决策价值的候选排序精度。'''
    write(d/'06_timing.md',text.strip()+'\n')
if __name__=='__main__':perf('preview' not in sys.argv)
