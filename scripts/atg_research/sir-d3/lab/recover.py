from trade import *
def export_fit(name,word):
 aa=[]
 for line in (models/(name+'.fit')).read_text().splitlines():
  code=line.split();g,j,k,x,b=map(int,code[:5]);z=np.asarray(code[5:],float);assert len(z)==SP[k]['levels']*2
  row=numeric(g,j,k,*np.split(z,2),word)
  if x>=0 and b:row.update(feature=x,slope=b)
  aa.append(row)
 savejson(models/(name+'_'+str(word)+'.json'),aa)
if __name__=='__main__':
 names=[]
 for line in (meta/'recover').read_text().splitlines():
  tag=line.split()[0]
  for w in ('dense','four',6,18):
   export_fit(tag,w);names.append(tag+'_'+str(w))
 rates(names,'recover');show('recover');save('recover_pre',[dict(**occupancy(n),affine=sum(bool(a.get('slope'))for a in pointer(models/(n+'.json'))))for n in names])

