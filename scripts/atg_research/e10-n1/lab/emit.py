from core import *
cm=proj/'source/Lib/CommonLib'
def owner(i):return 0 if i<2 else 1 if i<26 else 2 if i<48 else 4 if i<68 else 8 if i<108 else 16
def name(m):return ''.join(c for i,c in enumerate('SPRVJ')if m>>i&1) if 0<m<32 else 'B' if m==32 else 'Current'
def export():
 blobs=[];stats=[];banks=[(0,0)]*4;files={};dictionary=[]
 for m in range(1,33):
  for k in range(4):
   f=root/'models'/f'{m}_{k}.txt'
   b=f.read_bytes();files[f.name]=sha(f)
   header,content=b.split(b'\n',1);trees,n=map(int,header.split());assert 0<=trees<=16
   banks.append((len(blobs),trees));data=[];start=0
   for j in range(n):
    cut=content[start];assert content[start+1]==32
    end=content.index(b'\n',start+2);key,jump=map(int,content[start+2:end].split())
    data.append((cut,key,jump));start=end+1
   assert start==len(content)
   used=cc.Counter()
   def tree(i,depth):
    assert depth<=5
    cut,k,d=data[i]
    if k==255:
     assert 32<=d<=224
     return i+1
    key=k&127;assert not owner(key) or owner(key)&m
    used[key]+=1
    mid=tree(i+1,depth+1);assert i+d==mid
    return tree(mid,depth+1)
   j=0
   for i in range(trees):
    end=tree(j+1,0);assert j+data[j][2]==end;j=end
   assert j==n
   stats.append(dict(mask=m,name=name(m),target=k,trees=trees,checks=sum(used.values()),nodes=n,bytes=3*n,fields=len(used),**{name(x) if x else 'base':sum(t for j,t in used.items()if owner(j)==x) for x in (0,1,2,4,8,16)}))
   for key,count in sorted(used.items()):dictionary.append(dict(mask=m,name=name(m),target=k,field=key,source=name(owner(key))if key>=2 else'base',frequency=count))
   blobs+=data
 write(tables/'banks.csv',stats);write(tables/'fields.csv',dictionary)
 src='''// N1-R2. Each SPS profile owns separate banks for split, QT, orientation and BT/TT.
struct Branch { uint8_t cut,index,offset; };
struct Entry { uint32_t start; uint32_t trees; };
static_assert(sizeof(Branch)==3 && sizeof(Entry)==8);
static constexpr Entry entries[]={
'''+','.join('{%d,%d}'%t for t in banks)+'\n};\nstatic constexpr Branch nodes[]={\n'
 src+='\n'.join(''.join('{%d,%d,%d},'%v for v in blobs[i:i+10])for i in range(0,len(blobs),10))+'\n};\n#include "N1Score.h"\n'
 put(cm/'N1Tables.inl',src)
 put(meta/'regenerated.json',dict(version='N1-R2',models=files,tables=sha(cm/'N1Tables.inl'),trainer=sha(lab/'fitb.cpp'),fit=sha(meta/'bvi.lst'),inputs=sha(cm/'N1Engine.inl'),context=sha(cm/'N1Refs.inl'),form=sha(cm/'N1Score.h')))
 log('frozen',len(blobs),sha(cm/'N1Tables.inl'))
if __name__=='__main__':export()
