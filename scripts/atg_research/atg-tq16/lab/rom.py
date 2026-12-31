from core import *
u=P(os.environ['U'])/'source/Lib/CommonLib'
r=(u/'Rom.cpp').read_text('latin1');tt=(u/'RomTr.cpp').read_text('latin1')
def get(s,k):return s.split(k,1)[1].split('=',1)[1].split(';',1)[0]
def ns(s):return [int(z)for z in re.findall('-?[0-9]+',re.sub('//[^\n]*','',s))]
def matrix(name,n):
 k=f'DEFINE_{name}_P{n}_MATRIX'
 m=tt.split('#define '+k+'(',1)[1].split('\n\n')[0].split(')',1)
 p=m[0].replace(' ','').strip().split(',')
 v=ns(get(tt,f'g_trCore{name}P{n}[').split(k+'(',1)[1].split(')')[0])
 assert len(p)==len(v)
 d=dict(zip(p,v))
 a=re.sub('[a-zA-Z]+',lambda t:str(d[t[0]]),m[1])
 return np.array(ns(a)).reshape(n,n)
def allmat(n):
 k=np.arange(n)[:,None];x=k.T
 a=[matrix(name,n) for name in ['DCT2','DCT8','DST7']]
 b=np.cos(np.pi*k*x/(n-.5))*np.where(k==0,2**-.5,1)*np.where(x==0,2**-.5,1)*np.sqrt(2/(n-.5))
 b=[b,np.sin(np.pi*(k+.5)*(x+.5)/n)*np.sqrt(2/n),np.sin(np.pi*(k+1)*(x+1)/(n+1))*np.sqrt(2/(n+1)),np.eye(n)]
 a.extend([np.rint(s*64*np.sqrt(n))for s in b])
 if n<=16:a.extend(np.array(ns(get(r,f'KLT{n}['))).reshape(2,n,n))
 return np.array(a,'i2')
l={f'm{n}':allmat(n)for n in [4,8,16,32]}
for k,dim in [('g_aucIpmToTrSet',(16,36)),('g_aucTrSet',(80,6)),('g_aiIdLut',(3,3))]:l[k]=np.array(ns(get(r,k+'[')),'i2').reshape(*dim)
assert np.array_equal(np.array(['DCT8 DST7 DCT5 DST4 DST1'.split().index(w)+1 for w in re.findall('TransType::(\\w+)',get(r,'g_aucTrIdxToTr['))]).reshape(25,2),np.array(list(it.product(range(1,6),repeat=2))))
np.savez_compressed(data/'k.npz',**l)
write('origin',[dict(file=str(p.relative_to(u.parent)),sha256=sha(p))for p in [u/n for n in ['Rom.cpp','RomTr.cpp','TrQuant.cpp','TrQuant_EMT.cpp','DepQuant.cpp','TypeDef.h','UnitTools.cpp','CommonDef.h']]+[u.parent/'EncoderLib/CABACWriter.cpp']],data)
