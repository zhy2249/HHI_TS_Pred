from data13 import *
from collections import Counter
def record():
    build_rates()
    ids=json.loads((outD/'part5/catalog.json').read_text())
    ids.update(S13R1=app_info('S13R1'),active_inputs=1373,frozen=sha(r/'freeze13.json'),versions={'s8_fused_hi':12,'s10_pair':18,'s10_pairLite':20,**{nm:v for nm,loc,v in versions}},
               implementation={n:sha(t/n)for n in ['radius13.hpp','hazard13.hpp','fit13.cpp','fit13b.cpp','price13.cpp','price13b.cpp','price13c.cpp','model13.py','native13.py','actual13r.py','data13.py','record13.py','gates13.py','clock13.py','fix13.py']},
               cohorts=cohorts,screen=['main','classB','history','dev32'],validation=['hold','extra','unseen32','market','freshB'])
    ids['S13_failed']=app_info('S13')
    write(part/'catalog.json',json.dumps(ids,indent=2))
    for f in ['freeze13.json','table13.csv','check13.csv']:cp(r/f,part/f)
    count=rows(part/'check13.csv')
    assert len(count)==36 and sum(sum(int(z[k])for k in list(z)[1:])for z in count)==17480832
    old=r/'versions/S13/HHI';new=r/'versions/S13R1/HHI'
    changed=[]
    for ln in (old/'E9-SHA256SUMS').read_text().splitlines():
        h,k=ln.split('  ',1);assert sha(old/k)==h
        if sha(new/k)!=h:changed.append(k)
    assert set(map(lambda z:Path(z).name,changed))=={'Atg9Paired.h','Atg85Config.h'}
    case0='lowdelay_RaceHorsesC_s224_f3_q37'
    fail=r/'confirm13'/case0/'s13_high';fixed=r/'confirm13r'/case0/'s13_high'
    assert sha(fail/'desired.bin')==sha(fixed/'desired.bin')==sha(r/'s13_high'/case0/'stream.bin')
    assert 'invalid split' in (fail/'decoder.log').read_text() and (fail/'decoder.log').read_text().count('(OK)')==1
    assert (fixed/'decoder.log').read_text().count('(OK)')==3
    import numpy as np
    arr=np.fromfile(r/'land6'/case0/'nodes.bin','<u4').reshape(-1,64)
    ticks=[int(arr[arr[:,0]==i,1][0])for i in range(1,4)]
    assert ticks==[9,11,15]
    write(part/'repair.json',json.dumps(dict(case=case0,changed=changed,input=sha(fixed/'desired.bin'),prior_frames=1,repaired_frames=3,initial_ticks=ticks),indent=2))
    names={'Current':'Current','E85-M':'E85-M','S8-12':'s8_fused_hi','S10-20':'s10_pairLite','S13-22':'s13_high','S13-24':'s13_lite'}
    srcs={(z['case'],z['name']):z for z in rows(r/'results13/bits.csv')}
    for name in ['pilot13','long13','ritual13']:
        a=r/'clocks'/name;check_clock(a)
        for x in rows(a/'all.csv'):
            k=x['method']
            assert srcs[x['case'],names[k]]['sha256']==x['stream']
            assert x['program']==(ids['reference']if k=='Current'else ids['M']if k=='E85-M'else ids['S13R1'if k.startswith('S13')else k.split('-')[0]]['apps']['DecoderApp'])
        for f in ['all.csv','points.csv','means.csv','meta.json']:cp(a/f,part/name/f)
    for fname,stage,anchor in [('angles13_main','generic','s10_pair'),('hazards13','geometry','s10_pair'),('events13','selective','s10_pair')]:
        y=rows(r/fname/'points.csv')
        a=[];b=[];c=[];d0=[]
        for scope,tags in [('CE3',['main']),('B3',['classB']),('CE32dev',['history','dev32'])]:
            records=[dict(x,cohort=x['scope'],scope=scope)for x in y if x['scope']in tags]
            p={(x['title'],x['name'],int(x['qp'])):x for x in records}
            assert len(p)==len(records)
            a+=records
            for m0 in sorted({k[1]for k in p}):
                if m0 in ('Current','E85-M','s10_pair','s10_pairLite','s8_fused_hi'):continue
                matched='s8_fused_hi'if m0 in ('where13_high','where13_high_intra') else 's10_pairLite' if m0 in ('where13_lite','where13_cap')else anchor
                for ref in ['Current','E85-M',matched]:
                    seq=[]
                    for label in sorted({k[0]for k in p}):
                        z=curve(p,label,ref,m0);seq.append(z)
                        for q in [22,27,32,37]:c.append(dict(curve(p,label,ref,m0,q),replaced=q))
                    b+=seq
                    d0.append(dict(scope=scope,method=m0,reference=ref,sequences=len(seq),wins=sum(v['bd_611_pct']<0 for v in seq),**{f:st.mean(v[f] for v in seq) for f in BD}))
        for suffix,z in [('points',a),('curves',b),('qp',c),('means',d0)]:save(part/stage/(stage+'_'+suffix+'.csv'),z)
        print(stage,recheck(part/stage,stage))
    c=Counter();z=rows(part/'s13_events.csv')
    for item in z:
        if item['cohort'] not in ('dev32','history','main','classB'):continue
        g='first' if item['frame']=='0' else 'after'
        for feat in ['sig','level','sig_visits','level_visits']:
            c[item['method'],g,feat]+=int(item[feat])
    save(part/'usage.csv',[dict(method=k,segment=g,**{a:c[k,g,a]for a in ['sig','level','sig_visits','level_visits']})for k in control for g in ('first','after')])
    evidence=json.loads((r/'angles13_main/double.json').read_text())
    assert len(evidence)==396 and all(x['sha256']==evidence[x['case']+'-'+x['name']]for x in rows(r/'angles13_main/points.csv'))
    subprocess.run(['sync','-f',r],check=True)
    print('verified S13')
if __name__=='__main__':record()
