from balance import *
import numpy as np, itertools
def state():
    q=read(R/'impact.csv');z=read(R/'rerank.csv')
    assert sum(int(v['blocks'])for v in q if v['rule']=='half'and v['part']=='inter')==967
    assert sum(int(v['blocks'])for v in q if v['rule']=='half'and v['part']=='all')==4244
    assert sum(int(v['distinct'])for v in z)==21
    assert all(abs(float(v['dDeq'])+float(v['dR'])+float(v['reprGain']))<1e-6 for v in z)
    assert all(abs(float(v['deltaReq'])/float(v['bits'])*100+float(v['Geq']))<1.e-8 for v in q)
    rules=read(R/'selection.csv');assert len(rules)==25 and rules[0]['intra']=='off' and rules[0]['inter']=='half'
    wrong=[]
    for k in keys:
        d=R/'closed'/k
        signs=(d/'dec.log').read_text(errors='replace')
        wrong.append(dict(case=k,profile='D3A1',stage='rejected',md5errors=signs.count('(***ERROR***)'),md5ok=signs.count('(OK)'),same=sha(d/'decoded.yuv')==sha(d/'encoded.yuv'),stream=sha(d/'new.bin')))
    assert all(row['md5errors'] for row in wrong)
    save(R/'rejected.csv',wrong)
    a=[tuple(map(int,v.split()))for v in (R/'diff/dec.txt').read_text().splitlines()]
    n=len(a)//2;f=read(R/'cross.csv')
    assert len(a)==1300 and all(x[:10]==y[:10]for x,y in zip(a[:n:2],a[n::2]))
    assert sum(x[10]!=y[10]for x,y in zip(a[:n:2],a[n::2]))==324 and sum(x[9]!=y[9]for x,y in zip(a[1:n:2],a[n+1::2]))==324
    assert sha(R/'diff/stream.bin')==sha(R/'closed'/keys[1]/'new.bin')
    for v in f:assert sha(R/'cross'/v['case']/'dual.csv')==v['table']
    print('diagnostic + fixed decisions verified')
def check_build():
    checks=[]
    for label in ['off','clean']:
        m=R/label/'test'
        z=jsonfile(m/'receipt.json')
        assert sha(m/'stream.bin')==z['test']and sha(m/'enc.yuv')==sha(m/'out.yuv')==z['reconstruction']and z['md5count']==3
        checks.append({k:z.get(k,'')for k in ['case','label','app','decoder','analyser','test','reconstruction','md5count']})
    save(R/'rebuild.csv',checks)
    for label,tag in [('clean','closed'),('off','inter')]:
        p=R/label/'HHI/bin/release/DecoderApp';s=R/tag/keys[1]/'new.bin'
        dec=subprocess.run([p,'-b',s],cwd=R,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (R/f'wrong-{label}.log').write_bytes(dec.stdout)
        assert dec.returncode!=0 and b'profile' in dec.stdout
    print('on/off and unknown-profile rejection verified')
def exposure():
    out=[]
    for k in keys:
        z=np.loadtxt(R/'search'/k/'costs.csv',delimiter=',',skiprows=1)
        for label in [0,1]:
            counts=[]
            for j in range(1,int(z[:,0].max())+1):
                b=z[z[:,0]==j]
                if b[0,7]!=label:continue
                n=len(b)
                x=b[:,14]+b[:,16]/b[:,15];y=b[:,14]+b[:,17]/b[:,15];w=x.argmin()
                delta=y-x
                a=delta[w]-delta;g=x-x[w];m=a-g
                right=a>1e-10;threshold=min([float(g[i]/a[i])for i in range(n)if right[i]]+[1.e9])
                assert abs(m.max()-(y[w]-y.min()))<1.e-7
                assert (threshold<1-1e-9)==(y[w]-y.min()>1.e-8)
                counts.append([threshold,min(m.max(),1e9),max(delta)-min(delta)])
            if counts:
                c=np.asarray(counts)
                out.append(dict(case=k,n=len(c),no_finite=int((c[:,0]>1.e8).sum()),before_half=int((c[:,0]<.5).sum()),at_one=int((c[:,0]<1).sum()),before_two=int((c[:,0]<2).sum()),gain=c[:,1].sum(),diameter=c[:,2].sum()))
    save(R/'switch.csv',out)
    print('switching criterion verified')
if __name__=='__main__':
 state();exposure()
 if 'final' in sys.argv:check_build()
