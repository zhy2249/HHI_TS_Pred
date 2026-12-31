from scale import *
def fit(j,name,src,scale,lam,smooth,core=4):
 tag=name+str(j);out=models/(tag+'.json')
 if out.exists()and out.stat().st_size:return
 tables0=scalein=globals()['scale'](j,src)['tables'];m=len(tables0);op={};rows0=[]
 for a in tables0:
  line=[]
  for z in a['tests']:
   k=tuple(z)
   if k not in op:op[k]=len(op)
   line.append(str(op[k]))
  rows0.append(' '.join(line))
 p=models/(tag+'.par');r=models/(tag+'.txt')
 put(p,'\n'.join([f'{j} 0 1362 {m} 8 0 -1 1 {lam} {smooth}',str(len(op)),*[f'{i} {v}'for i,v in op],*rows0,'8 8 1 .985','8 6 .96 .95'])+'\n')
 log('fit',tag)
 v=run([root/'bin/fine',p,r],root,'log/train'+tag,core)
 it=iter(r.read_text().splitlines());ar=[]
 for z in range(2):
  result=next(it);tab=[]
  for _ in tables0:
   a=list(map(int,next(it).split()));assert len(a)==78
   tab.append(dict(tests=list(zip(a[2:14:2],a[3:14:2])),weights=[a[0]*b+a[1]for b in a[14:]]))
  ar.append(dict(bank=j,trial=result,tables=tab))
 put(out,ar);cold(models/('data'+str(j)));os.sync();log('done',tag,v['cpu'])
def run0():
 for j in banks[5]:fit(j,'W','T0+U0',4,2,.35)
 trials=[series(f'W{z}N5',5,1625+z*10,model(5,src,num,den*4))for z,(src,num,den)in enumerate([('W0',1,1),('W1',1,1),('W0',9,8),('W0',7,8)])]
 report('W5',replay(trials,'W5',False,2))
if __name__=='__main__':run0()

