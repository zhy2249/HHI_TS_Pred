from config import *
def init():
 g=2
 src=rd(meta/'G2.frozen.json')
 for nm,dig in src.items():assert sha(root/'models'/nm)==dig
 # 0,1 HSP. 2 HS. 3..5 HP. 7 H. 8,9 SF. 10 HF. 14 H.
 which={0:56,1:56,2:59,3:60,4:60,5:60,7:51,8:61,9:61,10:62,14:51}
 family=list(map(int,(meta/'2_families.txt').read_text().split()))
 index=[which.get(q,50)for q in family]
 base=(root/'models/2_50.inl').read_text()
 def split(nm):
  m=(root/'models'/nm).read_text().split('w1[286][32] = {\n')
  a,b=m[1].split('\n};',1)
  v=a.splitlines();assert len(v)==286
  return m[0],v,b
 a,lines,b=split('2_50.inl')
 modules={int(k[2:4]):split(k)[1]for k in src}
 join=[modules[t][j]for j,t in enumerate(index)]
 put(root/'models/2_70.inl',a+'w1[286][32] = {\n'+'\n'.join(join)+'\n};'+b)
 ms=meta/'2_restriction.txt'
 vec={int(l.split()[0]):l.split()[1:]for l in ms.read_text().splitlines()}
 vec[70]=[vec[t][j]for j,t in enumerate(index)]
 put(ms,''.join(str(t)+' '+' '.join(vals)+'\n'for t,vals in vec.items()))
 put(meta/'C0.json',dict(models=which,identity=hex(identifier(2,70)),sha=sha(root/'models/2_70.inl')))
if __name__=='__main__':init()
