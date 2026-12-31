from records11 import *
def n(x,p=4):return ('%.*f'%(p,float(x))).replace('-','−')
def table(head,b):
    def row(v):
        assert len(v)==len(head)
        return '| '+' | '.join(str(i)for i in v)+' |\n'
    return row(head)+row(['---']+['---:']*(len(head)-1))+''.join([row(v)for v in b])+'\n'
def get(path,**params):
    z,=[x for x in rows(path)if all(x[k]==str(v)for k,v in params.items())]
    return z
def avg(tag,ref='Current',cat='CE',scope='CE32',file=out/'means.csv'):
    return get(file,scope=scope,method=tag,reference=ref,category=cat)
def m(tag,ref='Current',cat='CE',scope='CE32',file=out/'means.csv'):
    return n(avg(tag,ref,cat,scope,file)[BD[-1]])
def main():
    ref=rows(lab/'cases.csv');dates={x['title']:x['start'] for x in ref if x['scope'] in PRIMARY}
    names=['E4.1','E85-M','E2','K2','W1','L1','M4','B1','B2','B3','B4','B5','T1','P1','J8','P2','J64','J128','H1','V2','V3','V4']
    txt='''# 同条件的实际码流与证据范围

## 1　基准和计算规则

参考程序是原始重训练 Current，提交 `'''+identity['commit']+'''`，源码树 `'''+identity['tree']+'''`。实验隔离分支 `codex/atg-e11` 从 `580c5bc8ae5cff838dd0d093550d3692ecabd7db` 建立。基线源码树和重训练初始化表已单独核对。各版本在分支之外的本地交付包里用文件清单与三类程序摘要识别，文档提交号不代表实验源码身份。

使用 `cfg/encoder_lowdelay_nx2High.cfg` 和单片配置，LB_HIGH，`NumSignPred=4`，时间抽样 1，QP 为 22、27、32、37，保存逐帧哈希。主窗是七片各 32 帧的四点短窗。C、E 分列，七片等权。每片对 Y、U、V 分别以 PSNR 为横坐标，按共同质量区间对自然对数码率作 PCHIP 积分，再按 $(6Y+U+V)/8$ 合并百分数。汇总对片名作算术平均。逐片核对项目台账及其工作簿算法，超出共同范围不作外推。每一对参考都单独积分。

前期数据中有 21 个拟合窗口，共 360 帧。其余 48 个评估窗口共 1,072 帧。相同片名的拟合与评估帧区间已检查不重叠。同一片名仍可能具有相似统计，不能宣称片名独立。开发集是 RaceHorsesC 第 224 帧起和 FourPeople 第 512 帧起的三帧四点。CE32 使用前期研究反复观察的历史主窗。额外的旧短窗和不同起点分别列出。未使用本轮候选选择的另外两段 C/E 和三个 B 片名来自已登记的历史窗口，也没有把它们称作从未看过的整套独立测试。

### 证据层次

对固定编码决策，沿原始顺序恢复常规位和旁路位，重建原始熵载荷逐字节比对，再写候选、逆读每个二元选择、验证终止，按原封装生成带实验信令的码流。下表中 E11 的 B、F、T、P、J、H1 和 V 具备每个主窗的**整数重放和原生解码**，实际文件长度另列。帧哈希和完整解码样本摘要与 Current 相同，因此可使用同一路径的原始 PSNR。原生复编码另取指定三帧点，不能把 28 点全称作原生编码。改变决策的方案不复用 PSNR。历史对照直接读取核验过的同窗口结果。没有正式全帧测试、补点或服务器作业。

## 2　七片主窗

下表均为相对 Current 的 BD-rate，单位为百分比。K2 为 E10.4 低复杂度对照，E2 指 E10.3 E2，W1 指 E10.2 W1，L1 和 M4 指 E10.4。F4 和 F5 分别与 B4、B5 的概率及码流相同，耗时单列。

'''
    txt+=table(['版本','C','E','Y','U','V','七片 6∶1∶1'],[[k,m(k,cat='C'),m(k,cat='E'),*[n(avg(k)[c])for c in BD]]for k in names])
    txt+='### 主候选相对不同参考的四点直接比较\n\n'
    txt+=table(['版本','Current','W1','L1','M4','优于 Current'],[[k,*[m(k,b)for b in ['Current','W1','L1','M4']],str(avg(k)['wins'])+'/7']for k in ['B2','F4','F5','T1','J8','J64','J128','H1','V2','V3','V4']])
    txt+='仅比较相同容量时，J8 相对 P1 为 '+m('J8','P1')+'%，J64 相对 P2 为 '+m('J64','P2')+'%。J128 相对 T1 的代价为 '+m('J128','T1')+'%。这些都是重新积分的结果。\n\n'
    txt+='### 片名差异与起点\n\n'
    names=['B2','F4','F5','J64','J128','T1']
    txt+=table(['片名','起点']+names,[[t,dates[t],*[n(get(out/'curves.csv',method=k,title=t,reference='Current')[BD[-1]])for k in names]]for t in TITLES])
    txt+='### 各 QP 的实际码率变化\n\n以下每个值是 7 个同 QP 码率百分比的等权平均。不是四点曲线的加权分摊。负号表示码率减少。\n\n'
    points=rows(out/'points.csv')
    txt+=table(['版本','22','27','32','37','28 点中最差'],[[t,*[n(stat.mean(float(x['rate_delta_pct'])for x in points if x['name']==t and x['qp']==str(q)))for q in (22,27,32,37)],n(max(float(x['rate_delta_pct'])for x in points if x['name']==t))]for t in names])
    v=rows(out/'segments.csv')
    txt+='### 首帧和后续帧\n\n把 28 个窗口的净编码差值按首帧和后续 31 帧相加。首帧费用包括文件前部的新增信令。下表按节省为正列出，单位为千 bit。此处使用总比特，不能替代等权 BD-rate。各窗口的实际帧类型以原日志为准。\n\n'
    parts=[]
    for t in names:
        w=[x for x in v if x['tag']==t]
        assert len(w)==28
        f,h,total=[-sum(int(x[b])for x in w)for b in ['first_delta','later_delta','overall_delta']]
        assert total==f+h
        parts.append([t,n(f/1000,2),n(h/1000,2),n(total/1000,2),n(100*h/total,1)+'%'])
    txt+=table(['方法','首帧','后续','合计','后续占比'],parts)
    txt+='## 3　换位置和跨片名验证\n\n下表均为短窗相对 Current 的加权 BD-rate。原始路径由前期 Current 提供。冻结模型后独立观察相应语法，完整重放并由各自的原生解码器验证样本。Class B 单列，三帧和八帧不混算。片名和位置代表的场景有限。\n\n'
    refnames=['B2','B5','J64','J128','T1']
    for a in ['cross','B']:
        pub=rows(out/(a+'_curves.csv'));data=sorted({(x['title'],x['start'],x['frames'])for x in pub})
        txt+=table(['片名','起点','帧数']+refnames,[[t,st,fr,*[n(next(x[BD[-1]]for x in pub if x['title']==t and x['reference']=='Current'and x['method']==k))for k in refnames]]for t,st,fr in data])
    txt+='T1 在另外两个 C/E 位置平均为 '+m('T1',scope='new3',file=out/'cross_means.csv')+'%。在两个 B 类三帧片名平均为 '+m('T1',cat='B',scope='B3',file=out/'B_means.csv')+'%。三帧和 32 帧、不同起点以及不同类别的场景均有变化，无法据此单独识别分辨率效应。\n\n'
    txt+='## 4　机制对照\n\n同五位地址配置下，四组模型使用各自可见的信息重新拟合。原型 B1 和 B4 是表内两行。包括模型变化在内的整体对照不能直接解释为某个字段的条件互信息。分量及实际使用的包数可在 lab 子目录复算。\n\n'
    pairs=[('基础历史与空间','base'),('加邻块结构和低频摘要','front'),('再开放有限旁路进度','flow'),('开放完整节点进度','all'),('更大容量','rich')]
    txt+=table(['信息','版本','C','E','七片'],[[label,k,*[m('Orbit-'+k,cat=s,file=lab/'means.csv')for s in ['C','E','CE']]]for label,k in pairs])
    txt+='相同标称大容量下，允许更多先前真值和上下文状态的 State-evidence 为 '+m('State-evidence',file=lab/'means.csv')+'%，只重新拟合五个系数族并开放频谱观测的 Refine-scope 为 '+m('Refine-scope',file=lab/'means.csv')+'%。扩大这五族的容量达到 '+m('Refine-dense',file=lab/'means.csv')+'%。完整条件树 T1 让后继测试依赖前驱分支，代价是更长的读取路径。没有把这几种不同容量间的全部差值都归因于信息源。\n\n'
    txt+='对完整 32 帧结果的解释应优先使用逐片曲线。每片每点的码率、分量 PSNR 和四点方法均保存在 [主结果](../results/atg_e11_20261218/main/points.csv)。[筛选结果](../results/atg_e11_20261218/lab/points.csv)保留未部署方案。数据目录中的 qp 表按一次替换一个测试点计算曲线敏感性。没有用单点替换结果求和重建总收益。\n'
    txt+='''
## 5　控制新增计算量的部署对照

按同一低成本模型的早停档做对照，估计额外输入能否支付新增开销。选取 E10.4 K2 的每族激活包数作为高码率分支的共同预算，明确沿用切片 QP 分界。V2 和原计算预算对照都保留 286 个包。V2 只为既有的两个接触点补充模式与划分字段，避免对 4×4 低频系数进行额外读取。V3 只增加较低码率路径的容量至 336 包。V4 使用更高容量，并恢复低频摘要。它们都不保留每族事件时钟或旁路进度。目标概率来自同一组完整条件模型的拟合样本。比较时从第一步重建有限地址和表值。V3、V4 与 V2 的差距同时包含地址重选和训练变化。

'''
    txt+=table(['版本','C','E','七片','对 K2 直接增量'],[[x,*[m(x,cat=y)for y in ['C','E','CE']],m(x,'K2')]for x in ['B2','V2','V3','V4','F4','F5']])
    txt+='V2 至 V4 对 K2 有新增节码，但均未超过 W1。是否值得保留需用同轮相对旧方法的时间差判断。K2 与 W1 代表不同成本的原有方法，不能在某个候选结果出来后只选择容易超过的一方。\n'
    cells=defaultdict(float)
    for x in rows(lab/'families.csv'):
        i=int(x['family'])
        g=0 if i<=1 else 1 if i==10 else 2 if i==11 else 3 if i==12 else 4 if i==13 else 5 if i==16 else 6
        cells[x['phase'],x['method'],g]+=float(x['interval_saving'])/1000
    z=[('Orbit','bound'),('Orbit','rich'),('Joint','p64'),('Tree','level80')]
    s=['划分族 0、1','末位置族 10','显著组 11','显著性 12','幅值延续 13','预测符号 16','其余任务']
    txt+='\n## 5　各类事件的区间费用\n\n在同一组固定路径上，逐帧累计当前与候选的区间对数费用之差。正值为节省，单位为千 bit。不同于直接切换语法族的消融，组内数值还带有先前区间宽度变化的影响。未分摊文件头、终止和转义。\n\n'
    txt+=table(['语法组','B2','F5','J64','T1'],[[label,*[n(cells[x,y,j],2)for x,y in z]]for j,label in enumerate(s)])
    txt+='J64 在末位置和幅值上的区间节省接近 T1，剩余差距分散在多个任务。相对 B2，T1 在显著性、幅值和末位置上仍有较大差异。它们也是高密度场景中调用次数较多的语法，因而是下一步研究信息产生和价格近似的优先对象。\n'
    write(d/'04_results.md',txt);sync()
if __name__=='__main__':main()


