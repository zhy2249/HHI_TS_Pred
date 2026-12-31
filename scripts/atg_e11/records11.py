from common11 import *
from native11 import checkapp,baseline
import math,itertools
from collections import defaultdict
from ts_results_ledger import sequence_result as ledger_check
tags='B1 B2 B3 B4 B5 F4 F5 T1 P1 P2 J8 J64 J128 H1 V2 V3 V4'.split()
hist=['Current','W1','L1','M4','E2','K2','E4.1','E85-M']
phases='Orbit State Refine Tree Front Joint'.split()
out=M/'main';test=M/'verification';lab=M/'lab';trials=M/'decisions';cost=M/'resources'
d=D/'atg_e11'
identity=json.loads((R/'identity.json').read_text())
def subset(t,cols):return {i:t[i] for i in cols.split()}
def pick(p,q):
    q.parent.mkdir(exist_ok=True,parents=True)
    if p.suffix=='.csv':
        data=rows(p);assert len(data)
        dump(q,data)
    else:shutil.copyfile(p,q)
    assert '/home/'not in q.read_text(),q
def reduce_curves(curves):
    means=[]
    for h in sorted({(c['scope'],c['method'],c['reference']) for c in curves}):
        x=[a for a in curves if (a['scope'],a['method'],a['reference'])==h]
        cats=sorted(set(a['category']for a in x))
        if set(cats)=={'C','E'}:cats+=['CE']
        for cat in cats:
            y=[a for a in x if cat=='CE'or a['category']==cat]
            means.append(dict(scope=h[0],category=cat,method=h[1],reference=h[2],sequences=len(y),wins=sum(float(a[BD[-1]])<0 for a in y),**{b:stat.mean(float(a[b])for a in y)for b in BD}))
    return means
def project(p,scope=None,alias=None,status=None):
    x=subset(p,'scope name case title category start frames qp bits rate_kbps psnr_y_db psnr_u_db psnr_v_db sha256')
    x.update(scope=scope or p['scope'],name=alias or p['name'],status=status or p.get('status','prior'),file_bits=p.get('file_bits',''))
    return x
def matrix(folder,table,pairs,stem=''):
    curves=[];points=[];impact=[]
    for scope in sorted({x['scope']for x in table}):
        a=[x for x in table if x['scope']==scope]
        v={(x['title'],x['name'],int(x['qp'])):x for x in a}
        assert len(v)==len(a)
        for x in a:
            b=v[x['title'],'Current',int(x['qp'])]
            assert b['case']==x['case'] and str(b['frames'])==str(x['frames'])
            points.append(dict(x,**{'current_'+k:b[k]for k in ['bits','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']},rate_delta_pct=100*(int(x['bits'])/int(b['bits'])-1)))
        for name in sorted({x['title']for x in a}):
            for ref,cand in pairs:
                if (name,cand,22)not in v or(name,ref,22)not in v:continue
                s=curve(v,name,ref,cand);assert s['gap']<1e-8
                s['category']=v[name,cand,22]['category'];curves.append(s)
                tmp=[]
                for qp in (22,27,32,37):
                    z=dict(qp=qp,status='measured',anchor_record_status='pass')
                    for prefix,tag in [('anchor',ref),('test',cand)]:
                        for key in ['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']:z[prefix+'_'+key]=float(v[name,tag,qp][key])
                    tmp.append(z)
                    if ref=='Current':impact.append(dict(curve(v,name,ref,cand,qp),replaced=qp))
                copy=ledger_check(tmp);assert copy['status']=='complete'and max(abs(float(copy[b])-s[b])for b in BD)<1.e-9
    assert set(x['name']for x in points)=={x['method']for x in curves}|{'Current'}
    for file,tab in [('points',points),('curves',curves),('means',reduce_curves(curves)),('qp',impact)]:
        dump(folder/(stem+file+'.csv'),tab)
    print(stem or folder.name,len(points),len(curves),flush=True)
