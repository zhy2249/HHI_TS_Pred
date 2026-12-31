from foundation import *
s=(t/'record16.py').read_text().replace('for S16 on','for S17 on').replace('from actual16','from actual17').replace("outD/'part10'","outD/'part11'").replace("outD/'part8'","outD/'part10'")
i=s.index('roots=');j=s.index('preferred=',i)
s=s[:i]+'''roots={'Current':'Current','E85-M':'E85-M','s14_merge':'S14-26','s14_plain':'S14-28','s14_peak':'S14-30','s16_batch':'S16-32','s16_expand':'S16-34','s16_expandB':'S16-35'}
candidates={x:'S17-'+str(p) for x,_,p in versions}
'''+s[j:]
s=s.replace("schemes={f'proj{j}':f'forecast16/group_main_{j}'for j in [26,28,30]}","schemes={'screen':'cost17'}")
s=s.replace("clocks16=['pilot16','long16','ritual16','plus16','repeat16']","clocks17=['pilot17','long17','ritual17','repeat17']").replace('clocks16','clocks17')
s=s.replace("stem=='s16'","stem=='s17'").replace("{'proj26':'s14_merge','proj28':'s14_plain','proj30':'s14_peak'}[stem]","'s16_expandB'")
i=s.index('    ids.update(');j=s.index('    cp(folder/',i)
s=s[:i]+'''    ids.update(S17=app_info('S17'),active_inputs=1377,frozen=sha(r/'freeze17.json'),decoder_budget_pct=108,versions={'s14_merge':26,'s14_plain':28,'s14_peak':30,'s16_batch':32,'s16_expand':34,'s16_expandB':35,**profiles},
              implementation={n:sha(t/n)for n in ['stopping17.cpp','native17.py','stop17.py','actual17.py','gates17.py','panel17.py','spot17.py','record17.py','law17.py']},
              cohorts=cohorts,screen=primary,validation=extra,per_group_timing=clocks17)
    write(part/'catalog.json',json.dumps(ids,indent=2))
    for name in ('law17.json','freeze17.json'):cp(r/name,part/name)
    assert len(rows(r/'gates17.csv'))==405
    cp(r/'gates17.csv',part/'gates.csv')
''' +s[j:]
s=s.replace("archive/'s14_points.csv'","archive/'s16_points.csv'").replace("archive/'s14_market.csv'","archive/'s16_market.csv'").replace("if x['algorithm']=='s14_merge'","if x['algorithm']=='s16_expandB'")
s=s.replace('len(ix)==305','len(ix)==183').replace("ids['S16']['apps']","ids['S17']['apps']").replace("for method in ['s16_expand','s16_expandB']:","for method in ['s17_cut','s17_budget']:").replace("r/'smoke16'","r/'smoke17'")
s=s.replace("save(part/'s16_market.csv',market);aggregate(out,part,'s16')","save(part/'s17_market.csv',market);aggregate(out,part,'s17')")
i=s.index("        prices=rows");j=s.index('    for stage,source in schemes',i)
s=s[:i]+'''        prices=rows(r/'stop17_anchor'/k/'ledger.csv')
        assert len(prices)==12*n
        for name in ('cut','budget','coeff','anchor','basic','untouched'):
            a=[v for v in prices if v['arm']==name]
            assert len(a)==n
            for segment,start,end in [('first',0,1),('later',1,n)]:
                vals={f:sum(int(v[f])for v in a[start:end])for f in ('regular','skips','old_level','dynamic','ticks','high','cheap','bits')}
                visits.append(dict(case=k,cohort=tag,segment=segment,method=name,frames=end-start,price=sum(float(x['price'])for x in a[start:end]),**vals))
        streams={}
        for method in list(candidates)+['s16_batch','s16_expand','s16_expandB','s14_merge','s14_plain','s14_peak']:
            file=r/method/k/'stream.bin'
            f=file.read_bytes();v=pt[k,method]
            assert sha(file)==v['sha256']and count(f)==int(v['bits'])and len(f)*8==int(v['file_bits'])
            streams[method]=(count(f),count(prefix(f,1)))
        for m in candidates:
            assert sha(r/m/k/'0.rbsp')==sha(r/'s16_expandB'/k/'0.rbsp')
            for baseline in ('s16_batch','s16_expandB'):
                f,a=streams[m];g,b=streams[baseline]
                pieces.append(dict(cohort=tag,case=k,method=m,reference=baseline,frames=n,qp=pt[k,m]['qp'],bits=f,ref_bits=g,delta_bits=f-g,idr_delta=a-b,after_idr_delta=f-a-g+b))
        for i in range(n):
            ab={x['arm']:x for x in prices if int(x['frame'])==i}
            assert len(ab)==12
            assert int(ab['cut']['skips'])==int(ab['budget']['skips'])
            assert int(ab['cut']['high'])==int(ab['anchor']['high'])
            assert int(ab['budget']['high'])<=int(ab['anchor']['high'])
            if not int(ab['cut']['skips']):assert sha(r/'s17_cut'/k/f'{i}.rbsp')==sha(r/'s16_expandB'/k/f'{i}.rbsp')
    save(part/'s17_pieces.csv',pieces);save(part/'visits.csv',visits)
''' +s[j:]
s=s.replace("list(schemes)+['s16']","list(schemes)+['s17']")
(t/'record17.py').write_text(s)
print('prepared records')

