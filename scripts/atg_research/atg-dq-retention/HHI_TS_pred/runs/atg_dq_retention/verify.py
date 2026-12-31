"""Verify the diagnostic archive without HHI or source video. Python 3 + NumPy."""
import hashlib,csv,math,itertools,statistics
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def table(s):return read(P/'results'/(s+'.csv'))
def close(a,b):
 assert math.isclose(float(a),float(b),abs_tol=1.e-6,rel_tol=1e-10),(a,b)
def verify(k,row):
 d=P/'detail'/k
 ar=np.load(d/'prices.npz',allow_pickle=False)['price'].T
 logs=read(d/'audit.csv')
 count={};pos=0;result=np.zeros(16);K=np.zeros(7);extra=0.
 for w in logs:
    f=float(w['weight']);i=int(w['id']);count[i]=count.get(i,0.)+f
    n=int(w['cand']);assert int(w['offset'])==pos
    v=ar[pos:pos+n];pos+=n
    J=v[:,10]/float(w['lam'])+v[:,11]/32768
    raw=v[:,9]/float(w['lam'])+v[:,11]/32768
    m=v[:,0];win=J[0]-J
    assert m[0]==0 and J[0]==J[1:][(v[1:,8]==0)&(m[1:]==1)][0]
    r=[win[m<=t].max()for t in range(6)];assert np.all(np.diff(r)>=-1.e-9)
    a=np.where(m==3)[0];a=a[np.argsort(v[a,4],kind='stable')]
    for j,num in enumerate([1,2,4,8,16,32,64]):
        K[j]+=f*max(0.,win[a[:num]].max(initial=0.)-r[2])
    b=np.where((m==3)|(m==2))[0];b=b[np.argsort(v[b,4],kind='stable')][:8]
    joint=max(r[1],win[b].max(initial=0.))
    gated=joint if int(w['K'])>=8 else r[1]
    j=int(np.argmin(np.where(m<=3,raw,np.inf)))
    early=r[3]-r[2]
    close(early,w['early']);close(early,-float(w['dR'])-float(w['dD'])/float(w['lam']))
    close(joint,w['k8joint'])
    result+=f*np.array(r+[r[2]-r[1],early,r[4]-r[3],r[5]-r[4],joint,gated,win[j],raw[0]-raw[j],len(b),len(b)if int(w['K'])>=8 else 0.])
    extra+=f*(win.max()-r[5])
 assert pos==len(ar) and len(count)==int(row['n']) and all(abs(x-1)<1e-8 for x in count.values())
 for name,ix in zip(['G1','G2','G3','G4','G5','last','early','forced','threshold','rawReal','raw'],[1,2,3,4,5,6,7,8,9,12,13]):close(result[ix],row[name])
 for n,g in zip([1,2,4,8,16,32,64],K):close(g,row['K'+str(n)])
 b=int(row['bits']);c,=[t for t in table('practical')if t['case']==k]
 close(result[10]*100/b,c['paidEight']);close(result[11]*100/b,c['gated'])
 close(result[14]/len(count),c['paid8Count']);close(result[15]/len(count),c['gatedCount'])
 print(k,len(count),'G1 %.5f early %.5f total %.5f shared8 %.5f %%'%(100*result[1]/b,100*result[7]/b,100*result[5]/b,100*result[10]/b))
 if row['split']=='other':
    A=np.load(d/'pol.npz',allow_pickle=False)['cols'].T
    gain=np.zeros(5)
    for u in read(d/'pol.csv'):
       i=int(u['offset']);n=int(u['n']);t=A[i:i+n]
       score=t[:,1:2]/32768+t[:,2:]/float(u['lam'])
       z=score[:,0].min()-score;best=z[:,1:3].max(1);on=t[:,0]>0
       gain+=float(u['weight'])*np.array([z[:,1].max(),z[:,2].max(),best.max(),np.maximum(best,0).max(),np.where(on,best-1,z[:,0]).max()])
    r,=[x for x in table('polarity')if x['case']==k]
    for name,v in zip(['plus','minus','oracleSign','oracleAll','paidSign'],gain):close(v*100/b,r[name])
    a=np.load(d/'cube.npz',allow_pickle=False)
    C=a['cost'];wt=a['weight'];base=C[:,:,0].min(1)
    mappings=[z for z in table('terminal_mapping')if z['case']==k];assert len(mappings)==81
    for v in mappings:
       f=list(map(int,v['rule'][1:]))
       close((base-C[:,np.arange(4),f].min(1))@wt,v['eqBits'])
    close(extra,float([x for x in table('bridge')if x['case']==k][0]['two']))
 return 100*result/b
def algebra():
 st=lambda a,p:((a&1)<<1)^((a>>1)^(p&1))
 for s,h,m,l in itertools.product(range(4),range(2),range(2),range(2)):
    f=lambda x,y:st(st(st(s,x),m),y)
    assert f(h,l)==f(1-h,1-l)
    assert st(s,h)&1!=st(s,1-h)&1
if __name__=='__main__':
 for ln in (P/'SHA256SUMS').read_text().splitlines():
    a,b=ln.split('  ',1);assert hashlib.sha256((P/b).read_bytes()).hexdigest()==a,b
 algebra()
 out=[]
 for row in table('attribution'):out.append(verify(row['case'],row))
 for k,scope in [('main',out[:4]),('other',out[4:])]:
    a=np.mean(scope,axis=0);z,=[v for v in table('means')if v['sample']==k]
    assert abs(a[7]-float(z['early_pct']))<6.e-6
 print('PASS. No BD-rate claim.')
