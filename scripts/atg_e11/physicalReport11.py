from report11 import *
from ts_fixed_analyze import pchip_integral
def build():
    candidates='Q1 Q2 D1 R1 H2 Q3'.split()
    cols=[];v={}
    for tag in candidates:
        for rec in sorted((R/'native'/tag).glob('*/verified.json')):
            z=json.loads(rec.read_text());k=z['case'];path=rec.parent/'encode.log'
            assert sha(path)==z['log']
            frame=[x for x in path.read_text().splitlines() if x.startswith('POC ')]
            p=next(p for s,key,_,p in sources(DEV)if key==k)
            raw=json.loads((p/'ready.json').read_text())['md5']
            assert len(frame)==len(raw)==3
            for j,line in enumerate(frame):
                idx=int(re.search(r'^POC\s+(\d+)',line)[1])
                bits=int(re.search(r'\s+(\d+) bits',line)[1])
                actual=int(re.search(r'QP\s+(\d+)',line)[1])
                peak=[struct.unpack('>d',bytes.fromhex(ss))[0]for ss in re.findall(r'x[YUV] ([0-9a-f]{16})',line)]
                h=re.search(r'MD5:([a-f0-9,]+)',line)[1]
                assert idx==j and len(peak)==3
                cols.append(dict(case=k,name=tag,qp=z['qp'],poc=idx,frame_qp=actual,bits=bits,y=peak[0],u=peak[1],v=peak[2],sample_md5=h,anchor_md5=raw[j],different=int(h!=raw[j])))
                if tag in ('Q3','H2'):
                    if (k,j)in v:assert v[k,j]==(h,peak)
                    v[k,j]=(h,peak)
    assert len(cols)==144
    dump(trials/'frame.csv',cols)
    t=rows(trials/'reuse_points.csv')
    block=[]
    for name in ['K2','W1','M4','H1']:
        for title in ['FourPeople','RaceHorsesC']:
            for comp in 'yuv':
                seq=[]
                for code in ['Current',name,'Q3',name+'+Q3']:
                    q=sorted((float(x['psnr_'+comp+'_db']),math.log(float(x['rate_kbps'])))for x in t if x['name']==code and x['title']==title)
                    assert len(q)==4;seq.append(q)
                lo=max(s[0][0]for s in seq);hi=min(s[-1][0]for s in seq);assert hi>lo
                curve=[pchip_integral(*map(list,zip(*s)),lo,hi)/(hi-lo)for s in seq];a,b,c,d0=curve
                block.append(dict(method=name,title=title,component=comp,low=lo,high=hi,original=a,entropy=b,decision=c,both=d0,interaction=100*(b+c-d0-a)))
    dump(trials/'active_interaction.csv',block)
    return cols,block
