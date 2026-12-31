"""Recalculate every component and direct pair for S16 on the same original short curves."""
from common_report import *
from actual16 import versions,verify,inventory,primary,extra,alltags,manifest,folder,exe
from streams import prefix,count
from data13 import cohorts
part=outD/'part10'
archive=outD/'part8'
roots={'Current':'Current','E85-M':'E85-M','s13_high':'S13-22','s14_merge':'S14-26','s14_plain':'S14-28','s14_peak':'S14-30'}
candidates={x:'S16-'+str(p) for x,_,p in versions}
preferred={**roots,**candidates}
profiles={x:p for x,_,p in versions}
schemes={f'proj{j}':f'forecast16/group_main_{j}'for j in [26,28,30]}
clocks16=['pilot16','long16','ritual16','plus16','repeat16']
labels={'CE3':'C/E 三帧','CE32':'C/E 32 帧','B3':'B 三帧','CE3alt':'C/E 异位三帧','C32alt':'C 异位 32 帧','B8':'B 八帧'}
def aggregate(pts,dest,stem):
    curves=[];changes=[];means=[];classes=[]
    for scope in dict.fromkeys(x['scope']for x in pts):
        p={(x['title'],x['name'],int(x['qp'])):x for x in pts if x['scope']==scope}
        titles=sorted({v[0]for v in p})
        names=list(dict.fromkeys(k[1]for k in p))
        assert len(p)==len(titles)*4*len(names)==sum(x['scope']==scope for x in pts)
        parent=stem=='s16'
        if parent:assert len(names)==11 and set(names)==set(preferred)
        for i,m in enumerate(preferred if parent else names):
            if parent:refs=list(preferred)[:i]
            elif m in roots:continue
            else:refs=['Current','E85-M',{'proj26':'s14_merge','proj28':'s14_plain','proj30':'s14_peak'}[stem]]
            for ref in refs:
                bytitle=[]
                for title in titles:
                    val=curve(p,title,ref,m)
                    if parent:val['category']=p[title,m,22]['category']
                    bytitle.append(val)
                    for qp in [22,27,32,37]:changes.append(dict(curve(p,title,ref,m,qp),replaced=qp))
                def avg(a):
                    return dict(scope=scope,method=m,reference=ref,sequences=len(a),wins=sum(z['bd_611_pct']<0 for z in a),**{k:st.mean(z[k] for z in a)for k in BD})
                means.append(avg(bytitle));curves+=bytitle
                if parent:
                    for cat in sorted({z['category']for z in bytitle}):classes.append(dict(avg([z for z in bytitle if z['category']==cat]),category=cat))
    for suff,x in [('points',pts),('means',means),('curves',curves),('qp',changes),('class',classes)]:
        if x:save(dest/(stem+'_'+suff+'.csv'),x)
    print(stem,len(pts),len(curves),len(changes),flush=True)
    if stem=='s16':assert (len(pts),len(curves),len(changes))==(660,825,3300)
