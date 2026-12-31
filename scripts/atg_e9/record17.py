"""Recalculate every component and direct pair for S17 on the same original short curves."""
from common_report import *
from actual17 import versions,verify,inventory,primary,extra,alltags,manifest,folder,exe
from streams import prefix,count
from data13 import cohorts
part=outD/'part11'
archive=outD/'part10'
roots={'Current':'Current','E85-M':'E85-M','s14_merge':'S14-26','s14_plain':'S14-28','s14_peak':'S14-30','s16_batch':'S16-32','s16_expand':'S16-34','s16_expandB':'S16-35'}
candidates={x:'S17-'+str(p) for x,_,p in versions}
preferred={**roots,**candidates}
profiles={x:p for x,_,p in versions}
schemes={'screen':'cost17'}
clocks17=['pilot17','long17','ritual17','repeat17']
labels={'CE3':'C/E 三帧','CE32':'C/E 32 帧','B3':'B 三帧','CE3alt':'C/E 异位三帧','C32alt':'C 异位 32 帧','B8':'B 八帧'}
def aggregate(pts,dest,stem):
    curves=[];changes=[];means=[];classes=[]
    for scope in dict.fromkeys(x['scope']for x in pts):
        p={(x['title'],x['name'],int(x['qp'])):x for x in pts if x['scope']==scope}
        titles=sorted({v[0]for v in p})
        names=list(dict.fromkeys(k[1]for k in p))
        assert len(p)==len(titles)*4*len(names)==sum(x['scope']==scope for x in pts)
        parent=stem=='s17'
        if parent:assert len(names)==11 and set(names)==set(preferred)
        for i,m in enumerate(preferred if parent else names):
            if parent:refs=list(preferred)[:i]
            elif m in roots:continue
            else:refs=['Current','E85-M','s16_expandB']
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
    if stem=='s17':assert (len(pts),len(curves),len(changes))==(660,825,3300)
def build():
    verify()
    ids=json.loads((archive/'catalog.json').read_text())
    ids.update(S17=app_info('S17'),active_inputs=1377,frozen=sha(r/'freeze17.json'),decoder_budget_pct=108,versions={'s14_merge':26,'s14_plain':28,'s14_peak':30,'s16_batch':32,'s16_expand':34,'s16_expandB':35,**profiles},
              implementation={n:sha(t/n)for n in ['stopping17.cpp','native17.py','stop17.py','actual17.py','gates17.py','panel17.py','spot17.py','record17.py','active17.py']},
              cohorts=cohorts,screen=primary,validation=extra,per_group_timing=clocks17)
    write(part/'catalog.json',json.dumps(ids,indent=2))
    for name in ('freeze17.json',):cp(r/name,part/name)
    assert len(rows(r/'gates17.csv'))==405
    cp(r/'gates17.csv',part/'gates.csv')
    cp(folder/'checks.csv',part/'checks.csv')
    data=rows(folder/'points.csv')
    pt={(x['case'],x['name']):x for x in data}
    old={(x['case'],x['name']):x for x in rows(archive/'s16_points.csv')+rows(archive/'s16_market.csv')}
    assert len(pt)==len(data)==671
    checked=rows(part/'checks.csv')
    ix={(x['case'],x['algorithm']):x for x in checked}
    prev={x['case']:x['cur_sha']for x in rows(archive/'checks.csv')if x['algorithm']=='s16_expandB'}
    assert len(checked)==len(ix)==183 and len(prev)==61
    for method in candidates:
        a=[x for x in checked if x['algorithm']==method]
        assert len(a)==61 and sum(int(x['checked'])for x in a)==1131
        for x in a:
            assert x['input']==pt[x['case'],method]['sha256']and x['cur_sha']==prev[x['case']]==x['output'] and x['frames']==x['checked']
            assert x['decoder']==ids['S17']['apps']['DecoderApp'] and int(x['profile'])==profiles[method]
    proofs=[]
    for qp in (37,32):
        key='lowdelay_RaceHorsesC_s224_f3_q'+str(qp)
        for method in ['s17_cut','s17_budget']:
            desc=r/'smoke17'/key/method
            z=json.loads((desc/'verified.json').read_text())
            assert z['exact'] and z['encoder']==ids['S17']['apps']['EncoderApp']and z['decoder']==ids['S17']['apps']['DecoderApp']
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
    save(part/'s17_market.csv',market);aggregate(out,part,'s17')
    pieces=[];visits=[];unchanged=0
    for tag,k,n,p in inventory():
        if tag not in alltags:continue
        assert sha(p/'input.bin')==pt[k,'Current']['sha256']
        prices=rows(r/'stop17_anchor'/k/'ledger.csv')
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
            if not int(ab['cut']['skips']):
                unchanged+=1
                assert sha(r/'s17_cut'/k/f'{i}.rbsp')==sha(r/'s16_expandB'/k/f'{i}.rbsp')
    assert unchanged==680;print('matched unmodified entropy payloads',unchanged)
    save(part/'s17_pieces.csv',pieces);save(part/'visits.csv',visits)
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
    for stage in clocks17:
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
        for stage in list(schemes)+['s17']:print(stage,recheck(part/stage if stage in schemes else part,stage))
    subprocess.run(['sync','-f',r],check=True)
