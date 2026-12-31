from foundation import *
s=(t/'record14.py').read_text().replace('on the same original','on the same original')
s=s.replace('from actual14','from actual16').replace("outD/'part8'","outD/'part10'").replace("outD/'part7'","outD/'part8'")
s=s.replace("'s8_fused_hi':'S8-12','s10_pairLite':'S10-20','s13_high':'S13-22','s13_lite':'S13-24'","'s13_high':'S13-22','s14_merge':'S14-26','s14_plain':'S14-28','s14_peak':'S14-30'")
s=s.replace("'S14-'+str(p)","'S16-'+str(p)").replace('for S14 on','for S16 on')
s=s.replace("schemes={'static':'frontier14','online':'coherence14','reuse':'share14','center':'region14'}","schemes={f'proj{j}':f'forecast16/group_main_{j}'for j in [26,28,30]}")
s=s.replace('clocks14','clocks16').replace("['pilot14','long14','ritual14','plus14']","['pilot16','long16','ritual16','plus16']")
s=s.replace("stem=='s14'","stem=='s16'").replace("'s10_pairLite']","{'proj26':'s14_merge','proj28':'s14_plain','proj30':'s14_peak'}[stem]]")
s=s.replace("S14=app_info('S14'),active_inputs=1375,frozen=sha(r/'freeze14.json'),versions={'s8_fused_hi':12,'s10_pairLite':20,'s13_high':22,'s13_lite':24,**profiles}", "S16=app_info('S16'),active_inputs=1377,frozen=sha(r/'freeze16.json'),decoder_budget_pct=108,versions={'s13_high':22,'s14_merge':26,'s14_plain':28,'s14_peak':30,**profiles}")
i=s.index('implementation={');j=s.index('              cohorts=',i)
s=s[:i]+'''implementation={n:sha(t/n)for n in ['ledger16.py','facts16.cpp','innovation16.hpp','bank16.hpp','engine16.hpp','project16.py','smooth16.cpp','smooth16.py','range16.cpp','native16.py','actual16.py','gates16.py','panel16.py','spot16.py','record16.py']},
''' +s[j:]
i=s.index("    for name in ('table14");j=s.index("    cp(folder/'checks",i)
s=s[:i]+'''    for name in ('bounds16.csv','freeze16.json'):cp(r/name,part/name)
    assert len(rows(r/'gates16.csv'))==363
    cp(r/'gates16.csv',part/'gates.csv')
    cp(r/'smooth16data/means_main_28.csv',part/'nominal.csv')
    cp(r/'smooth16data/results_main_28.csv',part/'nominal_groups.csv')
''' +s[j:]
s=s.replace("archive/'s13_points.csv'","archive/'s14_points.csv'").replace("archive/'s13_market.csv'","archive/'s14_market.csv'").replace("if x['algorithm']=='s13_high'","if x['algorithm']=='s14_merge'")
s=s.replace("ids['S14']['apps']","ids['S16']['apps']").replace("for method in ['s14_merge','s14_plain']:","for method in ['s16_expand','s16_expandB']:").replace("r/'smoke14'","r/'smoke16'")
s=s.replace("save(part/'s14_market.csv',market);aggregate(out,part,'s14')","save(part/'s16_market.csv',market);aggregate(out,part,'s16')")
i=s.index("        prices=rows");j=s.index("    for stage,source in schemes",i)
s=s[:i]+'''        prices=rows(r/'fast16_main'/k/'prices.csv')
        assert len(prices)==7*n
        for name in ('main','batch','light','expand','expandB','ref','extra'):
            a=[v for v in prices if v['method']==name]
            assert len(a)==n and all(int(x['live'])==1212 for x in a)
            for segment,start,end in [('first',0,1),('later',1,n)]:
                vals={f:sum(int(v[f])for v in a[start:end])for f in ('count','visits','eligible','added','changes','bits')}
                visits.append(dict(case=k,cohort=tag,segment=segment,method=name,frames=end-start,price=sum(float(x['price'])for x in a[start:end]),**vals))
        streams={}
        for method in list(candidates)+['s14_merge','s14_plain','s14_peak','s13_high']:
            file=r/method/k/'stream.bin'
            f=file.read_bytes();v=pt[k,method]
            assert sha(file)==v['sha256']and count(f)==int(v['bits'])and len(f)*8==int(v['file_bits'])
            streams[method]=(count(f),count(prefix(f,1)))
        for a,b in [('s16_main','s16_expand'),('s16_batch','s16_expandB')]:
            assert sha(r/a/k/'0.rbsp')==sha(r/b/k/'0.rbsp')
        for m in candidates:
            for baseline in (['s14_merge','s14_plain'] if m=='s16_light' else ['s14_merge','s14_peak']):
                f,a=streams[m];g,b=streams[baseline]
                pieces.append(dict(cohort=tag,case=k,method=m,reference=baseline,frames=n,qp=pt[k,m]['qp'],bits=f,ref_bits=g,delta_bits=f-g,idr_delta=a-b,after_idr_delta=f-a-g+b))
    save(part/'s16_pieces.csv',pieces);save(part/'visits.csv',visits)
    active=rows(r/'cost16_dev/points.csv')+rows(r/'cost16_late/points.csv')
    assert len(active)==671
    for x in active:
        if x['name']!='expanded_base':assert pt[x['case'],x['name']]['sha256']==x['sha256']
    extra16=[dict(x,scope=old[x['case'],'Current']['scope'])for x in active if x['name']=='expanded_base']
    save(part/'extra.csv',extra16)
    dist=[]
    for sc in cohorts:
        p={(v['title'],v['name'],int(v['qp'])):v for v in extra16+out if v['scope']==sc}
        for title in sorted({k[0]for k in p}):
            for ref,cand in [('s14_merge','expanded_base'),('expanded_base','s16_expand'),('expanded_base','s16_expandB')]:
                dist.append(curve(p,title,ref,cand))
    save(part/'interaction.csv',dist)
''' +s[j:]
s=s.replace("list(schemes)+['s14']","list(schemes)+['s16']")
(t/'record16.py').write_text(s)
print(s[s.index('            if parent:refs'):s.index('            for ref in refs:')])