def build():
    verify()
    ids=json.loads((archive/'catalog.json').read_text())
    ids.update(S16=app_info('S16'),active_inputs=1377,frozen=sha(r/'freeze16.json'),decoder_budget_pct=108,versions={'s13_high':22,'s14_merge':26,'s14_plain':28,'s14_peak':30,**profiles},
              implementation={n:sha(t/n)for n in ['ledger16.py','facts16.cpp','innovation16.hpp','bank16.hpp','engine16.hpp','project16.py','smooth16.cpp','smooth16.py','range16.cpp','native16.py','actual16.py','gates16.py','panel16.py','repeat16.py','spot16.py','check_law16.py','record16.py']},
              cohorts=cohorts,screen=primary,validation=extra,per_group_timing=clocks16)
    write(part/'catalog.json',json.dumps(ids,indent=2))
    for name in ('bounds16.csv','freeze16.json','law16.json'):cp(r/name,part/name)
    assert len(rows(r/'gates16.csv'))==363
    cp(r/'gates16.csv',part/'gates.csv')
    cp(r/'smooth16data/means_main_28.csv',part/'nominal.csv')
    cp(r/'smooth16data/results_main_28.csv',part/'nominal_groups.csv')
    cp(folder/'checks.csv',part/'checks.csv')
    data=rows(folder/'points.csv')
    pt={(x['case'],x['name']):x for x in data}
    old={(x['case'],x['name']):x for x in rows(archive/'s14_points.csv')+rows(archive/'s14_market.csv')}
    assert len(pt)==len(data)==671
    checked=rows(part/'checks.csv')
    ix={(x['case'],x['algorithm']):x for x in checked}
    prev={x['case']:x['cur_sha']for x in rows(archive/'checks.csv')if x['algorithm']=='s14_merge'}
    assert len(checked)==len(ix)==305 and len(prev)==61
    for method in candidates:
        a=[x for x in checked if x['algorithm']==method]
        assert len(a)==61 and sum(int(x['checked'])for x in a)==1131
        for x in a:
            assert x['input']==pt[x['case'],method]['sha256']and x['cur_sha']==prev[x['case']]==x['output'] and x['frames']==x['checked']
            assert x['decoder']==ids['S16']['apps']['DecoderApp'] and int(x['profile'])==profiles[method]
    proofs=[]
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    for method in ['s16_expand','s16_expandB']:
        desc=r/'smoke16'/key/method
        z=json.loads((desc/'verified.json').read_text())
        assert z['exact'] and z['encoder']==ids['S16']['apps']['EncoderApp']and z['decoder']==ids['S16']['apps']['DecoderApp']
        assert z['input']==sha(desc/'stream.bin')==pt[key,method]['sha256']and z['output']==sha(desc/'encoder.yuv')==sha(desc/'rec.yuv')==prev[key]
        y,u,v=z.pop('psnr')
        for ie,val in zip('yuv',(y,u,v)):proof_same(val,pt[key,method]['psnr_'+ie+'_db'])
        proofs.append(dict(name=method,**z,psnr_y_db=y,psnr_u_db=u,psnr_v_db=v))
    save(part/'native.csv',proofs)
    out=[];market=[]
    for v in data:
        name,k,sc=v['name'],v['case'],v['scope'];rootval=old[k,'Current']
        if name in roots:
            before=old[k,name]
            assert v['sha256']==before['sha256'] and before['bits']==v['bits']and before['file_bits']==v['file_bits']
        isNative=any(v['sha256']==q['input']for q in proofs)
        v=dict(v,status=('native_exact' if isNative else 'replayed_decoded')if name in candidates else before['status'],cohort=sc,category=rootval['category'])
        if sc=='market':market.append(v)
        else:
            v['scope']=rootval['scope'];out.append(v)
    save(part/'s16_market.csv',market);aggregate(out,part,'s16')
    pieces=[];visits=[]
    for tag,k,n,p in inventory():
        if tag not in alltags:continue
        assert sha(p/'input.bin')==pt[k,'Current']['sha256']
        prices=rows(r/'fast16_main'/k/'prices.csv')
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
    for stage,source in schemes.items():
        points=rows(r/source/'points.csv');a=[]
        for scope,tags in [('CE3',['main']),('B3',['classB']),('CE32dev',['history','dev32'])]:
            a.extend(dict(x,cohort=x['scope'],scope=scope)for x in points if x['scope'] in tags)
        assert len(a)==len(points)
        aggregate(a,part/stage,stage)
    print('validated base records')
def timing():
    source={(x['case'],preferred[x['name']]):x for x in rows(folder/'points.csv')}
    ids=json.loads((part/'catalog.json').read_text())
    for stage in clocks16:
        srcdir=r/'clocks'/stage
        check_clock(srcdir)
        for v in rows(srcdir/'all.csv'):
            n=v['method'];x=source[v['case'],n]
            assert x['sha256']==v['stream']
            assert v['program']==(ids['reference'] if n=='Current'else ids['M'] if n=='E85-M' else ids['S13R1' if n.startswith('S13')else n.split('-')[0]]['apps']['DecoderApp'])
        for f in ('meta.json','means.csv','points.csv','all.csv'):cp(srcdir/f,part/stage/f)
        print('verified',stage)
if __name__=='__main__':
    if sys.argv[1]=='build':build()
    if sys.argv[1]=='timing':timing()
    if sys.argv[1]=='recheck':
        for stage in list(schemes)+['s16']:print(stage,recheck(part/stage if stage in schemes else part,stage))
    subprocess.run(['sync','-f',r],check=True)
