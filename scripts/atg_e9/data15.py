"""Cross-check 61 offline sign-response samples and their independent arithmetic inverse traces."""
from common_report import *
from data13 import cohorts
from combine import inventory
from streams import count
from itertools import product
from tree15 import tree
area=r/'sign15';part=outD/'part9'
methods=['ep15_full','ep15_large','ep15_pairs']
focus=['Current','E85-M','s14_merge']+methods
def records():
    spec=json.loads((area/'frozen.json').read_text())
    for k,h in spec['hashes'].items():assert sha(w/k)==h
    cp(area/'frozen.json',part/'frozen.json')
    existing=rows(outD/'part8/s14_points.csv')+rows(outD/'part8/s14_market.csv')
    rootref={(z['case'],z['name']):z for z in existing}
    y=rows(r/'s15_main/points.csv')+rows(r/'s15_hold/points.csv')
    assert len(y)==61*6,len(y)
    p={(x['case'],x['name']):x for x in y};assert len(p)==len(y)
    proof=rows(area/'verification_main.csv')+rows(area/'verification_hold.csv')
    assert len(proof)==61 and sum(int(z['frames'])for z in proof)==1131
    ver={z['case']:z for z in proof};assert len(ver)==61
    for z in proof:
        k=z['case']
        assert z['binary']==sha(area/'probe/EpSigns')and z['words']==sha(area/k/'words.u32')and z['input']==rootref[k,'Current']['sha256']
        assert z['log']==sha(area/k/'decoder.log')
    save(part/'observations.csv',proof)
    aux=rows(area/'verified.csv')
    assert len(aux)==57 and sum(int(x['bits'])for x in aux)==2281852
    for k in [x['case']for x in aux]:
        if k in ver:assert next(x for x in aux if x['case']==k)['words']==ver[k]['words']
    save(part/'training.csv', [x for x in aux if x['case']not in ver])
    costs=[];pts=[];single=[]
    for z in y:
        k=z['case'];c=z['name'];sc=z['scope']
        before=rootref[k,'Current'];base=p[k,'s14_merge']
        if c in focus[:3]:
            orig=rootref[k,c];assert z['sha256']==orig['sha256']and z['bits']==orig['bits']and z['file_bits']==orig['file_bits']
        else:
            u=(r/c/k/'stream.bin').read_bytes()
            assert sha(r/c/k/'stream.bin')==z['sha256']and count(u)==int(z['bits']) and len(u)*8==int(z['file_bits'])
            price=rows(r/'ep15_base'/k/'test.csv')
            v=[x for x in price if 'ep15_'+x['method']==c]
            n=int(z['frames'])
            assert len(price)==4*n and len(v)==n and sum(int(x['n'])for x in v)==int(ver[k]['bits'])
            values={col:sum(float(x[col])for x in v)for col in ['net_price','local','feedback']}
            proof_same(values['net_price'],values['local']+values['feedback'])
            raw=8*sum(int(x['first_bytes'])-int(x['last_bytes']) for x in v)
            for j,x in enumerate(v):
                assert int(x['frame'])==j and int(x['last_bytes'])==(r/c/k/f'{j}.rbsp').stat().st_size
                assert sha(r/'ep15_base'/k/f'{j}.rbsp')==sha(r/'s14_merge'/k/f'{j}.rbsp')
            costs.append(dict(cohort=sc,case=k,method=c,frames=n,tested=ver[k]['bits'],applied=sum(int(x['applied'])for x in v),
                         **values,raw_saved=raw,net_saved=int(base['bits'])-int(z['bits']),file_saved=int(base['file_bits'])-int(z['file_bits'])))
        row=dict(z,scope=before['scope'],cohort=sc,category=before['category'],status='integer_readback'if c in methods else rootref[k,c]['status'])
        for key in ('psnr_y_db','psnr_u_db','psnr_v_db'):proof_same(before[key],row[key])
        (single if sc=='market'else pts).append(row)
    assert len(costs)==183 and len(pts)==360 and len(single)==6
    for tag,x in [('cost',costs),('market',single),('points',pts)]:save(part/('s15_'+tag+'.csv'),x)
    means=[];curves=[];subs=[]
    for sc in cohorts:
        each={(x['title'],x['name'],int(x['qp'])):x for x in pts if x['scope']==sc}
        titles=sorted({x[0]for x in each})
        for m in methods:
            for ref in focus[:3]:
                seq=[]
                for title in titles:
                    x=curve(each,title,ref,m);seq.append(x)
                    for q in [22,27,32,37]:subs.append(dict(curve(each,title,ref,m,q),replaced=q))
                means.append(dict(scope=sc,method=m,reference=ref,sequences=len(seq),wins=sum(z['bd_611_pct']<0 for z in seq),**{z:st.mean(v[z]for v in seq)for z in BD}))
                curves+=seq
    for tag,x in [('means',means),('curves',curves),('qp',subs)]:save(part/('s15_'+tag+'.csv'),x)
    print(recheck(part,'s15'))
    for f in ['phase_totals.csv','phase_points.csv']:cp(area/f,part/f)
    cp(r/'map15/totals.csv',part/'rice.csv')
    # An independent finite check of the prefix optimization: all 5-symbol ternary histograms.
    scores=0;count_opt=0
    for t0 in product(range(3),repeat=5):
        L,c=tree(t0,0)
        optimum=min(sum(v*k for v,k in zip(d,t0))for d in product(range(1,6),repeat=5) if sum(1<<(5-b)for b in d)<=31)
        assert optimum==sum(k*v for k,v in zip(L,t0));count_opt+=1
    basic=rows(r/'map15/audit.csv')
    assert all(int(x['exceptional'])==0 for x in basic)
    for a in aux:
        assert sum(int(x['sign_tail'])for x in basic if x['case']==a['case'])==int(a['bits'])
    history=[]
    for a in aux:
        b=[z for z in basic if z['case']==a['case']]
        history.append(dict(case=a['case'],scope=a['scope'],frames=len(b),**{k:sum(int(x[k])for x in b)for k in ('ep','sign_tail','gtn_words','gtn_bits','bypass_words','bypass_bits','parity','exceptional')}))
    save(part/'rice_count.csv',history)
    out=json.loads((outD/'part8/catalog.json').read_text())
    model=dict(reference=out['reference'],M=out['M'],S14=out['S14'],decoder_probe=sha(area/'probe/EpSigns'),groups=cohorts,
            exhaustive=count_opt,reader_checks=sum(int(x['frames'])for x in costs)*4//3,markers={m:hex(0xead0+i)for i,m in enumerate(methods)},
            signed_training_inputs=len(aux),rice_events=sum(int(x['gtn_words'])+int(x['bypass_words'])for x in basic),
            implementation={x:sha(t/x)for x in ['read15.cpp','tree15.py','map15.py','data15.py','collect15.py','phase15.cpp','price15.py','score15.py']})
    write(part/'catalog.json',json.dumps(model,indent=2))
    for x in means:
        if x['reference']=='s14_merge':print(x['scope'],x['method'],pct(x['bd_611_pct']),x['wins'],x['sequences'])
    for sc in ['CE32','B8','B3','CE3']:
        for m in methods:
            z=[v for v in costs if v['cohort']in cohorts[sc] and v['method']==m]
            print(sc,m,*[round(sum(int(x[k])if k=='tested'else x[k]for x in z),2)for k in ['tested','applied','local','feedback','raw_saved','net_saved']])
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':records()
