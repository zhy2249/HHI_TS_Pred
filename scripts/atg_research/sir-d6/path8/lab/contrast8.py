from eight import *
names='add_const cycle_const full_const root b1 p1 cell b4 p4 raw_b4 raw_p4 sum4 half_b half_p half_rawb half_rawp half_sum quarter_b quarter_p quarter_sum half_single half_root_b half_root_both'.split()
def run():
 a=[]
 for (i,j),ds in by(tab8('contrast8'),lambda v:(v['i'],int(v['id']))).items():
  q=co[i];assert len(ds)==50 and q['part']=='select'
  p=lambda s:100*sum(float(x[s])for x in ds)/int(q['bits'])
  a.append(dict(i=i,id=j,op=names[j],seq=q['seq'],cfg=q['cfg'],qp=q['qp'],gain=p('gain'),quad=p('second'),coef=100*float(ds[-1]['gain'])/int(q['bits'])))
 save8('contrast_pt',a)
 z=report(a,['gain','quad','coef'],['id','op'])
 for r in z:
  d=[u for u in a if u['id']==r['id']and u['cfg']==r['cfg']]
  r.update(wins=sum(u['gain']>0 for u in d),low=min(u['gain']for u in d),high=max(u['gain']for u in d))
 save8('contrast_roll',z)
 for name,b in by(z,lambda r:r['op']).items():print(name,*[round(q[x],5)for q in b for x in ('gain','wins')])
if __name__=='__main__':run()
