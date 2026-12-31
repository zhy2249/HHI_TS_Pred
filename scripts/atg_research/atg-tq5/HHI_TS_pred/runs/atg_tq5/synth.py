from finalfield import *
from events import events
N=14
names=['constant','level','O','sig','GTraw','GTw','GTj','O+GT','O+GT+lev','balanced','sparse','low','high','dc']
def group(x):
 a=x['lev'];q=x['q'];o=x['O'];v=x['j'];sg=np.maximum(0,x['sraw']);r=x['graw'];w=x['gw1'];f=x['gj3']
 ones=np.ones_like(v)
 # Q6 units of a half-step. Predetermined from the C and E development projections.
 def near(c):return np.floor(.5+c).astype('i4')
 def prob(p):return 3-((p+32)>>6)
 return np.stack([ones,2-np.minimum(a-1,4),4-o,4-((sg+64)>>7),prob(r),prob(w),prob(f),
    near(4-.75*o-f/128.),near(4-.75*o-np.minimum(a-1,4)*.5-f/160.),
    near(3-.75*o-np.minimum(a-1,4)*.5-f/256.+(v>=4)),(o==0)*4, (f<128)*3,-3*(f>=320),((v==0)*(-2))],1)
def inject(t):
 key='  CoeffBuf tempCoeff = CoeffBuf(m_tempCoeff, area);'
 return 'thread_local const int *tq5_override=nullptr;\n'+replace(t,key+'\n  if (!skipDequant)',key+'''
  if(tq5_override)std::copy_n(tq5_override,uiWidth*uiHeight,m_tempCoeff);
  else if (!skipDequant)''')
def buildbank():
 d=V/'bank';d.mkdir(exist_ok=True)
 text=(L/'catalog.h').read_text().split('namespace probe {')[0]+'''
extern thread_local const int *tq5_override;
namespace tq5{
inline void bank(TrQuant& tr,TransformUnit &tu,const QpParam&qp) {
'''+cond()+'''
 static FILE *f=fopen("coeff.bin","rb"),*out=fopen("pulse.bin","wb");
 int32_t key[7],a[1024];Pel data[1024];
 if(!f||!out||std::fread(key,4,7,f)!=7||key[0]!=s.m_poc||key[1]!=b.x||key[2]!=b.y||key[3]!=w||key[4]!=h||key[5]!=L)std::abort();
 for(int i=0;i<key[6];i++){
   if(std::fread(a,4,n,f)!=size_t(n))std::abort();
   tq5_override=a;
   PelBuf tile(data,b);
   tr.invTransformNxN(tu,c,tile,qp,true);
   tq5_override=nullptr;
   if(std::fwrite(data,2,n,out)!=size_t(n))std::abort();
 }
}
}
'''
 synced(d/'pulse.h',text)
 a=m1(3)/'source/Lib'
 o=alter('DecoderLib','DecCu','#include "pulse.h"\n'+hook((a/'DecoderLib/DecCu.cpp').read_text(),'tq5::bank(*m_pcTrQuant,{tu},cQP)'),d,3)
 q=alter('CommonLib','TrQuant',inject((a/'CommonLib/TrQuant.cpp').read_text()),d,3)
 codec.link(m1(3),'DecoderApp',[o,q],d/'Bank')
def bank(k,maker=group):
 x=events(k);g=maker(x);nmodel=g.shape[1];a=wdir(k,3)
 blocks=list(word(k));N=len(blocks)
 starts=np.r_[0,np.cumsum([h[3]*h[4]for h,y in blocks])]
 ids=x['bid']
 flat=np.zeros(starts[-1]*nmodel,np.int32)
 for s in range(nmodel):
    idx=nmodel*starts[ids]+(starts[ids+1]-starts[ids])*s+x['r']
    flat[idx]=np.sign(x['q'])*np.sign(g[:,s])*np.floor(.5+x['step']*np.abs(g[:,s])/8.).astype(np.int32)
 with tempfile.TemporaryDirectory(dir=V)as w:
    w=P(w)
    with (w/'coeff.bin').open('wb')as fp:
        for i,(h,y)in enumerate(blocks):
            fp.write(struct.pack('<7i',*h[:5],h[6],nmodel));fp.write(flat[starts[i]*nmodel:starts[i+1]*nmodel].tobytes())
    codec.decoded(V/'bank/Bank',a/'stream.bin',w,case(k)['hashes'],'bank',w/'rec.yuv')
    assert sha(w/'rec.yuv')==load(a/'meta.json')['rec']
    p=np.fromfile(w/'pulse.bin','<i2')
 assert len(p)==len(flat)
 delta=np.empty((nmodel,starts[-1]),np.int16)
 for i,(h,y)in enumerate(blocks):delta[:,starts[i]:starts[i+1]]=p[starts[i]*nmodel:starts[i+1]*nmodel].reshape(nmodel,-1)
 return delta
def pixels(k):
 org=raw(k);rec=plane(k,wdir(k,0)/'rec.yuv')
 target=[];base=[];lam=[];order=[];pre=[];prior=[];residual=[];lamb=multipliers(k);qr=[]
 for j,(h,block) in enumerate(word(k)):
    p,x,y,w,height=h[:5];slice0=(p,slice(y,y+height),slice(x,x+w))
    target.append(org[slice0].ravel());base.append(rec[slice0].ravel());order.append(np.full(w*height,j))
    lam.append(np.full(w*height,lamb[p,x//128,y//128]));pre.append(np.clip(block[:,1]+block[:,2],0,1023));prior.append(block[:,0]);residual.append(block[:,2]);qr.append(np.full(w*height,h[5]))
 return [np.concatenate(a)for a in (target,base,lam,order,pre,prior,residual,qr)]
def measure(k,delta,labels):
 a,b,lam,ids,pre,prior,r,qr=pixels(k)
 B=load(wdir(k,3)/'meta.json')['bits'];den=sum(load(wdir(k,0)/'meta.json')['sse'])
 out=[]
 for z,u in zip(delta,labels):
    for q in (8,):
        continuous=z.astype(float)/q
        shift=np.sign(z)*((np.abs(z.astype(np.int32))+q//2)//q)
        off=np.clip(shift+b,0,1023)-b
        life=off*(2*(a-b)-off)
        out.append(dict(key=k,method=u,float_eq=100*np.sum(continuous*(2*(a-b)-continuous)/lam)/B,eq=100*np.sum(life/lam)/B,
        deltaSSE=-int(life.sum()),psnr=10*np.log10(den/(den-life.sum())),pixels=int(np.count_nonzero(off)),N=len(a)))
 return out
def cost(k):
 delta=bank(k)
 np.save(V/f'dev_{k}.npy',delta)
 data=measure(k,delta,names);return data
if __name__=='__main__':
 if 'build'in sys.argv:buildbank()
 with cf.ThreadPoolExecutor(2)as pool:a=[z for m in pool.map(cost,dev)for z in m]
 write(V/'bank.csv',a)
 for n in names:
    y=[z for z in a if z['method']==n]
    print(n,*['%+.4f'%z['eq']for z in y],'float,actual',*[round(st.mean(v[k]for v in y),5)for k in ('float_eq','eq','psnr')],flush=True)
