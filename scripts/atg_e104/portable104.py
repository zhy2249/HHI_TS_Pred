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

    import struct
    raw=(root/'weights.crv').read_bytes()
    assert len(raw)==int(record['compact'])and raw[:288]==buf[:288]
    offs=struct.unpack_from('<21H',raw,288)
    pos=330*8
    def get(n):
        nonlocal pos
        v=sum(((raw[j//8]>>(j%8))&1)<<(j-pos)for j in range(pos,pos+n))
        pos+=n;return v
    fields=[(get(9),get(4))for i in range(get(8))]
    base=330+(offs[20]+7)//8
    for g in range(20):
        assert pos==2640+offs[g]
        for j in range(val(buf[126+2*g:128+2*g]),val(buf[128+2*g:130+2*g])):
            desc=(get(3)<<3)+get(3)
            for _ in range(5):
                f,w=fields[get(8)]
                desc=desc<<21|get(w)<<9|f
            unit=desc.to_bytes(14,'little')+raw[base+j*12:base+(j+1)*12]
            assert unit==buf[288+26*j:314+26*j]
    assert pos==2640+offs[20]and len(raw)==base+12*k
def verify(timing=True):
    if not __debug__:raise RuntimeError('Please keep Python assertions enabled.')
    self_test()
    for line in (P/'SHA256SUMS').read_text().splitlines():
        x,f=line.split('  ',1);assert sha(P/f)==x,f
    b=P/'results';c=b/'Core';t=b/'Trails';f=b/'Final';a=b/'RDO'
    for folder in [c,t,a]+([f]if timing else []):
        catalog=json.loads((folder/'catalog.json').read_text())['sources']
        for src,h in catalog.items():assert sha(folder/src)==h,src
        assert {str(p.relative_to(folder))for p in folder.rglob('*')if p.suffix in ['.csv','.json']and p.name!='catalog.json'}==set(catalog)
    checks=[sets(q,'')for q in sorted(t.iterdir())if q.is_dir()]
    checks.extend([sets(c,x)for x in ('primary','ClassB','compare','partial','cross')]);checks.append(sets(f,'native'))
    print('verified curves and QP substitutions',*(sum(q[j]for q in checks)for j in (0,1)))
    # RDO changes quality, so there is no unchanged-sample assumption.
    idx={(x['title'],x['name'],int(x['qp'])):x for x in rows(a/'points.csv')};assert len(idx)==32
    cr=rows(a/'curves.csv');assert len(cr)==12
    for x in cr:match(x,curve(idx,x['title'],x['method'],x['reference']))
    for x in rows(a/'means.csv'):
        y=[u for u in cr if u['method']==x['method'] and u['reference']==x['reference']and(x['category']=='CE'or x['category']==u['category'])]
        match(x,{k:stat.mean(float(v[k])for v in y)for k in BD})
    for j in [1,2,3]:
        cases=rows(a/f'checks_{j}.csv')
        assert len(cases)==(2 if j==1 else 8)
        for z in cases:
            assert int(z['bits_feedback'])-int(z['bits_fixed'])==int(z['delta'])
            if j==1:assert z['equal_bits']==z['equal_samples']=='1'
    pref=rows(a/'decisions.csv');z=json.loads((a/'result.json').read_text())
    assert len(pref)==28 and sum(int(x['count'])for x in pref)==z['events']
    for x in pref:
        assert float(x['pair_bound'])<=float(x['cycle_bound'])+1.e-9
        assert float(x['cycle_bound'])<=float(x['new_worst'])+1.e-9<=float(x['cycle_bound'])+1/32768+1.e-8
    for j in ('mean_old','mean_new','old_worst','new_worst'):
        assert abs(z[j]-sum(float(x[j])*int(x['count'])for x in pref)/z['events'])<1.e-9
    idx={(x['name'],x['case']):x for x in rows(c/'primary_points.csv')}
    registry=rows(c/'registry.csv');assert len(registry)==12
    hw={x['version']:x for x in rows(c/'rom/summary.csv')}
    abi={x['version']:x for x in rows(c/'rom/abi.csv')}
    for m in registry:
        name=m['version'];rom(name,m,hw[name])
        assert int(abi[name]['state'])<=256 and abi[name]['state']==abi[name]['delta_decoder']
        data=rows(c/(name+'_decoded.csv'))
        assert len(data)==48 and sum(int(x['frames'])for x in data)==1072
        for x in data:
            assert idx[name,x['case']]['sha256']==x['input'] and m['DecoderApp']==x['decoder']
            assert x['current']==x['samples'] and x['md5']==x['frames']
    for label,n in [('ClassB',96),('cross',64)]:
        records=rows(c/(label+'_decoded.csv'));assert len(records)==n
        cross={(x['case'],x['name']):x for x in rows(c/(label+'_points.csv'))}
        for h in records:
            assert h['input']==cross[h['case'],h['tag']]['sha256']and h['md5']==h['frames'] and h['samples']==h['current']
    for x in rows(f/'native_points.csv'):
        assert cross[x['case'],x['name']]['sha256']==x['sha256']and x['md5']==x['frames']=='3'
    assert len(rows(c/'WPP_Tile.csv'))==12
    print('model layouts, reconstructed stream receipts, RDO and unseen samples verified')
    if timing:
        clk=rows(f/'clock.csv');assert len(clk)==704
        for label,n,cols in [('main',28,10),('pilot',4,8),('pressure',4,10)]:
            sub=[x for x in clk if x['benchmark']==label];assert len(sub)==n*cols*2
            v={(x['case'],x['method'],int(x['cycle'])):x for x in sub};assert len(v)==len(sub)
            for (key,t,j),row in v.items():
                assert row['core']=='4' and row['frames']==row['md5']=='32'
                assert int(row['slot'])+int(v[key,t,1-j]['slot'])==cols-1
                assert row['boot']==v[key,'Current',j]['boot']
            def cpu(key,t):return sum(float(v[key,t,j]['cpu'])for j in (0,1))
            for rec in rows(f/'per_point.csv'):
                if rec['benchmark']==label:
                    k=rec['case'];t=rec['version']
                    assert abs(cpu(k,t)*100/cpu(k,'Current')-float(rec['ratio']))<1.e-9
            for rec in rows(f/'time.csv'):
                if rec['benchmark']==label and rec['group']=='overall':
                    cases=set(x[0]for x in v)
                    a=sum(cpu(k,rec['version'])for k in cases)
                    b0=sum(cpu(k,'Current')for k in cases)
                    assert abs(a*100/b0-float(rec['ratio']))<1.e-9
        exp=rows(f/'serial.csv');assert len(exp)==30
        for t in set(x['candidate']for x in exp):
            p,q=[x for x in exp if x['candidate']==t]
            assert p['stream']==q['stream']and p['samples']==q['samples']and int(p['order'])+int(q['order'])==14
        more=rows(f/'replica_clock.csv')
        assert len(more)==168
        allcases={x['case'] for x in more}
        assert len(allcases)==28
        pairs=rows(f/'replica_points.csv')
        assert len(pairs)==28 and set(x['case']for x in pairs)==allcases
        for t in pairs:
            k=t['case'];z=[a for a in more if a['case']==k]
            assert len(z)==6 and all(q['md5']==q['frames']=='32'and q['core']=='4'for q in z)
            assert [h['method']for h in z[:3]]==[h['method']for h in z[3:]][::-1]
            for m,cold in [('Current','current'),('K2','k2'),('K2_0','fallback')]:
                h=sum(float(x['cpu'])for x in z if x['method']==m)
                assert abs(float(t[cold])-h)<1.e-9
                if m!='K2_0':
                    b0=sum(float(x['cpu'])for x in clk if x['case']==k and x['method']==m and x['benchmark']=='main')
                    assert abs(float(t['combined_'+cold])-h-b0)<1.e-9
        c0=json.loads((f/'replica.json').read_text())
        for key,kind in [('combined','combined_'),('ratio','')]:
            assert abs(c0[key]-100*sum(float(x[kind+'k2'])for x in pairs)/sum(float(x[kind+'current'])for x in pairs))<1e-9
        print('all same-core timing strata and K2 replication verified')
if __name__=='__main__':verify()


