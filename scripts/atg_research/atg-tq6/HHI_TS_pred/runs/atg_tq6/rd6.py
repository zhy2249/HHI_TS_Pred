from combined6 import *
from allcurves import direct
import allcurves
allcurves.V=F
def source(k,arm):
 if arm=='Current':return capture(k)['stream'],wdir(k,0)/'rec.yuv',ref
 if arm in ('F3','F5'):
    d=solo/f'out/{arm[1]}/{k}'
    return d/'test.bin',d/'checked.yuv',solo/f'{arm}/bin/release/DecoderApp'
 if arm in ('S1','S2'):
    d=dest(int(arm[1]),k)
    return d/'loop.bin',d/'dec.yuv',exe(int(arm[1]))
 if arm=='S3':return F/f'duplicate/{k}/S3.bin',dest(1,k)/'dec.yuv',exe(3)
 if arm=='J3':return wdir(k,3)/'stream.bin',wdir(k,0)/'rec.yuv',m1(3)/'bin/release/DecoderApp'
 if arm=='J3-S1':return F/f'joint/{k}/coded.bin',dest(1,k)/'dec.yuv',exe(1,g=3)
 raise ValueError(arm)
def collect(k,arm,audit=True):
 m=capture(k);s,r,dec=source(k,arm)
 n=m['width']*m['height']*3
 assert r.stat().st_size==n*3
 data=s.read_bytes()
 measured=old.count(data)
 if arm in ('S1','S2'):
    meta0=load(s.parent/'ok.json')
    assert meta0['stream']==sha(s)and meta0['output']==sha(r)==sha(s.parent/'enc.yuv')
    assert sha(dec)==meta0['decoder'] and meta0['md5']==3
    assert first(data)==first(m['stream'].read_bytes())
 if arm in ('Current','J3'):
    assert sha(r)==meta(k)['rec'] if k in dev else sha(r)==load(wdir(k,0)/'meta.json')['rec']
 if arm=='J3':assert sha(s)==load(wdir(k,3)/'meta.json')['stream']
 if arm in ('F3','F5','Current'):
    q=next(row for row in csvread(solo/'signals.csv')if row['method']==arm and row['key']==k)
    assert q['stream']==sha(s)and q['recon']==sha(r)and int(q['bits'])==measured
 if arm=='J3-S1':
    q=load(s.parent/'ok.json')
    assert q['stream']==sha(s)and q['output']==sha(r)and int(q['md5'])==3
 if audit and arm in ('Current','J3','F3','F5'):
    d=F/f'baseline/{arm}/{k}';d.mkdir(exist_ok=True,parents=True)
    if arm in ('Current','J3'):md=m['hashes']
    else:
        path=V/('loop'if arm=='F3'else'no_mark')/k/('enc.log'if arm=='F3'else 'encode.log')
        md=re.findall(r'\[MD5:([a-f0-9,]+)\]',path.read_text())
    assert len(md)==3
    with tempfile.TemporaryDirectory(dir=d)as td:
        out=P(td)/'dec.yuv';codec.decoded(dec,s,d,md,'audit',out);assert sha(out)==sha(r)
 q=image(k,r);y=q.mean(0)
 l=[8*(len(a)+len(u))for a,u in old.nal(data)if old.typ(u)&8]
 assert len(l)==3
 sps=sum(8*(len(a)+len(u))for a,u in old.nal(data)if old.typ(u)==17)
 row=dict(key=k,sequence=m['title'],start=m['offset'],frames=3,method=arm,qp=m['qp'],Y=y[0],U=y[1],V=y[2],bits=measured,sps=sps,rate_kbps=measured*m['fps']/3000,stream=sha(s),output=sha(r),decoder=sha(dec),md5=3,kind='native'if arm in ['S1','S2','Current']else'fixed-path arithmetic rewrite, native decode')
 per=[dict(key=k,method=arm,poc=i,vcl=l[i],Y=q[i,0],U=q[i,1],V=q[i,2])for i in range(3)]
 return row,per
comparisons=[('Current','F5'),('Current','F3'),('Current','S1'),('Current','S2'),('S2','S1'),('F5','S1'),('F5','S2'),('F3','S1'),('Current','J3'),('Current','J3-S1'),('J3','J3-S1')]
def analyse():
 ledger.self_test();lock();raw=[];fr=[]
 for k in cases:
    for a in ('Current','F5','F3','S1','S2','J3','J3-S1'):
        t,r=collect(k,a);raw.append(t);fr.extend(r)
 write(F/'signals.csv',raw);write(F/'frames.csv',fr)
 direct(raw,comparisons,'tq6')
 qp=csvread(F/'tq6_qps.csv')
 group=[];catalog=[]
 for base,arm in comparisons:
    for q in old.qps:
        only=[t for t in qp if t['ref']==base and t['model']==arm and int(t['qp'])==q]
        assert len(only)==2 and all(t['status']=='calculated'for t in only)
        group.append(dict(ref=base,method=arm,qp=q,**{t:st.mean(float(x[t])for x in only)for t in ledger.BD}))
    catalog.append(dict(channel='LB_HIGH',start='160 / 448',frames=3,titles='RaceHorsesC / FourPeople',qp='22 27 32 37',ref=base,model=arm,n=8,source='signals.csv',points='tq6_points.csv',status='complete'))
 write(F/'qp_means.csv',group);write(F/'catalog.csv',catalog)
def pilot():
 for k in cases:
    if not all((dest(n,k)/'ok.json').is_file()for n in (1,2)):continue
    m={a:collect(k,a,False)[0]for a in ['S1','S2','Current','F5']}
    print(k,'S1 vs S2:',m['S1']['bits']-m['S2']['bits'],*[round(m['S1'][c]-m['S2'][c],5)for c in 'YUV'])
if __name__=='__main__':analyse()if 'all'in sys.argv else pilot()
