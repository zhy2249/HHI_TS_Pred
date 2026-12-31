from events import *
import re,concurrent.futures as cf
U=P(os.environ['U'])
s=(U/'source/Lib/CommonLib/Contexts.cpp').read_text().split('m_binFracBits[512] = {',1)[1]
lut=np.array([int(k) for k in re.findall(r'\d+',s.split('};',1)[0])],dtype='i4').reshape(512,2)
titles=['BQMall','Johnny','PartyScene','BasketballDrill','KristenAndSara','FourPeople','RaceHorsesC']
windows=[64,64,320,64,448,96,32,384,352,128];names=titles+['BasketballDrill','Johnny','RaceHorsesC']
records={q['case']:q for q in read(R4/'cases.csv')}
low=[]
for g,(title,start)in enumerate(zip(names,windows)):
 for qp in (22,27,32,37):
  k=f'LB_{title}_s{start}_f32_q{qp}'
  rec=records[k];assert int(rec['frames'])==32
  row=dict(i=len(low),role='learn'if g<3 else 'select'if g<5 else 'eval'if g<7 else'extra',group=g,**rec)
  low.append(row)
def obtain(q,fr):
 k=q['case'];ename=f'{fr}.events';s=R10/'trace'/k/'receipt.json';base=js(s);src=R4/'trace'/k/'receipt.json';ex=js(src)
 assert base['input']==q['sha256'] and ex['source']==sha(s) and base['frames']==ex['frames']==32
 name='trace/'+k+'/'+ename;f,h=loc[name]
 with zipfile.ZipFile(f)as z:b=z.read(name)
 assert digest(b)==h==base['files'][ename]==ex['files'][ename]
 return np.frombuffer(b,dt),h,sha(src)
def group(a):
 i=(a['phase']==8)&(a['plane']==1)&(a['position']>0)
 b=a[i];f=np.flatnonzero((b['kind']==0)|((b['kind']==1)&(b['edge']>0)))
 if not len(f):return None
 assert f[0]==0
 x=b[f];length=np.diff(np.r_[f,len(b)])
 e=(x['edge']!=0)*1;u=np.repeat(np.arange(len(f)),length)
 m=np.add.reduceat(b['truth'].astype(int),f)+e
 assert min(m)>=0 and max(m)<=8
 assert np.array_equal(length,1-e+np.minimum(7,m))
 assert np.all(b['kind']==np.arange(len(u))-f[u]+e[u])
 assert np.array_equal(b['truth'],(m[u]>b['kind']).astype('u1'))
 assert np.array_equal(b['position'],x['position'][u])
 assert np.array_equal(b['groupIndex'],x['groupIndex'][u])
 assert np.all((x['edge']==2)|(x['position']<np.roll(x['position'],1)))
 assert np.all((x['span']==x['position'])==(x['edge']==2))
 assert np.all(x['step']>0)
 w=np.array([10,12,16,20,22]);w0=w[b['weight']>>3];w1=w[b['weight']&7]
 r=(w0*b['fast']+w1*b['slow'])>>(11+((w0+w1)>32))
 assert np.array_equal(b['r'],r)
 token=lut[r,b['truth']]
 cost=np.add.reduceat(token,f).astype('i4')
 # Archived states are sufficient for price comparisons. No arithmetic coding.
 z={k:x[k]for k in 'position span mass occupied groupIndex state x y step nz group edge prediction mode inter reverse maxX maxY'.split()}
 z.update(m=m.astype('u1'),cost=cost,ctx=x['c'],pr=x['r'],n=length.astype('u1'),sig=np.where(e==0,token[f],0),idgt=np.where(m>0,b['c'][np.minimum(f+1-e,len(b)-1)],0))
 # Baseline signal history for lossless comparison and independent context audit.
 z['g1']=np.where(m>0,token[np.minimum(f+1-e,len(b)-1)],0)
 z['tail']=np.where(m>1,cost-z['sig']-z['g1'],0).astype('i4')
 z['sig']=z['sig'].astype('i4')
 assert np.all(cost==z['sig']+z['g1']+z['tail'])
 return z
def job(q):
 i=q['i'];acc=[];audit=[];ctx=np.zeros((2,1362),dtype='i8')
 k=q['case'];log=(R4/'trace'/k/'decode.log').read_text(errors='replace')
 assert len(re.findall(r'\(OK\)',log))==32
 for fr in range(32):
  a,h,src=obtain(q,fr)
  z=group(a);active=(a['phase']==8)&(a['plane']==1)&(a['position']>0)
  ctx[0]+=np.bincount(a['c'][active],minlength=1362)
  ctx[1]+=np.bincount(a['c'][~active&(a['c']<1362)],minlength=1362)
  if z is None:continue
  z['fr']=np.full(len(z['m']),fr,'u1');acc.append(z)
  audit.append(dict(i=i,fr=fr,sha=h,positions=len(z['m']),body=int(z['cost'].sum()),receipt=src))
 x={k:np.concatenate([z[k]for z in acc])for k in acc[0]}
 np.savez_compressed(data/f'L{i}.npz',**x)
 print(i,len(acc),len(x['m']),round(x['cost'].sum()/32768/int(q['bits']),3),flush=True)
 return audit,ctx
if __name__=='__main__':
 import sys
 with cf.ProcessPoolExecutor(4)as w:r=list(w.map(job,low[:1]if len(sys.argv)>1 else low))
 if len(sys.argv)==1:
  write('cases',low,data);write('events',sum([s[0] for s in r],[]),data)
  np.save(data/'ctx.npy',np.stack([s[1] for s in r]));np.save(data/'lut.npy',lut)
