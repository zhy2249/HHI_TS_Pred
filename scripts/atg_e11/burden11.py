from time11 import *
def panel(label):
    return {x['method']:x for x in source_time(label)}
def premium(batches):
    tests=[]
    for label,ward,items in [('main',['W1','M4'],['B2','B5','T1']),('next',['B2'],['F4','F5','J64','J128']),('increment',['K2','W1','M4'],['B2','F4','F5','V2','V3','V4'])]:
        t=batches[label]
        for base in ward:
            prev=t[base];old=-float(avg(base)[BD[-1]])
            prior=(prev['rel']-100)/old
            for tag in items:
                profile=t[tag];v=avg(tag,base)
                gain=-float(v[BD[-1]]);delta=100*(profile['cpu']/prev['cpu']-1)
                line=profile['rel']-prev['rel']
                c1=100*(profile['first']/prev['first']-1);c2=100*(profile['second']/prev['second']-1)
                tests.append(dict(batch=label,reference=base,method=tag,old_saving=old,prior=prior,saving=gain,wins=v['wins'],delta_time=delta,change_points=line,round1=c1,round2=c2,burden=(delta/gain if gain>0 else ''),target=prior*gain if gain>0 else '',ceiling=8*gain if gain>0 else '',margin=8*gain-delta if gain>0 else '',both_rounds=int(max(c1,c2)<=8*gain and gain>0),within_prior=int(delta<=prior*gain and gain>0),within_limit=int(delta<=8*gain and gain>0),within_points=int(line<=8*gain and gain>0)))
    comparisons=[]
    t=batches['increment']
    for base,tag in [('K2','W1'),('K2','M4'),('W1','M4'),('F4','F5')]:
        g=-float(avg(tag,base)[BD[-1]])
        c=100*(t[tag]['cpu']/t[base]['cpu']-1)
        comparisons.append(dict(reference=base,method=tag,saving=g,time=c,burden=c/g if g>0 else '',ceiling=8*g))
    dump(M/'time/historical.csv',comparisons)
    dump(M/'time/marginal.csv',tests);return tests
def rowt(t):
    return times(list(t.values()))
