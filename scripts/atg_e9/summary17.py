from record17 import *
def collect():
    ver=json.loads((r/'freeze17.json').read_text())
    assert ver['decoder_reference_percent']==108
    views=rows(part/'visits.csv');cost=[]
    for sc,tags in cohorts.items():
        for name in ['anchor','cut','budget','coeff']:
            v=[x for x in views if x['cohort']in tags and x['method']==name and x['segment']=='later']
            cost.append(dict(scope=sc,method=name,**{k:sum(int(x[k])for x in v)for k in ['regular','skips','old_level','dynamic','ticks','high','bits']}))
    save(part/'totals.csv',cost)
    price=rows(part/'s17_means.csv')
    ix={(x['scope'],x['method'],x['reference']):x for x in price}
    seq=rows(part/'s17_curves.csv')
    proxy=[]
    for m in list(preferred)[1:]:
        z=[x for x in seq if x['method']==m and x['reference']=='Current'and x['scope']in ['CE3','B3']]
        assert len(z)==4 and all(int(x['frames'])==3 for x in z)
        proxy.append(dict(method=m,reference='Current',titles=len(z),frames=3,**{b:st.mean(float(t[b])for t in z)for b in BD}))
    save(part/'common3.csv',proxy)
    cpu={};cycles=[];sensitivity=[]
    for stage in clocks17:
        check_clock(part/stage)
        info=json.loads((part/stage/'meta.json').read_text())
        assert len(info['cases'])==4
        f=rows(part/stage/'all.csv');assert len(f)==144
        M={(z['case'],z['method'],int(z['cycle'])):float(z['cpu'])for z in f}
        for z in rows(part/stage/'means.csv'):
            m=z['method']
            def value(j):return sum(M[k,m,j]for k in info['cases'])
            baseline=lambda j:sum(M[k,'Current',j]for k in info['cases'])
            ratios=[100*value(i)/baseline(i)for i in range(6)]
            ratio=100*sum(value(i)for i in range(6))/sum(baseline(i)for i in range(6))
            for i in range(6):cycles.append(dict(stage=stage,method=m,cycle=i,seconds=value(i),current=baseline(i),percent=ratios[i]))
            peak=max(float(v['pct_Current'])for v in rows(part/stage/'points.csv')if v['method']==m)
            proof_same(peak,z['peak'])
            v=dict(stage=stage,method=m,seconds=float(z['seconds']),pct=float(z['pct_Current']),full=ratio,lo=min(ratios),hi=max(ratios),over=sum(q>108 for q in ratios),peak=peak)
            cpu[stage,m]=v;sensitivity.append(v)
    save(part/'rounds.csv',cycles);save(part/'summary.csv',sensitivity)
    native=rows(part/'native.csv');assert len(native)==4
    assert all(x['exact']=='True'and x['output']==next(z['cur_sha']for z in rows(part/'checks.csv')if z['case']==x['case']and z['algorithm']==x['name'])for x in native)
    k='lowdelay_RaceHorsesC_s224_f3_q32'
    assert sum(int(v['skips'])for v in views if v['case']==k and v['method']=='cut')==1849
    high=lambda name:sum(int(v['high'])for v in views if v['case']==k and v['method']==name)
    assert high('anchor')-high('budget')==124
    return cost,ix,proxy,cpu,native