def stage():
    self_test()
    data=[];fam=[];seg=[];reg=[]
    for k in ['cases.csv','identity.json']:pick(R/k,lab/k)
    for phase in phases:
        home=R/phase
        plan=json.loads((home/'plan.json').read_text());assert len(plan['hashes'])==len(plan['modes'])*20
        for f,h in plan['hashes'].items():assert sha(home/f)==h
        for name,h in plan['rules'].items():assert sha(home/name/'rules')==h
        for name,route,sig in plan['modes']:
            reg.append(dict(phase=phase,method=name,route=route,sps=sig,signature=sha(home/'plan.json')))
        for split in ['ce','dev','extra']:
            for x in rows(home/split/'points.csv'):
                if x['name']=='Current':
                    if phase=='Orbit':data.append(project(x))
                else:data.append(project(x,alias=phase+'-'+x['name'],status='replay'))
            seg.extend([dict(phase=phase,**x)for x in rows(home/split/'segments.csv')])
        accum=defaultdict(lambda:[0,0,0,0.])
        for sc,k,n,p in sources(PRIMARY):
            a=rows(home/'priced'/k/'families.csv')
            assert len(a)==len(plan['modes'])*n*20
            for z in a:
                q=accum[z['method'],int(z['syntax']),k]
                for j,t in enumerate(['events','changes','conditions','price']):q[j]+=int(z[t])if j<3 else float(z[t])
        fam.extend(dict(phase=phase,method=key[0],family=key[1],case=key[2],events=t[0],changes=t[1],conditions=t[2],interval_saving=t[3])for key,t in sorted(accum.items()))
    matrix(lab,data,[('Current',x)for x in sorted({a['name']for a in data}-{'Current'})])
    dump(lab/'families.csv',fam);dump(lab/'segments.csv',seg);dump(lab/'profiles.csv',reg)
    for phase in ['Front','Joint']:
        pick(R/phase/'resources.csv',lab/(phase+'_budgets.csv'))
    pick(R/'Joint/objective.csv',lab/'objective.csv')
    for key in ['resolution','twostage']:
        for n in ['points','means']:pick(R/key/(n+'.csv'),trials/(key+'_'+n+'.csv'))
    for key in ['rank_summary','coverage','rank_records','costs','covers','envelope']:
        pick(R/'diagnosis'/(key+'.csv'),trials/(key+'.csv'))
    for n in ['finite.json']:pick(R/'diagnosis'/n,trials/n)
    pick(R/'local/scores.csv',trials/'local.csv')
    pick(R/'tariffs/D1/risk.csv',trials/'projection.csv')
    v=R/'native';t=[project(x,scope='CE3',alias=('B1'if x['name']=='front'else x['name']))for x in rows(R/'Orbit/dev/points.csv')if x['name']in ('Current','front')]
    points=[];discount=[]
    for name in ['Q1','Q2','R1','D1']:
        file,=v.glob(name+'_*_points.csv')
        for a in rows(file):
            home=v/a['name']/a['case']
            assert a['samples'] and a['md5']=='3' and sha(home/'stream.bin')==a['sha256']
            points.append(a)
            if a['name']==name:t.append(project(a,scope='CE3'))
            if a['name']in ('Q12','Q22'):
                discount.extend(dict(name=a['name'],**u)for u in rows(home/'audit.csv'))
    dump(trials/'closed.csv',points);pick(v/'interact.csv',trials/'interaction.csv')
    assert len(points)==36
    common=set.intersection(*(set(i)for i in discount))
    dump(trials/'shadow.csv',[{t:s[t]for t in sorted(common)}for s in discount])
    matrix(trials,t,[('Current',x)for x in ['B1','Q1','Q2','D1','R1']]+[('B1','D1'),('Q2','D1')])
    for k in ['layer','cues']:pick(R/k/'nominal.csv',lab/(k+'.csv'))