def report():
    batches={s:panel(s)for s in ['main','pilot','next','scale','increment']}
    tests=premium(batches);t=batches['increment']
    a=rows(R/'timing/isolated/cpu.csv');assert len(a)==20
    ref=sum(float(v['cpu'])for v in a if v['name']=='Current')
    labels=list(dict.fromkeys(x['name']for x in a))
    def one(tag):
        v=[x for x in a if x['name']==tag]
        assert len(v)==2 and v[0]['stream']==v[1]['stream'] and int(v[0]['slot'])+int(v[1]['slot'])==9
        sec=sum(float(z['cpu'])for z in v)
        return [tag,n(v[0]['cpu'],3),n(v[1]['cpu'],3),n(sec,3),n(sec*100/ref,2)]
    dump(M/'time/encoder.csv',a)
    pick(R/'timing/enc/cpu.csv',M/'time/encoder_initial.csv')
    for f in ('clock.csv','pairs.csv'):pick(R/'timing/selection'/f,M/'time/selection'/f)
    text=r'''# 解码时间和真正的增量成本

## 1　判据

原始重训练 Current 提供绝对基准。已有的约 1% 收益不能再分配一次解码预算。对旧方案 $A$ 和拟议方案 $B$，使用同一组窗口直接积分并测量同一批 CPU 时间，

$$
 g=-\operatorname{BD}_{611}(A\to B),\qquad
 d=100(T_B/T_A-1).
$$

两者均用百分数的数值。只有 $g>0$ 才有新增节码。$d\le 8g$ 是允许的上限。优先维持已有效率 $d\le r_A g$，其中 $r_A=100(T_A/T_{\rm Current}-1)/[-\operatorname{BD}_{611}({\rm Current}\to A)]$。例如每新增 0.10% 节码，最多允许新增 0.8% 解码时间。不得直接把 Current 的 108% 当成门槛。另列将时间差统一除以 Current 后的百分点，检查结论对分母的敏感性。

用 E10.4 K2 表示接近 1% 的低复杂度路线，同时保留 E10.2 W1 和 E10.4 M4，分别代表 E11 的主要对照及此前高压缩路线。没有把不同批次的时间比例相减，也没有拿不同片名之间的收益推算增量。$g\le0$ 的候选可能节约时间，但不计为压缩能力的进一步突破。

## 2　计时设计

每种程序使用自己的实际流。等价的 B4 与 F4、B5 与 F5 使用相同字节。原始参考另用已冻结的 Current 程序。WSL 同机（Intel Core i7-12700KF，12 个可见逻辑 CPU）、CPU 核 4、编译优化选项、配置、帧数、输入起点、QP 和重建哈希工作量匹配。未开启单边的公共滤波或网格复用优化。计量为用户态加内核态 CPU 秒，含程序启动，解码时没有写大重建文件。逐帧哈希检查始终开启。每点轮换首位，第二轮逆序。每个完整点按该点全部方法、输入和顺序核验。总比为两轮所有点的 CPU 秒之和相除。表中另列每轮、逐点比值等权均值、相对 Current 未超过 108% 的工作点数量及最大值。最后两个指标只描述分布。批次间负载及布局会有波动，两个重复不构成置信区间。

### 增量批次，七片 28 点

'''
    text+='旧版 E10.2 与本轮都使用了 V2、V3 这两个短名。第一遍完整增量批次按旧版解析了它们。核验发现其中 112 次指纹与 E11 不符，448 次匹配。保留原记录并改标真实程序，整批从正式增量统计排除。修正程序选择后，在计时前逐一核对十个程序和对应的 280 份工作点身份，全部重新交替测量。下表只用重测。其余独立计时组也分别核对了输入和程序。\n\n'
    text+=rowt(t)
    old=rows(M/'time/identity/superseded.csv')
    seen=[]
    for key,value in t.items():
        v=[r for r in old if r['method']==key and r['matched']=='1']
        if not v:continue
        assert len(v)==56
        seconds=sum(float(r['cpu'])for r in v)
        current=sum(float(r['cpu'])for r in old if r['method']=='Current')
        seen.append(dict(method=key,superseded=seconds,initial=seconds*100/current,retested=value['rel'],change_pp=value['rel']-seconds*100/current))
    assert len(seen)==8
    dump(M/'time/identity/sensitivity.csv',seen)
    text+='八个两次身份一致的程序，时间总比的最大绝对变化为 '+n(max(abs(v['change_pp'])for v in seen),3)+' 个百分点。这是对重复性的诊断，不能把两次中更快的一个替代重测值。\n\n'
    text+='下面的基准斜率全部由这一批的实际时间和相同窗口的历史曲线计算。\n\n'
    text+=table(['旧方案','节码 %','相对 Current 时间 %','每 1% 节码的开销 %'],[[tag,n(-float(avg(tag)[BD[-1]])),n(t[tag]['rel'],3),n(next(x['prior']for x in tests if x['batch']=='increment'and x['reference']==tag),3)]for tag in ['K2','W1','M4']])
    def render(x):
        ok=x['saving']>0
        flag='无增益'if not ok else '达原效率'if x['within_prior']else '低于极限'if x['within_limit']else '超限'
        return [x['reference'],x['method'],n(x['saving']),n(x['delta_time'],3),n(x['target'],3)if ok else '—',n(x['ceiling'],3)if ok else '—',n(x['burden'],2)if ok else '—',flag]
    text+=table(['参考','方案','新增节码 %','时间增加 %','原效率预算','极限预算','实际比','判定'],[render(x)for x in tests if x['batch']=='increment'])
    text+='按两轮合计判定。即使总量低于上限，也要检查是否两轮都成立，尤其是增益接近零的情况。下表列出全部有正增益的配对。允许余量为 $8g-d$。逐轮和两种时间分母的原始数值见 [增量表](../results/atg_e11_20261218/time/marginal.csv)。\n\n'
    text+=table(['参考','方案','首轮 %','反序 %','余量','两轮均满足','Current 分母满足'],[[x['reference'],x['method'],n(x['round1'],3),n(x['round2'],3),n(x['margin'],3),'是'if x['both_rounds']else'否','是'if x['within_points']else'否']for x in tests if x['batch']=='increment'and x['saving']>0])
    text+='旧方案之间以及同一实现不同容量之间也可以直接比较。小增益的比值容易因程序布局和计时差被放大。\n\n'
    text+=table(['起点','终点','新增节码 %','时间增加 %','实际比','极限 %'],[[x['reference'],x['method'],n(x['saving']),n(x['time'],3),n(x['burden'],2)if x['burden']else '—',n(x['ceiling'],3)]for x in rows(M/'time/historical.csv')])
    text+='## 3　历史对照、等价实现和压力点\n\n### 第一批七片主窗\n\n'+rowt(batches['main'])
    text+='T1_0 是原生 T1 关闭新增功能后读取 Current 码流。其与原始参考的时间差用于观察布局噪声，不用它替代原始参考。T1 在高密度常规位场景下仍有严重回退。\n\n'
    text+='### 第二批七片主窗\n\n'+rowt(batches['next'])
    text+='### 四个压力点的同码流对照\n\n使用 RaceHorsesC 和 FourPeople 的 QP22、37。两个片名各 32 帧，覆盖主窗高、低码率两端。\n\n'+rowt(batches['pilot'])
    pilot=batches['pilot']
    text+='F4 对 B4、F5 对 B5 分别改变 '+n(100*(pilot['F4']['cpu']/pilot['B4']['cpu']-1),2)+'% 和 '+n(100*(pilot['F5']['cpu']/pilot['B5']['cpu']-1),2)+'% 的解码 CPU。F 版把进度字段的读取改成编译期选定的一项，避免为了单一返回值多次构造完整进度。路径、价格、输出均未改变。该结论只对应这四点。\n\n'
    text+='### H1 解析式的四点测量\n\n'+rowt(batches['scale'])
    text+='### 分布与局限\n\n每个测量批次附逐点表和按片名、类、QP 分组的实测值。下表采用增量批次。最高开销点以同一点两轮的比值合并计算。\n\n'
    text+=table(['版本','QP22','QP27','QP32','QP37','最差片名','QP','最差 %'],[[key,*[n(get(M/'time/increment/groups.csv',method=key,subset=j)['rel'],2)for j in [22,27,32,37]],v['worst'].split('_')[1],v['worst'].split('_q')[-1],n(v['peak'],2)]for key,v in t.items()if key!='Current'])
    text+='## 4　编码时间\n\n真实三帧点保证实际码流和重建一致。多次宿主中断后从检查点恢复，部分运行的计时器不连续，个别 elapsed 甚至可以为负。原始日志 CPU 字段随验证索引保留，不用它们宣称编码加速。为单独观察实现代价，用同一确定性合成图的 128×128 左上区域、LB_HIGH、两帧、QP37，十个程序同核两轮反序运行并独立解码。第一批编码计时与复核程序的尾段时间相邻，原始值另存 encoder_initial.csv。下表采用全部解码比对结束后独立复测的两轮。实验时间含复杂模式遍历，只对该输入有解释力，不能外推为七片编码时间。\n\n'
    text+=table(['版本','首轮秒','反序秒','总 CPU 秒','相对 Current %'],[one(q)for q in labels])
    text+='搜索时不运行最终概率引擎的路线，主要新增编码成本位于最终发射。D1 对备选重新执行局部语法和逆变换。H2 在量化格点竞争前更新候选费用。二者成本发生在搜索内，不能根据最终写码调用数估计。\n'
    text+='\n### 同一解码器对量化变化的敏感性\n\n每次固定一个解码程序，读取新旧两个版本的量化路径。两个三帧片名、四点、反向两轮。CPU 秒含启动，单次窗口非常短，不以这组数值证明长片提速。\n\n'
    text+=table(['解码器','原路径秒','新路径秒','首轮比 %','反序比 %','合计比 %'],[[a['tag'],n(a['original'],3),n(a['new'],3),n(a['forward'],2),n(a['reverse'],2),n(a['ratio'],2)]for a in rows(R/'timing/selection/pairs.csv')])
    write(d/'08_timing.md',text);sync()
if __name__=='__main__':report()




