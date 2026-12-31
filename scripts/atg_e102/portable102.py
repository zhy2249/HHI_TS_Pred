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
    buf=(root/'weights.rom').read_bytes();tiny=(root/'weights.tight').read_bytes()
    assert sha(root/'weights.rom')==record['rom_digest']and sha(root/'weights.tight')==record['tight_digest']
    assert len(buf)==int(record['flat'])and len(tiny)==int(record['tight'])
    assert tiny[:8]==buf[:8]and tiny[860:998]==buf[1370:1508]
    little=lambda v:int.from_bytes(v,'little')
    assert little(buf[:2])==int(meta['identity'],16)
    alloc=little(tiny[8:860]);assert all((alloc>>(i*5))&31==b for i,b in enumerate(buf[8:1370]))
    assert max(buf[8:1370])<20
    k=0
    for g in range(20):
        assert little(buf[1370+2*g:1372+2*g])==k
        lines=(root/f'{g}.code').read_text().splitlines()
        typ,n,width,bits=map(int,lines[0].split())
        assert typ==buf[2]and len(lines)==2*n+1 and (width,bits)==(6,4)
        if int(meta['gate'])in(1,7)and g==12:n=0
        bias=0
        for i in range(n):
            coeff=list(map(int,lines[2*i+2].split()))
            if not any(coeff):continue
            b=buf[1508+52*k:1560+52*k];sm=tiny[998+50*k:1048+50*k]
            v=little(sm[:18]);assert b[20:]==sm[18:]
            p=list(map(int,lines[2*i+1].split()))
            assert -b[0]==p[0]and b[1]==p[1]
            bias+=p[0]
            for a in reversed(range(6)):
                z=little(b[2+3*a:5+3*a]);assert z==v%4194304
                assert [z&511,z>>9]==p[2+2*a:4+2*a]
                v>>=22
            assert v%8==b[1]and -(v//8<<b[1])==p[0]
            assert len(coeff)==64 and all(p[0]+(((b[20+j%32]>>(4*(j//32)))&15)<<p[1])==c for j,c in enumerate(coeff))
            k+=1
        assert int.from_bytes(buf[1412+2*g:1414+2*g],'little',signed=True)==bias
        if t=='W1':
            assert buf[1452+g]==int((root/'prefix.txt').read_text().split()[g])
    assert little(buf[1410:1412])==k==int(record['packets'])and 1508+52*k==len(buf)and 998+50*k==len(tiny)
def verify():
    assert __debug__
    self_test()
    b=P/'results';c=b/'Core';t=b/'Trails';f=b/'Final'
    for folder in [c,t,f]:
        for src,h in json.loads((folder/'catalog.json').read_text())['sources'].items():assert sha(folder/src)==h
    checks=[sets(q,'')for q in sorted(t.iterdir())if q.is_dir()]
    checks.extend([sets(c,x)for x in ('primary','ClassB','compare')]);checks.append(sets(f,'native'))
    print('verified curves and QP substitutions',*(sum(q[j]for q in checks)for j in (0,1)))
    idx={(x['name'],x['case']):x for x in rows(c/'primary_points.csv')}
    registry=rows(c/'registry.csv');assert len(registry)==16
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
    clock=rows(f/'clock.csv')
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
    print('verified models',len(registry),'decodes',len(clock))
if __name__=='__main__':verify()
