from joint import *
from variants import stage
from recover import loop
def hold(i):
 oldcase(i)
 x=group(i)
 bank(i,1,'cold10_5')
 stage(i,1,0)
 return i
def inter(i):
 a=baseline(i,0);x=group(i)
 p1=dict(scope='one',k=4,shared=0,fee=0,menu='0,1,2,3|0,1,2,7|0,1,2,3|0,1,2,3')
 modes=[dict(t,k=int(t['k']),shared=int(t['shared']),fee=int(t['fee']))for t in read(out/'book.csv')]+[p1]
 r=[]
 for md in modes:
  c=choose(x,a,md)
  r.append(output(i,0,a,c,md['scope'],str(md['k'])+'_'+str(md['shared'])))
 return r
def merged():
 A=read(out/'intra.csv');B=read(out/'complete.csv');out0=[]
 for name,p,q in [('Full','new','Iall'),('F0','new0','Iall'),('RP','one','I05'),('P4R6','all','I6'),('R1','budget','I5'),('R2','budget','I05'),('R3','budget','I015'),('R6','budget','I6'),('P1','one','-'),('P4','all','-'),('Pnew','new','-')]:
  for i in ids():
   x=next(t for t in B if int(t['i'])==i and t['name']==p.removesuffix('0')and t['rule']==('4_1' if p=='new0' else '4_0'))
   y=next(t for t in A if int(t['i'])==i and t['rule']==q) if q!='-' else {}
   def v(u,t):return float(x[u])+float(y.get(t,0))
   out0.append(dict(i=i,case=rows[i]['case'],variant=name,lo=v('raw','lo_raw'),scenario=v('raw','raw'),hi=v('raw','hi_raw'),localLo=v('local','lo_local'),local=v('local','local'),localHi=v('local','hi_local'),postLo=v('post','lo_post'),post=v('post','post'),postHi=v('post','hi_post'),alt=v('alt','alt'),altLo=v('alt','lo_alt'),altHi=v('alt','hi_alt'),first=v('first','first'),D=v('dist','D'),R=v('rate','rate'),tax=v('overhead','tax'),added=v('expand','added'),lost=v('regret','regret'),intra=float(y.get('raw',0)),inter=float(x['raw'])))
 write('comparison',out0);r=average(out0,'comparison_mean',['variant'],list(out0[0])[3:])
 for t in r:
  if t['split']in ['eval','L26']:print(t['split'],t['variant'],np.round([t[k]for k in ['lo','scenario','hi','local','post','alt']],5))
if __name__=='__main__':
 if 'merge'not in sys.argv:
  with ProcessPoolExecutor(5)as ex:print(list(ex.map(hold,ids('eval'))),flush=True)
  z=summary(ids());write('baseline',z);average(z,'baseline_mean',['I'],list(z[0])[2:])
  eval_i(True)
  with ProcessPoolExecutor(5)as ex:u=sum(ex.map(inter,ids()),[])
  write('complete',u);agg(u,'complete_mean')
  for k in ['eval','select']:
   w=calc(k,55);write('limit_'+k,w)
  with ProcessPoolExecutor(5)as ex:r=sum(ex.map(loop,ids('eval')),[])
  z=[{k:(int(v) if k in ('i','b','n','on','marks','fromDCT','toDCT') else v if k in ('name','rule','feeCheck') else float(v)) for k,v in x.items()}for x in read(out/'phase.csv')]+r
  write('decode_label',z);agg(z,'decode_mean')
 merged()
