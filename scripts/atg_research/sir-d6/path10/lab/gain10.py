from ten import *
def reports(tags):
 src=sum([tab10('pursue'+j)for j in tags],[]);b=[]
 for (i,m,h),z in by(src,lambda u:(u['i'],u['m'],u['step'])).items():
  row=co[i];assert row['part']=='select'
  b.append(dict(m=m,step=h,i=i,seq=row['seq'],cfg=row['cfg'],gain=100*sum(float(r['bits'])for r in z)/int(row['bits'])))
 q=report(b,['gain'],['m','step'])
 clips=report(b,['gain'],['m','step','seq'])
 for t in q:
  data=[r for r in clips if all(r[a]==t[a]for a in ('m','step','cfg'))]
  assert t['clips']==len(data)==4
  t.update(low=min(u['gain']for u in data),positive=sum(u['gain']>0 for u in data))
 for m,x in by(q,lambda r:r['m']).items():
  for cfg in ['LB','RA']:
   print(m,cfg,' '.join('%.5f'%r['gain']for r in x if r['cfg']==cfg))
 save10('seek',q);save10('seek_points',b);save10('seek_clips',clips)
 for tag in tags:
  tr=tab10('taps'+tag)
  for m,rx in by(tr,lambda r:r['m']).items():
   print(m," ".join(r['t']+'='+r['key']+'_'+r['d']for r in sorted(rx,key=lambda r:-float(r['cv']))[:10]))
if __name__=='__main__':reports(sys.argv[1:])

