from blocks import *
def build_catalog():
 s=(P3/'region.h').read_text()
 s=s.replace('tu.mtsIdx[c]!=MtsType::DCT2_DCT2||TU::getNstIdx(tu,c)','tu.mtsIdx[c]==MtsType::SKIP||!TU::getDelayedSignCoding(tu,c)')
 s=s.replace('int(tu.depth)','int(tu.mtsIdx[c])')
 (R/'catalog.h').write_text(s)
 relink(build,S,'Observe','Decoder',[('DecCu','Decoder')],lambda n,x:'#include "catalog.h"\n'+injection(x))
def records(k):
 p=R/'anchors'/k/'region.bin'
 a=np.fromfile(p,'<i4');idx=0
 while idx<len(a):
    u=a[idx:idx+16];idx+=16
    n=int(u[3])*int(u[4]);b=a[idx:idx+7*n].reshape(n,7);idx+=7*n
    yield u,b
 assert idx==len(a)
def verify(k):
 path=R/'anchors'/k
 p=run(k,R/'Observe',path,source(k))
 z=read(T4/'orb_eval'/k/'stats.csv')
 a=list(records(k));checked=set();old=list((u,v)for u,v in a if u[0]==0)
 assert len(z)==len(old)
 tab=np.loadtxt(T4/'wide'/k/'costs.csv',delimiter=',',skiprows=1)
 q=tab[tab[:,11]==-1]
 assert len(a)==len(q)
 for i,(u,b)in enumerate(a):
    assert np.array_equal(u[:6],q[i,1:7])and u[15]==q[i,19] and u[7]==q[i,13]
    p0,x,y,w,h=map(int,u[:5])
    assert ((b[:,0]-np.clip(b[:,1]+b[:,2],0,1023)).astype(np.int64)**2).sum()==q[i,16]
    for j in range(x,x+w,4):
     for v in range(y,y+h,4):
        key=(p0,j,v);assert key not in checked;checked.add(key)
 p.update(blocks=len(a),first=len(old),occupied=len(checked)*16,sha=sha(path/'region.bin'))
 (path/'receipt.json').write_text(json.dumps(p,indent=1));print(k,len(a),len(old),flush=True)
if __name__=='__main__':
 if 'build'in sys.argv:build_catalog()
 for k in keys:verify(k)
