from report11 import *
def main():
    pts=rows(trials/'points.csv')
    def v(method,ref='Current',cat='CE'):return m(method,ref,cat,'CE3',trials/'means.csv')
    text=r'''# 量化表示、符号与决策反馈

## 1　四种路径的区别

同一候选对的价格差改变才可能改变选择。新概率模型在最终写码阶段有收益，不自动意味着量化器已经作出错误选择。为区分两种机制，固定 LB_HIGH、符号预测 4、QP 22/27/32/37 及相邻三帧。样本是 RaceHorsesC 从第 224 帧起与 FourPeople 从第 512 帧起。它们属于开发窗口。

- A 使用重训练 Current。
- B 使用 B1 的最终条件概率，保留 Current 选择。四点由固定路径完整码流和原生解码构成，另做复编码抽查。
- C 使用 Q2 的候选扩展和当前模型下的局部语法重估，写 Current 语法。
- D 使用 D1。候选生成和局部重建与 C 的算法相同，搜索中可见的系数事件改用 B1 的早期价格投影，最终用 B1 完整分布。不同早期选择会影响后续节点和候选，候选集合不保证始终相同。

A、C、D 均有实际原生编码点。A 复用已核验的参考点。Q1、Q2、R1、D1 每组有八个新闭环点，每点都核验三帧 MD5、编码重建和独立解码输出。Q1、Q2 另各做两个 QP37 影子控制点，保持原选择，复现 Current 文件摘要和重建。闭环结果全部按自身码率和自身 PSNR 积分。所有表内百分数均以参考在前、候选在后的方向计算。

'''
    text+=table(['比较','RaceHorsesC','FourPeople','等权'],[[f'{ref} 至 {q}',*[v(q,ref,c)for c in ['C','E','CE']]]for ref,q in [('Current','B1'),('Current','Q1'),('Current','Q2'),('Current','R1'),('Current','D1'),('B1','D1'),('Q2','D1')]])
    text+='参数选定后直接积分的 D1 相对 B1 平均值为 '+v('D1','B1')+'%。D1 在 FourPeople 上改善，在 RaceHorsesC 上回退，不能把它作为稳定增益部署。Q1 只用符号预测纠正候选价差。Q2 实际重算局部语法及整数逆变换误差。Q1 和 Q2 都没有在两片平均上改善。两种实验都局限于原 DQ 路径附近，不能据此排除更完整的联合搜索。\n\n'
    text+=r'''### 共同失真区间上的交互

分别对 Y、U、V 取四条曲线共同的质量区间。在此区间按 PCHIP 积分，记平均自然对数码率为 $a,b,c,d$。正数表示节码，则 $G_B=100(a-b)$，其他两项同理。交互为 $100(b+c-d-a)$。分量按 6∶1∶1 组合。这里报告的是对数率百分单位，不能与直接两两积分的 BD-rate 代数相加。

'''
    vals=[]
    for title in ['RaceHorsesC','FourPeople']:
        a=[get(trials/'interaction.csv',title=title,component=c)for c in 'yuv']
        mean=lambda k:(6*float(a[0][k])+float(a[1][k])+float(a[2][k]))/8
        vals.append([title,*[n(mean(k))for k in ['G_B','G_C','G_D','interaction']],*[n(x['interaction'])for x in a]])
    text+=table(['片名','B','C','D','交互','Y','U','V'],vals)
    text+='双因素试验支持“共同观测有时改变真实决策”的判断。正交互出现在 FourPeople，色度贡献较大。D1 只在亮度候选阶段加入重估，色度差别可经模式重排、联合决策和帧间反馈传递。实验没有把这些传播量逐项隔离，不能给每个环节单独署名。\n\n'
    text+='### 局部价格为什么会误导\n\n下面是保持原输出的影子测试。访问次数覆盖搜索过程中一再出现的候选，不能把同一块不同搜索分支的估价相加当作码流节省。局部赢者仅说明符合局部比较标准。\n\n'
    text+=table(['估价器','片名','有备选','实际复核','局部赢者','胜出比例'],[[x['name'][:2],x['case'].split('_')[1],x['eligible'],x['evaluated'],x['wins'],n(100*int(x['wins'])/int(x['eligible']),2)+'%']for x in rows(trials/'shadow.csv')])
    text+='D1 从 B1 的静态分数中扣除搜索阶段不可见的信息。开发点上的相关系数衡量可保留的投影能力，既不度量价格差次序的正确率，也没有计入候选走向改变后的条件分布漂移。\n\n'
    terms={11:'系数组',12:'显著性',13:'幅值延续',16:'符号'}
    text+=table(['语法任务','事件','值表项','原分数二阶矩','投影均方误差','相关系数'],[[terms[int(x['group'])],x['n'],x['entries'],n(x['energy'],2),n(x['risk'],2),n(x['rho'])]for x in rows(trials/'projection.csv')if x['scope']=='dev'])
    text+=r'''## 2　符号能否隐式恢复

`Rom.cpp` 的四状态转移整数为 587280912。按当前状态的八位段和幅值奇偶选择四位值。把状态写成 $(s_0,s_1)$，低位在前，当前幅值奇偶为 $b$，新状态为 $(s_1\oplus b,s_0)$。将四种状态和两种奇偶逐一代入即得。从扫描末位置到零位置执行，初态为零。展开递推得到终态低位是偶数扫描索引位置的幅值奇偶异或，高位是奇数索引位置的对应异或。

据此可用终态推导一个或两个符号。重合路径若保持终态不变，就不能改变这个索引。另一种办法是读出幅值的次低位异或或在更短循环内的奇偶，这些替代索引在回到相同 DQ 状态后仍可能不同。对被隐藏的符号，原来用于符号预测的前若干位置不动，只研究预测区内剩余低幅值符号。可解析的绝对值按幅度和扫描次序确定位置。编码器可选择路径令索引与真实符号一致，或编码错位标签。两者共享第 1 章的价格下包络。

[HHI 的依赖量化说明](https://www.hhi.fraunhofer.de/en/departments/vca/research-groups/video-coding-technologies/research-topics/transform-coefficient-quantization-and-coding.html)说明量化索引和状态间的经典约束。[WO2024008060A1](https://patents.google.com/patent/WO2024008060A1/en)已涉及依赖量化和符号隐藏。终态隐藏本身不作为本轮原创结论。这里考察其在当前实现候选集合上的可调整代价、重合路径和软价格，而非就专利范围作判断。

### 硬可达与软价格

四个实际未改变输出的采集点以帧号、分量、几何和绝对值位置与幅值摘要匹配。只取第一次匹配的搜索实例。相同幅值在不同预测条件下可能重复出现，64 位摘要也没有给出无碰撞保证。由此得到的估价是局部研究样本。保留原最优路径、其他终点和一次重合且原估价差不超过 12 bit 的路径。实际原编码器输出保持相同，记录表中的被试备选没有逐一进入完整闭环。

'''
    a=rows(trials/'coverage.csv');b=rows(trials/'envelope.csv')
    text+=table(['片名','QP','匹配块','其他终点','重合路径','最优节省上限估计 %'],[[x['case'].split('_')[1],x['case'].split('_q')[-1],x['eligible'],x['initial_states'],x['remerges'],n(max(float(y['percent'])for y in b if y['case']==x['case']),6)]for x in a])
    text+='总计 '+format(sum(int(x['eligible'])for x in a),',')+' 个匹配块。比较 end、lanes、mod3、second 四种投影，每种分别用一位和两位。每次要求原始选择与可比备选都能保留指定宽度。允许事后按点选择投影及连续共享价格，最有利点也仅为 0.00191%。这是记录表、刻度和局部费用下的诊断性结果，不是任意量化器或任意符号编码的上界。另一组限制阈值和离散斜率的试验另外允许切换触发条件与可用位数，见 costs.csv；两者的可行集不同。\n\n'.replace('；','，')
    text+=r'''### 迟到的侧信息

对 69 个窗口中启用符号预测的向量逐一核对，按位展开原预测误差词，与真实语法轨迹一致。只给定末端候选的重建代价矩阵，依次在仍可行的模式上选出最佳顶点。继续按原幅值顺序、按代价排名或先分离与最佳顶点差异最大的符号轴，均可构造可逆的标签。第三种方案采用每个轴上最便宜反向候选的价差作置信度，取价差最大者，解一个符号后再缩小可行集合。

对固定唯一目标和完全已知的条件分布，最可能的结果应占最低价标签。边界预测代价只有在正确反映后验次序时才能直接用于排序。仅重排和用重建边界条件计算概率是不同方案。实际可用信息的时刻也不同。下表对原始符号名义价格计节省，单位为总编码比特的百分比，正数为省码。前五行分别独立拟合二元概率。最后两行以已有 CABAC 概率为起点，再用相同的早期特征或额外的晚到代价差拟合。未将晚到代价投入原生熵解码。
'''
    text+='\n'+table(['标签或输入','开发','主窗','其他'],[[name,*[n(get(trials/(src+'_means.csv'),scope=sc,variant=key)['avg'])for sc in ['main','ce','check']]]for src,key,name in [('twostage','shape','形状'),('twostage','levels','幅值'),('twostage','isolation','分离置信度'),('twostage','rank','能量排名'),('twostage','late','晚到代价差'),('resolution','early','原状态及早期观测'),('resolution','late','原状态及晚到观测')]])
    text+='晚到观测改善名义预测，但代价是熵解码与重建之间出现新的依赖。当前证据不足以支持为此改变 CTU 处理顺序。符号组合的排名并不能稳定替代原编码顺序。\n\n'
    text+=r'''## 3　改变重建点的独立尝试

R1 假设反量化值在给定占用、符号和周边方向时并不总是条件均值。平方损失下，将信号分解为条件均值和零均值残差，交叉项消失。因此若估计器无偏且校准良好，可以通过改变重建位置降低局部平方误差。实现用六个方向的对称邻居、同一块的相关量、当前极性和邻居平衡量，按密度与帧内外类别作带惩罚线性拟合。将系数变为整数，在符号恢复后、逆变换前修正。只处理 10 bit 内部亮度、宽高各 4 至 32 的 DCT-II 块，要求四状态 DQ、非零 CBF、无二次变换且关闭扩展精度。无附加参考帧访问。

在原选中块上保留实际整数逆变换，对主窗 28 点等权，滤波前残差平方误差的相对变化如下。
'''
    entries=[a for a in rows(trials/'local.csv')if a['scope']in PRIMARY and a['position']=='all']
    text+='\n'+table(['修正范围','28 点局部均值 %'],[[label,n(stat.mean(float(a['change_pct'])for a in entries if a['method']==k),6)]for k,label in [('zero','仅零系数'),('active','仅非零'),('both','两者'),('zeroCorr','零系数含相关量'),('activeCorr','非零含相关量'),('project','两者含相关量')]])
    text+='局部均值降幅约 0.379%，开发集两片三帧的真实闭环为 +0.2068%。测量位置、样本范围、预测传播和模式决策均不同。局部的条件均值估计不构成完整闭环改善保证。保留这条负例，后续只有在能把重建点估计与候选价差和滤波后的实际失真共同处理时才建议继续。\n'
    write(d/'05_choice.md',text);sync()
if __name__=='__main__':main()
