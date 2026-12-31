from core104 import *
from collections import Counter
def tab(names,data):
    return '| '+' | '.join(names)+' |\n|'+('---|'*len(names))+'\n'+''.join('| '+' | '.join(map(str,l))+' |\n'for l in data)+'\n'
def pct(z,n=4):return f'{float(z):.{n}f}%'.replace('-','−')
def val(z,n=2):return f'{float(z):.{n}f}'.replace('-','−')
def avg(v):return stat.mean(float(x)for x in v)
def bdline(row):return [pct(row[k])for k in BD]
def score(table,name,ref='Current',group='CE',label='CE32'):
    return next(x for x in table if x['method']==name and x['reference']==ref and x['category']==group and x['scope']==label)
def gain(table,*a):return float(score(table,*a)['bd_611_pct'])
def gen():
    primary=rows(top/'primary_means.csv');raw=rows(top/'primary_points.csv');titles=rows(top/'primary_curves.csv')
    cmp=rows(top/'compare_means.csv');cross=rows(top/'cross_means.csv');native=rows(fin/'native_means.csv')
    frac=lambda t,g='CE':gain(cmp,t,'Current',g)
    def curve1(t,n):
        return next(x for x in titles if x['scope']=='CE32'and x['method']==t and x['title']==n)
    order=profiles
    ref=rows(R/'reference.csv')
    text='''# E10.4　短窗编码收益与信息消融

## 身份、样本与计费

唯一编码参考是重训练 Current。`CABAC_RETRAINED_INIT=1`。基准源树摘要 `6d0082bf83a83b4e286d80cffacb7cd1a6adaa93`。原始程序及上下文初始化表单独做摘要校验。LB_HIGH 使用 `encoder_lowdelay_nx2High.cfg`，QP 22、27、32、37，`NumSignPred=4`，逐帧采样，主组 WPP 关闭、单 Tile、单切片。统计按工程的总计费比特，保留 SPS 实验标识、终止、字节填充和防竞争字节。前后缀 SEI 不进入编码器打印码率，完整文件位数另存。没有以省略信令取得收益。

| 数据 | 身份与使用 |
|---|---|
| 拟合 | 21 个旧片段共 360 帧。BasketballDrill、KristenAndSara、PartyScene、Johnny，固定抽样，未使用 B |
| 设计和筛选 | RaceHorsesC 起点 224、FourPeople 起点 512，各 3 帧四点。M 族菜单显式使用这组价格 |
| 主窗 | 7 片各 32 帧四点，共 28 点。已用于前期研究和本轮技术比较，不视为完全盲测 |
| 其他旧窗 | RaceHorsesC 起点 160 与 FourPeople 起点 448 各 3 帧，RaceHorsesC 起点 128 另 32 帧。曾用于前轮研究 |
| 本轮新位置 | RaceHorsesC 起点 246、FourPeople 起点 288，均 3 帧。窗口先登记，用于冻结后的独立复核，不代表未见过这两部视频 |
| 历史 B | 在主窗收益明确后复用。BasketballDrive 与 Cactus 各 3 帧，RitualDance 8 帧。另表报告 |

主组使用固定编码决策。逐帧重建原始 CABAC 输出，要求与原始 RBSP 一致。替换概率后完整重写、逐事件反解、封装信令，再以真实原生解码器比对解码图像哈希及重建样本 SHA-256。每个候选核验 48 组，共 1072 帧次，12 版合计 12864 帧次。它们来自相同的 48 个点。每一条四点曲线独立积分，各分量按 `(6Y+U+V)/8` 合成，再按片名等权平均。所有对旧模型的增量都从对应两套同窗四点直接计算。下列结果的性质是固定路径短窗四点与原生解码确认。另列实际新位置编码及改变决策的原生闭环。

## 七片 32 帧主结果

'''
    text+=tab(['版本','Class C','Class E','Y','U','V','七片 6∶1∶1','负值片数'],[(m,pct(frac(m,'C')),pct(frac(m,'E')),*bdline(score(cmp,m)),score(cmp,m)['wins'])for m in ['E2','W1','C1','D1']+order])
    text+='E2、C1、D1 均指 E10.3。W1 指 E10.2。所有百分数均为对 Current 的变动，负值表示节省。L1 是预先冻结做真实新位置编码的版本。M4 是按有限菜单求得的最高主窗收益版。M4 对 L1 的同窗增量为 '+pct(gain(cmp,'M4','L1'))+'。两者的差距小于多个观测窗口间的波动，不能据此断言 M4 普遍领先。\n\n'
    text+='### 按片名等权\n\n'
    cols=['K2','L1','L3','M1','M2','M4']
    text+=tab(['片名','起点',*cols],[(n,curve1('L1',n)['start'],*[pct(curve1(t,n)[BD[-1]]) for t in cols])for n in TITLES])
    text+='### QP 与帧型\n\n前四列为该 QP 七片计费比特相对变化的算术平均，不是 BD-rate。后三列是各版本全部 28 个点的计费位数差。首帧含头部，后续帧以整流减首段得到。\n\n'
    seg=rows(top/'segments.csv');data=[]
    for t in order:
        sub=[x for x in raw if x['scope']=='CE32' and x['name']==t]
        parts=[x for x in seg if x['scope']=='CE32'and x['name']==t]
        assert len(sub)==len(parts)==28
        assert all(int(x['header_bits'])==24 for x in parts)
        assert sum(int(x['bits'])-int(x['current_bits'])for x in sub)==sum(int(x['overall_delta'])for x in parts)
        data.append([t,*[pct(avg(z['pct_cur']for z in sub if int(z['qp'])==q),3)for q in (22,27,32,37)],*[sum(int(x[k])for x in parts)for k in ['first_delta','later_delta','overall_delta']]])
    text+=tab(['版','22','27','32','37','首帧 bit','后续 bit','总计 bit'],data)
    text+='每个主窗标识计费 24 bit。L1、M4 在各自 28 点上均降低计费码率。L1 总共多节省 '+str(int(data[4][-1]*-1+data[-1][-1]))+' bit，M4 的等权 BD-rate 略好。这两个统计量给高码率片段的权重不同。每个点的码率和 Y/U/V PSNR 存在 `Core/primary_points.csv`，单点替换曲线只用于检查敏感性。\n\n'
    text+='### 直接对照\n\n'
    text+=tab(['候选','对 E2','对 W1','对 C1','对 D1'],[[m,*[pct(gain(cmp,m,b))for b in ['E2','W1','C1','D1']]]for m in cols])
    text+='历史参考同窗结果如下。E10.1 E2 是较早的高容量参考，不能与本轮所称的极简 E2 混用。E85-H 的共同样本只有 RaceHorsesC 和 FourPeople 两片，未补点。\n\n'
    text+=tab(['版本','片数','Y','U','V','6∶1∶1'],[[x['method'],x['sequences'],*bdline(x)]for x in [*[score(cmp,z)for z in ('E4.1','E85-M','A0-NT','E10.1-E2')],score(rows(top/'partial_means.csv'),'E85-H')]])
    text+='## 等预算重新训练\n\n每个对照使用 L1 的每族容量、训练目标、阈值备选集与迭代次数。仅改变允许的观察范围或按相同规则重新生成几何特征。末列为同基准结果的百分点差，用于识别贡献，未当作另一条直接 BD-rate。各项有交叠，不能相加。\n\n'
    compare=[]
    for phase,key,label in [('Axis','wide','L1 原方案'),('Deleted','firstOnly','只保留首接触'),('Deleted','noClock','删除分族时钟及上次身份'),('Deleted','noHistory','删除路径历史字段'),('Deleted','noPoles','删除概率派生寻址'),('Deleted','noSpectrum','删除邻块频域和残差摘要'),('Whole','fullWalk','完整邻接边参考')]:
        u=rows(trial/phase/'means.csv')
        a=[gain(u,key,'Current',v)for v in ('C','E','CE')]
        compare.append([label,*[pct(v)for v in a],val(a[-1]-frac('L1'),4)])
    text+=tab(['输入约束','C','E','七片','差值 pp'],compare)
    w={x['title']:float(x[BD[-1]])for x in rows(trial/'Whole/curves.csv')if x['scope']=='CE32'}
    diff={k:w[k]-float(curve1('L1',k)[BD[-1]])for k in TITLES}
    text+='完整边参考相对两段近似的同基准差值介于 '+val(min(diff.values()),4)+' 和 '+val(max(diff.values()),4)+' 个百分点之间。'+str(sum(x<0 for x in diff.values()))+' 片由完整遍历得到较好数值。最坏差值很小，仍属于当前训练及主窗证据。删除历史字段不删除原 CABAC 状态和独立误差校准，删除概率派生地址也保留最终概率行。实验无法证明被删除信息在其他模型中不可替代。\n\n'
    text+='### 基础概率机制\n\n以 K1 的同一套地址固定重放。保留上方 CTU 短窗更新，单独改变一次性有效极点、校准或行变换。分量明细在 `Trails/Poles`。无预测标识对照仍发送实验标识，CABAC 主体和原始逐字节一致。\n\n'
    explanations=['原 K1','创新量系数 1','创新量系数 1/2','创新量系数 2','反方向系数 −1','用名义更新替代有效偏移','前三族保持原更新','关闭校准','只留截距','仅计模型标识','二段一阶','二段含曲率','有理式','二阶多项式','三段折线含曲率','三段一阶']
    pol=rows(trial/'Poles/means.csv')
    methods=[x['method']for x in pol if x['scope']=='CE32'and x['category']=='CE']
    assert methods==['base','unit','half','twice','reverse','ordinary','keepSplit','nocal','bias','bare','linear','two','pade','taylor','bend','tangent']
    text+=tab(['方案','变化','C','E','七片'],[[m,label,*[pct(gain(pol,m,'Current',v))for v in ('C','E','CE')]]for m,label in zip(methods,explanations)])
    text+='取消校准损失约 0.0431 个百分点。一次性有效态反馈的最佳改善约 0.0011 个百分点。把对数几率乘数近似成 $(128+d)/(128-d)$ 可导出有理式更新，主窗约优 0.0017 个百分点，需依赖数据的除法。以名义状态替换有效状态造成明显损失。现阶段保留偏移更新及三段变换，不能由此推出双状态对任何算法都必要。\n\n'
    text+='## 新位置与跨分辨率\n\n预留起点双端原生编码仅用于 Current 与 L1。每个方法八点，逐帧校验 MD5，编码端与解码端原始输出逐样本相同。L1 还与对应路径的重写流逐字节相等。前两行分别为 RaceHorsesC 与 FourPeople，第三行为两片等权。\n\n'
    text+=tab(['对象','片数','Y','U','V','6∶1∶1'],[[v['category'],v['sequences'],*bdline(v)]for v in native])
    text+='冻结后在同一新位置做交叉重放，原生解码确认。每个候选与参考在原四点直接比较。没有将其回流选参。\n\n'
    text+=tab(['候选','对 Current','对 E2','对 W1'],[[t,*[pct(gain(cross,t,b,'CE','new3'))for b in ['Current','E2','W1']]]for t in cols])
    text+='B 类只复用历史固定路径，通过原生解码核验。每个片名各四点。不要把三帧和八帧并入七片主组。\n\n'
    b=rows(top/'ClassB_curves.csv')
    text+=tab(['片名','起点','帧','E2','W1','K2','L1','M2','M4'],[[n,x['start'],x['frames'],*[pct(next(y[BD[-1]]for y in b if y['method']==v and y['title']==n and y['reference']=='Current'))for v in ['E2','W1','K2','L1','M2','M4']]]for n in ('BasketballDrive','Cactus','RitualDance')for x in b if x['method']=='L1' and x['title']==n and x['reference']=='Current'])
    text+='最后以相同纯熵模型比较不同时间位置。CE3 为开发窗，alt3 为另两片历史窗，alt32 仅一片，new3 为两片预留位置。时序和片名组成都会改变幅度。\n\n'
    text+=tab(['版','CE3','alt3','alt32','new3','主窗 CE32'],[[m,*[pct(gain(primary,m,'Current','CE',q))for q in ['CE3','alt3','alt32']],pct(gain(cross,m,'Current','CE','new3')),pct(frac(m))]for m in cols])
    text+='限于两个独立时间位置，当前数据不能支持 −1.20% 的跨内容保底或正式全帧结论。59 个离线对照条目包含跨系列重复锚点与消融，全部保留在 `Trails`。为避免重复使用样本制造确定感，不对七片开发均值声称总体置信区间。'
    write(d/'04_results.md',text.rstrip()+'\n')
if __name__=='__main__':gen()
