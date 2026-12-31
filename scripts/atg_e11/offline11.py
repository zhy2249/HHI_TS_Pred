"""Portable E11 audit. Standard library only. Does not launch a codec."""
from pathlib import Path
import csv,json,math,sys,hashlib,statistics as st,struct
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'calculator'))
from ts_results_ledger import sequence_result,BD,self_test,METRICS
from ts_fixed_analyze import pchip_integral
import certificate11
r=P/'results'
def rows(f):
    with f.open(encoding='utf8',newline='') as fp:return list(csv.DictReader(fp))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def close(x,y):assert math.isclose(float(x),float(y),rel_tol=1e-9,abs_tol=1e-8),(x,y)
def verify_matrix(folder,stem):
    base=r/folder
    a=rows(base/(stem+'points.csv'));b=rows(base/(stem+'curves.csv'));q=rows(base/(stem+'qp.csv'))
    idx={(v['scope'],v['title'],v['name'],int(v['qp'])):v for v in a}
    assert len(idx)==len(a)
    for v in a:
        assert len(v['sha256'])==64
        z=idx[v['scope'],v['title'],'Current',int(v['qp'])]
        assert z['case']==v['case'] and z['frames']==v['frames']
        for k in ('bits',)+METRICS:close(z[k],v['current_'+k])
        close(float(v['bits'])/int(z['bits'])*100-100,v['rate_delta_pct'])
        close(float(v['rate_kbps'])/float(z['rate_kbps']),float(v['bits'])/int(z['bits']))
    for v in b+q:
        tests=[]
        for qp in [22,27,32,37]:
            z=dict(qp=qp,anchor_record_status='pass',status='measured')
            for k,tag in [('anchor',v['reference']),('test',v['method']if int(v.get('replaced',qp))==qp else v['reference'])]:
                u=idx[v['scope'],v['title'],tag,qp]
                for m in METRICS:z[k+'_'+m]=float(u[m])
            tests.append(z)
        res=sequence_result(tests)
        assert res['status']=='complete' and res['max_vba_gap_pp']<1e-8
        for k in BD:close(res[k],v[k])
    means=rows(base/(stem+'means.csv'))
    for v in means:
        z=[x for x in b if x['method']==v['method']and x['reference']==v['reference']and x['scope']==v['scope']and (x['category']==v['category']or v['category']=='CE')]
        assert len(z)==int(v['sequences'])and sum(float(t['bd_611_pct'])<0 for t in z)==int(v['wins'])
        for k in BD:close(st.mean(float(t[k])for t in z),v[k])
    print(folder,stem,len(a),'rates',len(b),'direct curves',len(q),'single-QP replacements')
def treecheck(home,reg):
    meta=json.loads((r/'resources'/reg/'version.json').read_text())
    data=(home/'decision.rom').read_bytes()
    assert sha(home/'decision.rom')==meta['rom'] and len(data)==meta['bytes']
    starts=struct.unpack_from('<21I',data,1362);bias=struct.unpack_from('<20i',data,1362+84)
    assert tuple(map(int,(home/'rules').read_text().split()))==bias
    assert struct.unpack_from('<H',data,1526)[0]==meta['sps']
    assert struct.unpack_from('<I',data,1528)[0]==sum(1<<k for k in [5,10,11,12,13,17])
    assert starts[0]==0 and starts[-1]+1532==len(data)
    total=0
    for g in range(20):
        j=1532+starts[g];a=iter((home/f'{g}.code').read_text().splitlines())
        for _ in range(int(next(a))):
            n=int(next(a))-1;assert n==data[j];j+=1
            nodes=[tuple(map(int,next(a).split())) for _ in range(n)]
            seq=list(map(int,next(a).split()))
            assert tuple(seq)==struct.unpack_from('<'+'h'*(n+1),data,j+4*n)
            for i,(k,v,l,q)in enumerate(nodes):
                w=struct.unpack_from('<I',data,j+4*i)[0]
                assert (w&511,w>>9&65535)==(k,v)
                assert (l<0)==bool((w>>30)&1) and (q<0)==bool(w>>31)
                m=w>>25&31
                if l>=0:assert l==i+1
                if q>=0:assert q==i+1+m
            def check(p,start):
                if p<0:assert -1-p==start;return 0
                left=check(nodes[p][2],start)
                assert left==(struct.unpack_from('<I',data,j+4*p)[0]>>25&31)
                return left+1+check(nodes[p][3],start+left+1)
            assert check(0,0)==n
            total+=n;j+=6*n+2
        assert j==1532+starts[g+1]
    assert total==meta['nodes']