def native():
    roster=[];proof=[];segments=[];cases=[]
    base=[project(x,status='prior_verified')for x in rows(M4/'Core/compare_points.csv')if x['name']in hist]
    assert len(base)==28*len(hist)
    current={x['case']:x for x in base if x['name']=='Current'}
    samples=baseline()
    for name in tags:
        z=json.loads((R/name/'version.json').read_text());phase=z['phase'];key=z['model'];p=R/'versions'/name
        identity=json.loads((p/'identity.json').read_text())
        assert sha(p/'HHI/E11-SHA256SUMS')==identity['pack']
        records=rows(R/name/'decoded.csv')
        assert len(records)==48 and sum(int(x['md5'])for x in records)==1072
        expected={x['case']:x for s in ['ce','dev','extra'] for x in rows(R/phase/s/'points.csv')if x['name']==key}
        assert len(expected)==48
        for u in records:
            i=u['case'];a=expected[i]
            assert sha(R/phase/'streams'/key/i/'stream.bin')==u['input']==a['sha256'] and u['decoder']==identity['apps']['DecoderApp']
            assert u['md5']==a['frames'] and u['samples']==u['current']==samples[i]
            proof.append(dict(tag=name,**u))
            if i in current:
                assert int(a['current_bits'])==int(current[i]['bits'])
                assert all(float(a[b])==float(current[i][b])for b in ['psnr_y_db','psnr_u_db','psnr_v_db'])
                cases.append(project(a,alias=name,status='replay_native_decode'))
        segments.extend(dict(tag=name,**u)for u in rows(R/phase/'ce/segments.csv')if u['name']==key)
        roster.append(dict(version=name,phase=phase,model=key,signal=hex(z['sps']),source=identity['pack'],**identity['apps']))
    pairs=[('Current',x)for x in hist[1:]+tags]+[(a,b)for a in ['W1','L1','M4','K2']for b in tags]+[('P2','J64'),('P1','J8'),('T1','J64'),('T1','J128'),('B4','F4'),('B5','F5'),('B2','F4'),('B2','V3'),('B2','V4'),('B2','J64'),('B2','J128'),('B2','F5'),('K2','W1'),('K2','M4'),('W1','M4'),('F4','F5')]
    matrix(out,base+cases,pairs)
    dump(out/'registry.csv',roster);dump(test/'decoded.csv',proof);dump(out/'segments.csv',segments)
    for tag in ['Q1','Q2','R1','D1','H2']:
        x=json.loads((R/'versions'/tag/'identity.json').read_text())
        roster.append(dict(version=tag,phase='decision',model=tag,signal='0x8101'if tag=='R1'else '0x8202' if tag=='D1'else '0x8286' if tag=='H2'else 'Current',source=x['pack'],**x['apps']))
    dump(test/'programs.csv',roster);pick(R/'segments/test.csv',test/'parallel.csv');pick(R/'off/proof.json',test/'fallback.json')
def external():
    for src,name in [('cross','cross'),('transferB','B')]:
        buf=[];rec=[]
        for folder in [src,src+'J']:
            buf.extend(project(x)for x in rows(R/folder/'points.csv')if folder==src or x['name']in ['J64','J128'])
            rec+=rows(R/folder/'decoded.csv')
        assert all(a['samples']==a['current']and a['md5']==a['frames']for a in rec)
        dump(test/(name+'_decoded.csv'),rec)
        matrix(out,buf,[('Current',a)for a in ['W1','M4','L1','T1','B2','B5','J64','J128']]+[(a,b)for a in ['W1','M4']for b in ['T1','B2','B5','J64','J128']],name+'_')
    native=[]
    for f in ['direct','T1_direct','rapid','H1_direct','V_direct']:
        for x in rows(R/'native'/(f+'.csv')):
            n,k=x['name'],x['case']
            path=R/'native'/('Anchor'if n=='Current'else n)/k
            v=json.loads((path/'verified.json').read_text())
            assert v['sha256']==x['sha256']==sha(path/'stream.bin') and sha(path/'encode.log')==x['log']
            assert x['samples']==baseline()[k]
            if n!='Current':
                z=json.loads((R/n/'version.json').read_text())
                assert sha(R/z['phase']/'streams'/z['model']/k/'stream.bin')==x['sha256']
            native.append(dict(**subset(x,'name case sha256 bits file_bits samples encoder decoder md5 enc_log_sec log'),checkpointed=any(path.glob('*.dmtcp'))))
    dump(test/'encodes.csv',native)
if __name__=='__main__':
    globals()[sys.argv[1]]()




