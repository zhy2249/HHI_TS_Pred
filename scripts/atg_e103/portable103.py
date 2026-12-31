"""Offline validation of the supplied estimates, codebooks and checksums. Does not launch the encoder."""
from pathlib import Path
import sys,csv,hashlib,json,re,statistics as stat,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'calculator'))
from ts_results_ledger import sequence_result,BD,self_test,METRICS
def rows(f):
    with f.open(encoding='utf8',newline='')as data:return list(csv.DictReader(data))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def match(a,b):
    for col in BD:assert abs(float(a[col])-float(b[col]))<1.e-8,(a,b,col)
def curve(idx,title,name,ref='Current',replace=None):
    a=[]
    for q in (22,27,32,37):
        u=dict(qp=q,anchor_record_status='pass',status='measured')
        for k,m in [('anchor',ref),('test',name if replace in (None,q) else ref)]:
            x=idx[title,m,q]
            assert int(x['bits'])>0
            if 'file_bits' in x:assert int(x['file_bits'])>=int(x['bits'])
            else:assert x['scope']=='CE32'and len(x['sha256'])==64
            u.update({k+'_'+j:float(x[j])for j in METRICS})
        a.append(u)
    v=sequence_result(a);assert v['status']=='complete' and v['max_vba_gap_pp']<1.e-8
    return v

def sets(p,label):
    def read(n):return rows(p/((label+'_'if label else '')+n+'.csv'))
    pts=read('points');curves=read('curves');cost=read('qp')
    keys={(x['scope'],x['title'],x['name'],int(x['qp'])):x for x in pts};assert len(keys)==len(pts)
    buckets={s:{k[1:]:v for k,v in keys.items()if k[0]==s}for s in set(q[0]for q in keys)}
    expected={(s,t,u)for s,t,u,q in keys if u!='Current'}
    assert expected=={(x['scope'],x['title'],x['method'])for x in curves if x['reference']=='Current'}
    assert len(cost)==len(expected)*4
    for x in curves+cost:
        ref=x['reference'];mode=x['method'];t=x['title'];s=x['scope'];idx=buckets[s]
        for q in (22,27,32,37):
            r,v=idx[t,ref,q],idx[t,mode,q]
            for m in ['case','start','frames','psnr_y_db','psnr_u_db','psnr_v_db']:assert r[m]==v[m]
        match(x,curve(idx,t,mode,ref,int(x['replaced'])if 'replaced'in x else None))
    for x in read('means'):
        selected=[z for z in curves if all(x[k]==z[k]for k in ('scope','method','reference')) and (x['category']=='CE'or x['category']==z['category'])]
        assert len(selected)==int(x['sequences']) and int(x['wins'])==sum(float(q['bd_611_pct'])<0 for q in selected)
        match(x,{k:stat.mean(float(q[k])for q in selected)for k in BD})
    return len(curves),len(cost)