def regular(home,reg):
    small=(home/'weights.crv').read_bytes()
    fixed=(home/'weights.rom').read_bytes()
    assert fixed[:288]==small[:288]
    ids=struct.unpack_from('<21H',small,126);bits=struct.unpack_from('<21H',small,288)
    pos=330*8
    def read(n):
        nonlocal pos
        z=sum(((small[(pos+i)//8]>>((pos+i)%8))&1)<<i for i in range(n))
        pos+=n;return z
    d=[(read(9),read(4))for _ in range(read(8))]
    payload=330+(bits[-1]+7)//8;assert payload+12*ids[-1]==len(small)
    for g in range(20):
        rows0=iter((home/f'{g}.code').read_text().splitlines())
        mode,n,a,w=map(int,next(rows0).split())
        assert a==5 and w==3 and n==ids[g+1]-ids[g]and pos==330*8+bits[g]
        for j in range(ids[g],ids[g+1]):
            low,shift,*cols=map(int,next(rows0).split());values=list(map(int,next(rows0).split()))
            zero,s=read(3),read(3)
            assert s==shift and -(zero<<s)==low
            for i in range(5):
                f,n=d[read(8)];assert [f,read(n)]==cols[2*i:2*i+2]
            b=small[payload+12*j:payload+12*j+12];assert b==fixed[288+26*j+14:288+26*(j+1)]
            u=int.from_bytes(b,'little');assert values==[low+(((u>>(3*i))&7)<<shift) for i in range(32)]
    assert pos==330*8+bits[-1]
def verify(timing=True):
    if not __debug__:raise SystemExit('Assertions are required')
    self_test()
    for s in (P/'SHA256SUMS').read_text().splitlines():
        h,k=s.split('  ',1);assert sha(P/k)==h,k
    assert certificate11.audit()==json.loads((r/'decisions/finite.json').read_text())
    cases=rows(r/'lab/cases.csv')
    assert len(cases)==69
    for u in cases:
        if u['scope'] not in ('fit','transfer'):continue
        for v in cases:
            if v['scope']in ('fit','transfer')or v['title']!=u['title']:continue
            assert int(u['start'])+int(u['frames'])<=int(v['start'])or int(v['start'])+int(v['frames'])<=int(u['start'])
    for d,s in [('lab',''),('main',''),('main','cross_'),('main','B_'),('decisions',''),('extra','Phys_'),('extra','Budget_'),('decisions','reuse_')]:
        verify_matrix(d,s)
    reg={x['version']:x for x in rows(r/'main/registry.csv')}
    receipts=rows(r/'verification/decoded.csv')
    idx={(x['name'],x['case']):x for x in rows(r/'main/points.csv')}
    dec={}
    for tag,v in reg.items():
        z=[x for x in receipts if x['tag']==tag]
        assert len(z)==48 and len({x['case']for x in z})==48 and sum(int(x['md5'])for x in z)==1072
        for x in z:
            assert x['decoder']==v['DecoderApp']and x['samples']==x['current']and x['md5']==x['frames']
            if (tag,x['case'])in idx:assert x['input']==idx[tag,x['case']]['sha256']
            dec[tag,x['case']]=x
        home=P/'models'/tag
        if v['phase']in ['Front','Joint']:treecheck(home,tag)
        if v['phase']in ['Orbit','Budget']:regular(home,tag)
    for row in rows(r/'verification/encodes.csv'):
        if row['name']!='Current':
            x=dec[row['name'],row['case']]
            assert x['input']==row['sha256']and x['samples']==row['samples']
    for a,b in [('B4','F4'),('B5','F5')]:
        assert all(dec[b,k]['input']==u['input'] for (t,k),u in dec.items()if t==a)
    for s in ('B','cross'):
        pts={(x['name'],x['case']):x for x in rows(r/'main'/(s+'_points.csv'))}
        for x in rows(r/'verification'/(s+'_decoded.csv')):
            assert pts[x['tag'],x['case']]['sha256']==x['input'] and x['samples']==x['current'] and x['md5']==x['frames']
    pay=rows(r/'decisions/active.csv');assert len(pay)==16
    h={(x['name'],x['case']):x for x in pay}
    for x in rows(r/'decisions/reuse_decoded.csv'):
        assert x['samples']==h['Q3',x['case']]['samples']==h['H2',x['case']]['samples']
        if x['tag']=='H1':assert x['input']==h['H2',x['case']]['sha256']
    fallback=rows(r/'verification/runtime_off.csv')if (r/'verification/runtime_off.csv').is_file()else []
    if timing:assert len(fallback)==12 and len({z['stream'] for z in fallback})==1 and len({z['samples']for z in fallback})==1
    fit=rows(r/'lab/Front_budgets.csv')
    for a in fit:
        assert int(a['size'])==1532+6*int(a['splits'])+3*int(a['trees'])<=1024*int(a['kib'])
        close((1024*int(a['kib'])-int(a['size']))*float(a['mult']),a['gap'])
        close(float(a['lower_bound'])+float(a['gap']),a['distortion'])
    match=rows(r/'decisions/frame.csv');assert len(match)==144
    for x in match:
        assert x['different']==str(int(x['sample_md5']!=x['anchor_md5']))
        if x['name']=='H2':
            v,=[u for u in match if u['case']==x['case']and u['poc']==x['poc'] and u['name']=='Q3']
            assert all(x[k]==v[k]for k in ['y','u','v','sample_md5'])
    loss=rows(r/'lab/objective.csv')
    assert len(loss)==600
    for i in range(0,len(loss),6):
        d=[float(x['sse'])+float(x['regularizer'])for x in loss[i:i+6]]
        assert all(x>=y-1e-6 for x,y in zip(d,d[1:]))
    if timing:
        for g in ['main','pilot','next','scale','increment']:
            parent=r/'time'/g
            measurements=rows(parent/'clock.csv')
            tm={(x['method'],x['case'],x['cycle']):x for x in measurements}
            assert len(tm)==len(measurements)
            for item in rows(parent/'totals.csv'):
                t=item['tag']
                records=[x for x in measurements if x['method']==t]
                assert len(records)==int(item['points'])*2
                for x in records:
                    assert x['core']=='4'and x['frames']==x['md5']=='32'
                    assert x['input']==idx[t if t!='T1_0'else'Current',x['case']]['sha256']
                    assert int(x['slot'])+int(tm[t,x['case'],str(1-int(x['cycle']))]['slot'])==len(rows(parent/'totals.csv'))-1
                s=sum(float(x['cpu'])for x in records);base=sum(float(x['cpu'])for x in measurements if x['method']=='Current')
                close(item['cpu'],s);close(item['rel'],100*s/base)
        check={(z['method'],z['case']):(z['decoder'],z['input'])for z in rows(r/'time/identity/before.csv')}
        assert len(check)==280
        for z in rows(r/'time/increment/clock.csv'):assert check[z['method'],z['case']]==(z['decoder'],z['input'])
        former=rows(r/'time/identity/superseded.csv');assert len(former)==560
        for z in former:
            same=check[z['method'],z['case']]==(z['decoder'],z['input'])
            assert same==bool(int(z['matched']))==(z['method']not in ('V2','V3'))
        assert len(rows(r/'time/identity/sensitivity.csv'))==8
        for x in rows(r/'time/marginal.csv'):
            values={v['tag']:float(v['cpu'])for v in rows(r/'time'/x['batch']/'totals.csv')}
            g=-next(float(u[BD[-1]])for u in rows(r/'main/means.csv')if u['method']==x['method']and u['reference']==x['reference']and u['category']=='CE')
            close(x['saving'],g);close(x['delta_time'],100*(values[x['method']]/values[x['reference']]-1))
            if g>0:close(x['ceiling'],8*g)
        side=rows(r/'time/selection/clock.csv');assert len(side)==160
        for t in rows(r/'time/selection/pairs.csv'):
            v=[s for s in side if s['parent']==t['tag']]
            assert len(v)==32 and len({s['decoder']for s in v})==1 and all(s['md5']=='3'for s in v)
            o,a=[sum(float(s['cpu'])for s in v if int(s['choice'])==b)for b in (0,1)]
            close(t['original'],o);close(t['new'],a);close(t['ratio'],100*a/o)
        assert len(rows(r/'time/encoder.csv'))==20
        assert len(rows(r/'time/marginal.csv'))==28
        assert len(rows(r/'time/increment/clock.csv'))==560
        for f,h in json.loads((r/'catalog.json').read_text())['sources'].items():assert sha(r/f)==h,f
    print('All available E11 checks passed')
if __name__=='__main__':verify()