def emit():
    txt=(T/'physical.md.in').read_text()
    bounds=rows(M/'extra/slopes.csv')
    txt+='## 6　使用未参与拟合的幅值与空间观测复核\n\n'
    txt+='开发组和七片主窗重新按文件分层后汇总矩阵，再由矩阵求斜率。连续数据来自同一片名，计数用于检查方向稳定性，不能代替独立样本的置信区间。方向两项联合回归，分层粒度与选型前的单变量探针不同。\n\n'
    labels=['划分几何与覆盖','末位置几何与覆盖','超额 0','超额 1','超额 2 或 3','超额 4 至 6','显著性的方向与坐标轴','幅值的方向与坐标轴']
    col=[]
    for s in bounds:
        if s['scope']!='ce':continue
        i=int(s['index'])
        col.append([labels[i],f"{int(s['n']):,}",n(s['alpha']),n(s['beta'])if i<2 or i>5 else '—',s['positive']+'/'+s['points']])
    txt+=table(['任务','事件数','第一斜率','第二斜率','第一项正向点'],col)
    txt+='最后一列为单点中第一变量对残差的边际投影为正的次数，分母为有足够层内变异的点数。主窗前两组的频谱覆盖斜率分别为 0.0412、0.0438。占用斜率从超额为零时的 0.1447 衰减到超额为 4 至 6 时的 −0.0174。最高档 28 个点中仍有 15 个点第一项为正，故稳定的结论是影响减弱，不能把具体阈值作为确定的物理常数。\n\n'
    txt+='### 解析模型在完整编码路径上的作用\n\n表内为七片短窗的四点整数重放。每项均计入实验头。诊断分支独立生成码流，H1 完整式单独做了原生解码和短窗复编码。基线是重训练 Current。它回答信息能否独立转化为直接节码，对既有模型的新增价值需要后面的替换试验。\n\n'
    q=M/'extra/Phys_means.csv'
    txt+=table(['表示','C','E','七片','省码片数'],[[s,*[m(tag,cat=c,file=q)for c in ['C','E','CE']],avg(tag,file=q)['wins']+'/7']for tag,s in [('area','相对面积'),('band','频谱覆盖'),('shared','共享几何'),('flat','恒定占用斜率'),('tail','幅值延续'),('axis','方向对称'),('physical','H1 全式')]])
    txt+='单独方向项回退，说明正相关不保证模型在当前概率附近的校准有利。各组均改变后续整数区间，不能相加。H1 中主要的直接贡献来自相对尺度和频谱覆盖。SPS 标识以 16 位携带，主窗中完整头部变化按实际转义计量。\n\n'
    log,cl=build();txt+='## 7　量化先于概率写码的闭环检查\n\n'
    txt+='Q3 和 H2 都使用新的前向定价，在各自的独立原生编码中改变系数路径。Q3 写原始概率语法，H2 写 H1 概率语法。两者在两个开发片段和四个 QP 上逐帧重建相同。对每一个 Q3 输出，重新提取真实已改变的语法路径，在 H1 下重新生成码流并核对 H2 的文件摘要。这一核验与直接套用旧 Current 路径有本质差别。所有变化均有相应的原生像素重建和 PSNR。\n\n'
    price=trials/'reuse_means.csv'
    pairs=[('Current','H1'),('Current','Q3'),('Current','H1+Q3'),('Q3','H1+Q3'),('H1','H1+Q3')]+[(t,t+'+Q3')for t in ['K2','W1','M4']]
    txt+=table(['参考','候选','RaceHorsesC','FourPeople','两片等权'],[[a,'H2'if b=='H1+Q3'else b,*[m(b,a,c,'CE3',price)for c in ['C','E','CE']]]for a,b in pairs])
    txt+='K2、W1、M4 的加 Q3 结果用于检查新量化对既有模型是否还有价值。它们在 Q3 实际闭环路径上重写熵载荷，核对每次识别、原始载荷、重建摘要和四点 PSNR，并用旧版解码器独立验证。它们属于已改变路径上的重放，未将整套旧编码器逐个接入新量化器。没有附加解码器算法，但重建变化可能改变实际工作量，不能从算法相同推出严格的零实测时间差。\n\n'
    txt+='下表使用四曲线共同质量区间上的对数交互。比较对象依次为 Current、原路径的所列熵模型、Q3、在 Q3 路径使用所列模型。正数表示组合额外节省，单位为自然对数码率乘 100。模型共享收益和决策反馈两种效应都可能出现。\n\n'
    def inc(tag,title):
        a=[float(next(z['interaction']for z in cl if z['method']==tag and z['title']==title and z['component']==c))for c in 'yuv']
        return (6*a[0]+a[1]+a[2])/8
    txt+=table(['模型','RaceHorsesC','FourPeople'],[[s,n(inc(s,'RaceHorsesC')),n(inc(s,'FourPeople'))]for s in ['H1','K2','W1','M4']])
    txt+='H1 下两片的交互为正，幅度很小，只部分抵消了新搜索本身带来的损失。把 Q3 路径交给 K2、W1、M4，平均分别回退 0.0605%、0.0512%、0.0538%。三种已有模型都未显示新的平均压缩收益，不能将 H1 相对 Current 的整个节省计入既有方案的新增贡献。\n\n'
    txt+='### 重建变化与传播\n\n'
    rows0=[]
    for tag in ['Q1','Q2','D1','R1','Q3','H2']:
        l=[x for x in log if x['name']==tag]
        rows0.append([tag,*[str(sum(t['different']for t in l if t['poc']==j))+'/8'for j in range(3)]])
    txt+=table(['方案','首帧改变','第二帧改变','第三帧改变'],rows0)
    txt+='变化依据逐帧样本摘要。后两帧的变化可以来自当前路径的直接决策或前帧参考传播，不能只凭摘要把两者分开。没有额外干预变换基和模式筛选。此次实验支持在系数产生前使用价格，也限定了对收益归因的强度。三帧上首帧比重很大，不能把单个片段或单分量的改善推到长序列。\n'
    write(d/'06_physics.md',txt);sync()
if __name__=='__main__':emit()