def rom(t,meta,record):
    root=P/'models'/t
    buf=(root/'weights.rom').read_bytes()
    assert sha(root/'weights.rom')==record['digest'] and len(buf)==int(record['flat'])
    val=lambda b:int.from_bytes(b,'little')
    assert val(buf[:2])==int(meta['identity'],16) and chr(buf[2])==meta['design']
    assert buf[5]==int(meta['route'])and buf[6:8]==bytes([5,3])
    last=0;family=[]
    for i in range(buf[4]):
        w=val(buf[48+2*i:50+2*i]);stop=w>>5;g=w&31
        assert last<stop<=1362 and g<20
        family.extend([g]*(stop-last));last=stop
    assert last==1362 and bytes(family)==(root/'family.map').read_bytes()
    k=0
    levels=list(map(int,(root/'rules').read_text().split()))if (root/'rules').is_file()else None
    for g in range(20):
        assert val(buf[126+2*g:128+2*g])==k
        lines=(root/f'{g}.code').read_text().splitlines()
        typ,n,w,b=map(int,lines[0].split())
        assert len(lines)==1+2*n and (typ,w,b)==(4,5,3)
        early=buf[168+g];assert early==(n if levels is None else levels[g])
        assert buf[188+g]==([5,10,11,12,13,17].index(g)+1 if g in (5,10,11,12,13,17)else 0)
        bias=short=0
        for j in range(n):
            row=list(map(int,lines[2*j+1].split()));vec=list(map(int,lines[2*j+2].split()))
            unit=buf[288+k*26:314+k*26];assert len(unit)==26
            d=val(unit[:14]);a=val(unit[14:]);k+=1
            for v in reversed(range(5)):
                assert [d&511,(d>>9)&4095]==row[2+2*v:4+2*v]
                d>>=21
            assert d<64 and d%8==row[1] and -(d//8<<row[1])==row[0]
            assert len(vec)==32 and all(x==row[0]+(((a>>(3*i))&7)<<row[1])for i,x in enumerate(vec))
            bias+=row[0];short+=int(j<early)*row[0]
        assert int.from_bytes(buf[208+2*g:210+2*g],'little',signed=True)==bias
        assert int.from_bytes(buf[248+2*g:250+2*g],'little',signed=True)==short
    assert val(buf[166:168])==k==int(record['packets']) and len(buf)==288+26*k
def verify():
    assert __debug__
    self_test()
    b=P/'results';c=b/'Core';t=b/'Trails';f=b/'Final'
    for folder in [c,t,f]:
        for src,h in json.loads((folder/'catalog.json').read_text())['sources'].items():assert sha(folder/src)==h
    checks=[sets(q,'')for q in sorted(t.iterdir())if q.is_dir()]
    checks.extend([sets(c,x)for x in ('primary','ClassB','compare')]);checks.append(sets(f,'native'));checks.append(sets(f,'cross'))
    print('verified curves and QP substitutions',*(sum(q[j]for q in checks)for j in (0,1)))
    idx={(x['name'],x['case']):x for x in rows(c/'primary_points.csv')}
    registry=rows(c/'registry.csv');assert len(registry)==13
    for m in registry:
        name=m['version']
        data=rows(c/(name+'_decoded.csv'))
        assert len(data)==48 and sum(int(x['frames'])for x in data)==1072
        for x in data:
            assert idx[name,x['case']]['sha256']==x['input'] and m['DecoderApp']==x['decoder']
            assert x['current']==x['samples']and x['frames']==x['md5']
        rom(name,m,next(y for y in rows(c/'rom/summary.csv')if y['version']==name))
    for x in rows(c/'segments.csv'):
        v=idx[x['name'],x['case']]
        assert int(x['first_delta'])+int(x['later_delta'])==int(x['overall_delta'])==int(v['bits'])-int(v['current_bits'])
    for x in rows(c/'ClassB_decoded.csv'):
        assert x['samples']==x['current']and x['frames']==x['md5']
        assert any(y['case']==x['case']and y['name']==x['tag']and y['sha256']==x['input']for y in rows(c/'ClassB_points.csv'))
    native=rows(f/'native_points.csv');assert len(native)==24
    for x in native:
        assert x['encoder_recon']==x['decoder_recon']==next(y['recon']for y in native if y['case']==x['case']and y['name']=='Current') and x['md5']=='3'
    cross=rows(f/'cross_points.csv')
    for u in native:
        assert any(u['name']==x['name']and u['case']==x['case']and u['sha256']==x['sha256']for x in cross)
    assert len(rows(f/'cross_decoded.csv'))==24
    assert len(rows(c/'shadow.csv'))==1792
    for name in ['W1',*[w['version']for w in registry]]:
        m=c/'maps'/name
        defs=json.loads((m/'summary.json').read_text())
        assert len(rows(m/'comparisons.csv'))==defs['slots']
        assert len(rows(m/'signals.csv'))==defs['signals']
        rank=rows(m/'rank.csv');assert len(rank)==20 and sum(int(x['count'])for x in rank)==7884408
        for x in rank:assert float(x['joint_H'])<=int(x['bits'])+1e-8 and int(x['bits'])<=int(x['affine_rank'])<=int(x['unique_predicates'])
        mass=rows(m/'mass.csv')
        assert len(mass)==126 and len(set(int(x['bits'])for x in mass))==defs['classes']
    clock=rows(f/'clock.csv');assert len(clock)==1000
    for x in clock:
        tag=x['method'];key='Current'if tag.endswith('_0')else 'D1'if tag=='F1'else tag
        if key=='W1':
            assert any(v['case']==x['case'] and v['name']=='W1'and v['sha256']==x['input'] for v in rows(c/'compare_points.csv'))
        else:assert idx[key,x['case']]['sha256']==x['input']
    for y in rows(f/'time.csv'):
        tag=y['version'];s=y['group'];label=y['benchmark']
        def pick(m):
            z=[v for v in clock if v['benchmark']==label and v['method']==m and (s=='overall'or s in [idx['Current',v['case']][k]for k in ('category','title','qp')])]
            assert len(z)==2*int(y['count'])and all(v['frames']==v['md5']=='32'and v['core']=='4'for v in z)
            return {(x['case'],x['cycle']):x for x in z}
        a=pick(tag);anchor=pick('Current');assert a.keys()==anchor.keys()
        for (case,k),x in a.items():assert x['boot']==anchor[case,k]['boot']
        ratio=lambda i:100*sum(float(x['cpu'])for x in a.values()if not i or i==x['cycle'])/sum(float(x['cpu'])for x in anchor.values()if not i or i==x['cycle'])
        assert abs(ratio(None)-float(y['ratio']))<1e-8
        for i in ['0','1']:assert abs(ratio(i)-float(y['round'+i]))<1e-8
    tariffs=rows(f/'tariffs.csv')
    selected=rows(t/'Selective/policies.csv')
    for cert in rows(f/'certificate.csv'):
        n=cert['name'];allowed=({'c':{9,11,12,13},'q':{8,9,10,11,12,13},'a':set(range(14))}[n[0]])|{-1}
        B,T,den,scale,l,r=[int(cert[key])for key in ('capacity','budget','work_den','scale','lambda_integer','rho_integer')]
        assert min(l,r)>=0
        low=-(l*B+r*T)*den;high=0;used=0;cells=0
        for g in range(20):
            menu=[x for x in tariffs if int(x['group'])==g and int(x['model'])in allowed]
            low+=min((int(x['price'])+l*int(x['full']))*den+r*int(x['work'])for x in menu)
            p=next(y for y in selected if y['name']==n and int(y['group'])==g)
            x=next(v for v in menu if v['method']==p['model']and all(v[k]==p[k] for k in ('full','short','span')))
            high+=(int(x['price'])+1)*den;used+=int(x['work']);cells+=int(x['full'])
        assert used<=den*T and cells<=B
        assert int(cert['low_num'])==low<=high==int(cert['up_num'])
        assert abs((high-low)*100/(den*scale)-float(cert['gap_proxy_pp']))<1.e-12
    assert len(rows(f/'F1_decoded.csv'))==48 and all(x['input']==idx['D1',x['case']]['sha256']and x['samples']==x['current'] for x in rows(f/'F1_decoded.csv'))
    print('verified models',len(registry),'decodes',len(clock))
if __name__=='__main__':verify()
