from data import *
L=p/'e10-n1-joint'
def prev(n):return rows(L/'tables'/(n+'.csv'))
def zpath(k):return L/'work'/k/'n1.dat'
def init():
 train=prev('bvi');other=prev('capture')
 assert len(train)==137 and len(other)==48 and len({v['seq'] for v in train})==29
 assert len({v['seq'] for v in train if v['role']=='bvi_check'})==6
 assert {v['source']for v in train}.isdisjoint({v['source'] for v in other})
 assert {v['seq'].lower()for v in train}.isdisjoint({v['seq'].lower()for v in other})
 assert not set(W0)&set(tests)
 assert sum(int(q['events'])for q in train)==8967392
 assert sum(int(q['frames'])for q in train)==3110
 assert [(v['name'],int(v['trail']))for v in prev('inventory')]==[(n,int(t))for n,t in zip(names,ntrail)]
 for q in train+other:
  k=q['case'];f=zpath(k)
  assert sha(f)==q['data']and f.stat().st_size==int(q['events'])*92
  assert (W0[k]['sha256']if k in W0 else tests[k]['source'])==q['source']
  assert (q['role']=='bvi_check')==(int(k[:2])in(2,8,12,17,25,28)if k in W0 else False)
 write(tables/'bvi.csv',train);write(tables/'capture.csv',other)
 write(tables/'cases.csv',list(tests.values()))
 write(tables/'fields.csv',[dict(address=i,label=s,taskSet='S'if i in set.union(*banks0[0])else'QFD',slot=max(pos[0][i],pos[1][i]),trail=int(ntrail[i]),expression=address[i])for i,s in enumerate(names)])
 put(meta/'dict.h','constexpr int slot[144]={'+','.join(map(str,np.maximum(pos[0],pos[1])))+'};\nconstexpr int trail[144]={'+','.join(str(int(t))for t in ntrail)+'};\nconstexpr int secondary[144]={'+','.join(str(int(i in set.union(*banks0[1])))for i in range(144))+'};\n')
 put(meta/'bvi.list',''.join(f"{t['case']} {int(t['role']=='bvi_check')} {int(t['cfg']=='RA')} {t['events']} {int(t['case'][:2])}\n"for t in train))
 print(len(train),len(other),sha(meta/'bvi.list'))
if __name__=='__main__':init()