def report():
    costs,ix,proxy,cpu,native=collect()
    s=(t/'finish17.md').read_text().replace('；','。').replace('720 次等以前轮次的结果只作历史记录，不与本轮混合。','本轮共 576 次计时，早期版本在其它批次的计时不参与本轮汇总。')
    a='按相同轨迹汇总非首帧，skips 表示 36 与 37 共同省略的增强次数。高档访问量是节点调用次数，不能视为总访存次数或 CPU 周期。\n\n|范围|常规位|skips|35 和 36 的高档节点|37 的高档节点|\n|---|---:|---:|---:|---:|\n'
    for sc in ['CE32','B8','B3','CE3']:
        d0={v['method']:v for v in costs if v['scope']==sc}
        assert d0['cut']['skips']==d0['budget']['skips']
        a+=f"|{labels[sc]}|{d0['cut']['regular']:,}|{d0['cut']['skips']:,}|{d0['anchor']['high']:,}|{d0['budget']['high']:,}|\n"
    s=s.replace('@VISITS@',a)
    a='|范围|方法|对 Current|对 E85-M|对 S16-35|对 S16-32|\n|---|---|---:|---:|---:|---:|\n'
    ledger='|窗口|方法|参考|Y|U|V|6:1:1|状态|\n|---|---|---|---:|---:|---:|---|\n'
    for sc in ('CE32','B3','B8','CE3','CE3alt','C32alt'):
        for m,label in candidates.items():
            refs=['Current','E85-M','s16_expandB','s16_batch']
            if sc in ('CE32','B3','B8','CE3'):
                a+=f'|{labels[sc]}|{label}|'+'|'.join(pct(ix[sc,m,ref]['bd_611_pct'],5)for ref in refs)+'|\n'
            for ref in refs:
                v=ix[sc,m,ref];ledger+=f"|{labels[sc]}|{label}|{preferred[ref]}|{values(v)}|{v['sequences']} 片四点齐，重写和原生解码|\n"
    s=s.replace('@RATES@',a)
    a='为避免混合不同长度，另把四条三帧开发片名等权汇总。以下对照只反映这四个位置，不代表十二片名的综合结论。\n\n|方法|Y|U|V|6:1:1|\n|---|---:|---:|---:|---:|\n'
    for z in proxy:
        if z['method']=='E85-M'or z['method'].startswith(('s16','s17')):a+='|'+preferred[z['method']]+'|'+values(z)+'|\n'
    s=s.replace('@COMMON@',a)
    a='|范围|方法|CPU 秒|预定汇总|全部秒数比|最高单点|\n|---|---|---:|---:|---:|---:|\n'
    for stage,desc in zip(clocks17,['三帧','32 帧首批','B 八帧','32 帧复测']):
        for m in ['Current','E85-M','S16-35','S17-36','S17-37','S17-38']:
            v=cpu[stage,m];a+=f"|{desc}|{m}|{v['seconds']:.4f}|{v['pct']:.2f}%|{v['full']:.2f}%|{v['peak']:.2f}%|\n"
    s=s.replace('@TIMES@',a)
    b={(z['name'],int(z['case'][-2:])):int(z['bits']) for z in native}
    e=f"""三档各核验 61 个原生解码窗口，共 183 份码流、3,393 帧次。逐帧 MD5 及完整重建摘要和重训练 Current 一致。另有 405 项控制及兼容性检查，包含预期拒绝和帮助命令。

RaceHorsesC 224 起三帧使用原始视频独立复编码。QP37 未触发密度条件，36 和 37 分别得到 {b['s17_cut',37]:,} 与 {b['s17_budget',37]:,} 位。QP32 触发 1,849 次显著性跳过，37 额外减少 124 次高档节点访问，分别得到 {b['s17_cut',32]:,} 与 {b['s17_budget',32]:,} 位。四个原生编码点均与独立重放逐字节一致，编码和解码重建逐样本一致。S17-38 仅做重写与原生解码。"""
    s=s.replace('@NATIVE@',e).replace('@SUMMARY@',(t/'judgement17.md').read_text().strip())
    write(d/'27_close.md',s)
    write(part/'README.md',(t/'index17.md').read_text())
    links('part11','27_close.md','E9.17　高密度区域的开销与收尾','LB_HIGH，NumSignPred=4，步长 1。15 个四点位置，MarketPlace 单点。原生复编码四点另列。无正式全帧结果。\n\n'+ledger,'用户要求在本轮测试结束后暂停。三档各 61 个短流原生解码，四点独立复编码。S17-36 在七片 C/E 32 帧、B 双片三帧和 RitualDance 八帧对 Current 的 6:1:1 分别为 −2.24808%、−1.10748% 和 −1.64275%。时间按同批重训练 Current 的 108% 评价，首批与复测分列。')
    print('report',len(s),'records',len(ix))
if __name__=='__main__':
    if 'publish' in sys.argv:report()
    else:
        _,_,_,cpu,_=collect()
        for k,v in cpu.items():
            if k[1].startswith('S'):print(k,*[round(v[c],3)for c in ('pct','peak','full')],v['over'])
    subprocess.run(['sync','-f',w],check=True)
