from record16 import *
from collections import defaultdict
def calculate():
    out=[];cycles=[];test={}
    for ix,name in enumerate(clocks16):
        f=rows(r/'clocks'/name/'all.csv')
        assert len(f)==144
        cases=sorted({x['case']for x in f})
        slots={(x['method'],x['case'],int(x['cycle'])):float(x['cpu'])for x in f}
        def total(m,idx):return sum(st.median(slots[m,k,i]for i in idx)for k in cases)
        def stat(m,idx):return 100*total(m,idx)/total('Current',idx)
        for v in rows(r/'clocks'/name/'means.csv'):
            m=v['method'];center=stat(m,range(6))
            proof_same(center,v['pct_Current'])
            leave=[stat(m,[i for i in range(6)if i!=i0])for i0 in range(6)]
            raw=[stat(m,[i])for i in range(6)]
            for i,t0 in enumerate(raw):
                cycles.append(dict(panel=name,method=m,cycle=i,seconds=total(m,[i]),current=total('Current',[i]),pct=t0,drop_cycle_pct=leave[i]))
            result=dict(panel=name,method=m,pct=center,peak=float(v['peak']),low=min(raw),high=max(raw),n_above=sum(x>108 for x in raw),
                        omit_low=min(leave),omit_high=max(leave),cpu_all=100*sum(total(m,[i])for i in range(6))/sum(total('Current',[i])for i in range(6)))
            test[name,m]=result;out.append(result)
    save(part/'sensitivity.csv',out);save(part/'cycles.csv',cycles)
    intro='下表专列 S16-35。“逐轮”指每轮内对四点 CPU 秒求和后相比。“删一轮”按主方法在余下五轮重算，遍历全部六种删法，只用于敏感性检查。全部轮次都进入主要汇总。共用的画面与连续测量不作为独立随机样本。\n\n'
    intro+='|窗口|预定汇总|全部 CPU 秒比|逐轮范围|高于 108%|删一轮范围|\n|---|---:|---:|---:|---:|---:|\n'
    for name,cap in [('pilot16','三帧'),('long16','32 帧首批'),('ritual16','B 八帧'),('repeat16','32 帧复测')]:
        z=test[name,'S16-35']
        intro+=f"|{cap}|{z['pct']:.2f}%|{z['cpu_all']:.2f}%|{z['low']:.2f} 至 {z['high']:.2f}%|{z['n_above']}/6|{z['omit_low']:.2f} 至 {z['omit_high']:.2f}%|\n"
    rep=test['repeat16','S16-35']
    if rep['pct']<=108:
        intro+='\n按逐点中位数之和计算，S16-35 的三帧、B 八帧、32 帧首批和复测均在 108% 以内。'
    else:
        intro+='\nS16-35 的 32 帧首批汇总为 107.93%，但复测超过 108%。该版本未在全部组满足放宽后的目标。'
    intro+=f"32 帧首批六轮中有四轮按当轮总量计算超过 108%。首批最高单点 115.28%，复测最高单点 {rep['peak']:.2f}%。这些数据不足以保证每一轮、每个工作点或全帧都满足上限。\n\n"
    intro+='S16-34 的七片 C/E 32 帧和 B 八帧压缩率更好，但首批 32 帧解码开销为 110.43%。优先把 S16-35 作为压缩与开销的折中对照。若更重视时间余量，S16-32 补组为 107.49%，S16-33 为 107.44%。S16-32 在 C/E 七片和 RitualDance 八帧的压缩收益更大，S16-33 在 B 两片三帧直接优于 S16-32 约 0.00465%。补组没有独立复测，不能把 0.05 个时间百分点的差异解释为稳健的排序。'
    write(t/'verdict16.md',intro)
    insert(part/'README.md','## 原生解码时间','[逐轮汇总与删除敏感性](cycles.csv) · [全轮范围和删一轮范围](sensitivity.csv)。current 和 seconds 按四点求和，删一轮范围覆盖所有六种保留五轮的情形，主结果仍使用六轮。','cycles.csv')
    print(intro)
if __name__=='__main__':calculate()
