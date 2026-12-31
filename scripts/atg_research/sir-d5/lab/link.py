from base import *
def link():
 dig=idx([r for r in at(p/'sir-d3','inputs') if r['corpus']=='CTC'],'case')
 new=[];record=[]
 for t0 in get('panel'):
  key=t0['case'];m0=dig[key,];assert t0['source']==m0['source']
  path=nj/'raw'/key;files=[(path if t0['window']=='later' else l/'work'/key)/'n1.dat']+[path/f'g{h}.dat'for h in range(2,7)]+[q/'wire'/key/f'g{h}.dat'for h in [2,3]]
  for tag,f in zip(['n1','f2','f3','f4','f5','f6','q2','q3'],files):
   assert sha(f)==m0[tag],(tag,key)
  new.append(' '.join([key,*map(str,files)])+'\n')
  record.append(m0)
 save('orig',record)
 write(work/'old.txt',''.join(new))
if __name__=='__main__':link()
