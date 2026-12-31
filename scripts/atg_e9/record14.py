"""Recalculate every component and direct pair for S14 on the same original short curves."""
from common_report import *
from actual14 import versions,verify,inventory,primary,extra,alltags,manifest,folder,exe
from streams import prefix,count
from data13 import cohorts
part=outD/'part8'
archive=outD/'part7'
roots={'Current':'Current','E85-M':'E85-M','s8_fused_hi':'S8-12','s10_pairLite':'S10-20','s13_high':'S13-22','s13_lite':'S13-24'}
candidates={x:'S14-'+str(p) for x,_,p in versions}
preferred={**roots,**candidates}
profiles={x:p for x,_,p in versions}
schemes={'static':'frontier14','online':'coherence14','reuse':'share14','center':'region14'}
clocks14=['pilot14','long14','ritual14','plus14']
labels={'CE3':'C/E 三帧','CE32':'C/E 32 帧','B3':'B 三帧','CE3alt':'C/E 异位三帧','C32alt':'C 异位 32 帧','B8':'B 八帧'}
def aggregate(pts,dest,stem):
    curves=[];changes=[];means=[];classes=[]
    for scope in dict.fromkeys(x['scope']for x in pts):
        p={(x['title'],x['name'],int(x['qp'])):x for x in pts if x['scope']==scope}
        titles=sorted({v[0]for v in p})
        names=list(dict.fromkeys(k[1]for k in p))
        assert len(p)==len(titles)*4*len(names)==sum(x['scope']==scope for x in pts)
        parent=stem=='s14'
        if parent:assert len(names)==11 and set(names)==set(preferred)
        for i,m in enumerate(preferred if parent else names):
            if parent:refs=list(preferred)[:i]
            elif m in roots:continue
            else:refs=['Current','E85-M','s10_pairLite']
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
    if stem=='s14':assert (len(pts),len(curves),len(changes))==(660,825,3300)
def build():
    verify()
    ids=json.loads((archive/'catalog.json').read_text())
    ids.update(S14=app_info('S14'),active_inputs=1375,frozen=sha(r/'freeze14.json'),versions={'s8_fused_hi':12,'s10_pairLite':20,'s13_high':22,'s13_lite':24,**profiles},
              implementation={n:sha(t/n)for n in ['emit14.py','coherence14.h','learn14.cpp','learn14c.cpp','learn14d.cpp','audit14.py','audit14.cpp','price14.cpp','price14b.cpp','price14c.cpp','price14d.cpp','record14.py','actual14.py','spot14.py','gates14.py','panel14.py']},
              cohorts=cohorts,screen=primary,validation=extra,per_group_timing=clocks14)
    write(part/'catalog.json',json.dumps(ids,indent=2))
    for name in ('table14.csv','freeze14.json','check14.csv','oracle14.csv'):cp(r/name,part/name)
    assert sha(part/'check14.csv')==sha(archive/'check13.csv')
    assert len(rows(r/'gates14.csv'))==298
    cp(r/'gates14.csv',part/'gates.csv')
    cp(folder/'checks.csv',part/'checks.csv')
    data=rows(folder/'points.csv')
    pt={(x['case'],x['name']):x for x in data}
    old={(x['case'],x['name']):x for x in rows(archive/'s13_points.csv')+rows(archive/'s13_market.csv')}
    assert len(pt)==len(data)==671
    checked=rows(part/'checks.csv')
    ix={(x['case'],x['algorithm']):x for x in checked}
    prev={x['case']:x['cur_sha']for x in rows(archive/'checks.csv')if x['algorithm']=='s13_high'}
    assert len(checked)==len(ix)==305 and len(prev)==61
    for method in candidates:
        a=[x for x in checked if x['algorithm']==method]
        assert len(a)==61 and sum(int(x['checked'])for x in a)==1131
        for x in a:
            assert x['input']==pt[x['case'],method]['sha256']and x['cur_sha']==prev[x['case']]==x['output'] and x['frames']==x['checked']
            assert x['decoder']==ids['S14']['apps']['DecoderApp'] and int(x['profile'])==profiles[method]
    proofs=[]
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    for method in ['s14_merge','s14_plain']:
        desc=r/'smoke14'/key/method
        z=json.loads((desc/'verified.json').read_text())
        assert z['exact'] and z['encoder']==ids['S14']['apps']['EncoderApp']and z['decoder']==ids['S14']['apps']['DecoderApp']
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
    save(part/'s14_market.csv',market);aggregate(out,part,'s14')
    pieces=[];visits=[]
    for tag,k,n,p in inventory():
        if tag not in alltags:continue
        assert sha(p/'input.bin')==pt[k,'Current']['sha256']
        prices=rows(r/'region14_parent'/k/'detail.csv');events=rows(r/'region14_parent'/k/'reuse.csv')
        assert len(prices)==n*2 and len(events)==n
        for segment,start,end in [('first',0,1),('later',1,n)]:
            cnt={f:sum(int(v[f])for v in events[start:end])for f in ('total','fine','tier8','hold','save')}
            counts={f:sum(int(v['n']) for v in prices[2*start:2*end] if v['group']==f)for f in ('Sig','Level')}
            visits.append(dict(case=k,cohort=tag,segment=segment,frames=end-start,**cnt,**counts))
        streams={}
        for method in list(candidates)+['s10_pairLite','s8_fused_hi','s13_high','s13_lite']:
            f=(r/method/k/'stream.bin').read_bytes()
            v=pt[k,method]
            assert hashlib.sha256(f).hexdigest()==v['sha256'] and count(f)==int(v['bits'])and len(f)*8==int(v['file_bits'])
            streams[method]=(count(f),count(prefix(f,1)))
        assert len({sha(r/m/k/'0.rbsp')for m in candidates})==1
        for m in candidates:
            for baseline in (['s13_high','s8_fused_hi'] if m=='s14_peak' else ['s10_pairLite','s13_lite']):
                f,a=streams[m];g,b=streams[baseline]
                pieces.append(dict(cohort=tag,case=k,method=m,reference=baseline,frames=n,qp=pt[k,m]['qp'],bits=f,ref_bits=g,delta_bits=f-g,idr_delta=a-b,after_idr_delta=f-a-g+b))
    save(part/'s14_pieces.csv',pieces);save(part/'visits.csv',visits)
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
    for stage in clocks14:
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
        for stage in list(schemes)+['s14']:print(stage,recheck(part/stage if stage in schemes else part,stage))
    subprocess.run(['sync','-f',r],check=True)
