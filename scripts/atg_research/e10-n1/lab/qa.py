from details import *
def check():
 assert clocks
 assert len(tab('bvi_verified'))==137
 assert len(tab('recon'))==26 and len(tab('reject'))==3
 pts=index(tab('bvi_points'),'case','mask');sha_set={}
 for t in tab('timings'):
  key=t['case'],str(max(0,int(t['mask'])))
  p=pts[key]
  assert t['stream']==p['stream'] and t['status']=='0'and t['verified']==p['frames']
  if int(t['mask'])>0:sha_set[key]=1
 assert len(sha_set)==512
 for zone in ['bvi','off']:
  assert len(tab(zone+'_native'))==2
 for i,n in enumerate((318,636,2544,1272,160,2,70,560)):
  assert len(tab(['summary','curves','qp','qp_mean','marginal','jitter','clock_summary','clock_points'][i]))==n
 print('verified',len(sha_set),'points',sum(int(p['frames'])for k,p in pts.items()if int(k[1])>0),'frames per pass')
 print('timing MD5',sum(int(r['verified'])for r in tab('timings')))
 for c in cfs:
  y=[i for i in range(1,32)if not any((ratio(c,j)<=ratio(c,i)and mainrate(c,j)<mainrate(c,i))for j in range(1,32))]
  print(c,'front',[(name(i),round(mainrate(c,i),4),rfmt(ratio(c,i))) for i in sorted(y,key=lambda t:ratio(c,t))])
 for c in cfs:
  for i,j in [(15,11),(31,15),(31,11),(15,3)]:print(c,i,j,rfmt(rel(c,i,j)))
 if (pub/'N1-R2.pdf').exists():
  text=(root/'log/sheet3.txt').read_text()
  for q in full_order:
   for k in [*times(q),*show(q)]:assert k in text,(q,k)
if __name__=='__main__':check()
