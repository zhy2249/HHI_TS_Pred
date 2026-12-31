from ref import *
import numpy as np, itertools
def visits(k,folder='m1',complete=True,maxv=None):
    path=R/folder/k
    if complete:
        sig=jsonfile(path/'receipt.json')
        assert sig['table']==sha(path/'paths.csv')and sig['visits']==sha(path/'visits.csv')
    file=(path/'visits.csv').read_bytes().splitlines(keepends=True)
    vv=list(csv.DictReader([v.decode()for v in file if v.endswith(b'\n')]))
    with (path/'paths.csv').open()as src:
        header=src.readline()
        for v,chunk in itertools.groupby((s for s in src if s.endswith('\n')),key=lambda s:int(s.split(',',1)[0])):
            if v>len(vv):break
            if maxv and v>maxv:break
            if not complete and v==len(vv):break
            f=vv[v-1]
            assert int(f['visit'])==v
            a=np.loadtxt(list(chunk),delimiter=',',dtype=np.int64,ndmin=2,usecols=tuple(range(25)))
            assert a[0,2]==0 and a[0,1]==int(f['id'])
            yield f,a
def overview(k):
 seen=set();out=[]
 for f,a in visits(k,complete=False):
    if f['id']in seen:continue
    seen.add(f['id'])
    J=a[:,23]/float(f['lambda'])+a[:,24]/32768
    V=J[0]-J
    base=V[a[:,2]<=2].max();j=V.argmax()
    if V[j]>base+1e-8:
       p=a[j]
       out.append([int(f['id']),V[j]-base,*p[2:22],(a[0,23]-a[j,23])/float(f['lambda']),(a[0,24]-a[j,24])/32768,int(f['K']),int(f['L'])])
 x=np.array(out)
 print(k,len(seen),len(x))
 for col,name in [(2,'mode'),(6,'kind'),(17,'support'),(18,'ham')]:
    print(name,[(int(i),sum(x[:,col]==i),round(float(x[x[:,col]==i,1].sum()),1))for i in np.unique(x[:,col])[:9]])
 print('p10,p50,p90 j,gap,surplus,minpos,maxpos,dist,rate',np.round(np.percentile(x[:,[4,11,12,19,20,22,23]],(10,50,90),axis=0)*np.array([1,1/32768,1/32768,1,1,1,1]),2))
if __name__=='__main__':
 for k in keys:overview(k)
