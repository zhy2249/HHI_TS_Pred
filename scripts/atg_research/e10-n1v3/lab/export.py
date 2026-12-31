from params import *
def archive(f,m,j):
 return rd(models/f'{f}{m}_{j}.json')
def bank(i,j):
 m=mask(i);z='h'
 if i>32:
  l,a=[archive(v,m,j)for v in ('l','d')]
  # Among the two fixed designs choose the smaller if losses are within 1%.
  best=max(l['gain'],a['gain'])
  z=min([s for s,t in [('l',l),('d',a)]if t['gain']>=best*.99], key=lambda s:(archive(s,m,j)['n'],-archive(s,m,j)['gain']))
 return z,archive(z,m,j)
def export():
 nodes=[];look=[];heads=[];rootpos=[];audit=[];arms=[];all0=[];compare=[]
 def arr(v):return '{'+','.join(map(str,v))+'}'
 bill=[];seen={};used={}
 for i in range(1,65):
  m=mask(i)
  spec=dict(mode=i,variant='H' if i<=32 else 'L',mask=m,method=prof(i),branch=name(m),sps=hex(uid(i)))
  fields=set();deployed=0;depth=0
  for j in range(4):
   z,q=bank(i,j);activekeys=set()
   assert q['mask']==m and q['axis']==j
   f=models/f'{z}{m}_{j}.json'
   num0=q['n'];trees=(z=='h');count=0
   if trees:
    start=len(rootpos)
    for t in q['forest']:
     rootpos.append(len(nodes))
     def check(k):
      feat,th,n=t[k]
      if feat<0:
       assert n==0 and -32768<=th<32768;return k+1
      assert 0<n<=65535 and 0<=th<=254 and check(k+1)==k+n
      return check(k+n)
     assert check(0)==len(t)
     for feat,cut,n in t:
      if feat<0:nodes.append((255,0,cut+32768))
      else:
       activekeys.add(feat);nodes.append((feat,cut,n))
     count+=len(t)
    assert len(rootpos)==start+num0
    amt=4*(count+num0);height=q['depth']
   else:
    start=len(look)
    for t in q['rules']:
     feat,th,w=[t[n]for n in ['fields','thresholds','weights']]
     assert len(feat)==len(th)==6 and len(w)==64 and min(w)>=-127 and max(w)<=127
     activekeys.update(feat)
     look.append('{'+arr(feat)+','+arr(th)+','+arr(w)+'}')
    assert start+num0==len(look)
    amt=76*num0;height=1 if num0 else 0
    compare.append(dict(mode=i,method=prof(i),axis=j,selected=z,**{k+suffix:archive(k,m,j)[key]for k in ('l','d')for suffix,key in [('_n','n'),('_dev','gain'),('_best','best')]}))
   assert activekeys.issubset(col(m,j))
   deployed+=amt+8;depth=max(height,depth)
   heads.append((start,num0))
   fields.update(activekeys)
   train=archive('h',m,j)
   audit.append(dict(**spec,axis=j,head=axes[j],budget=z,fit=train['fit'],validation=train['dev'],dev=q['gain'],units=num0,nodes=count,depth=height,layout=amt+8,features=len(activekeys),fields=' '.join(map(str,sorted(activekeys))),model=f.name,digest=sha(f)))
  a=audit[-4:];arms.append(dict(**spec,n=sum(v['units']for v in a),max_units=max(v['units']for v in a),height=depth,fields=len(fields),fixed_B=deployed+388,spatial=int(bool(needs(m)&1)),path=int(bool(m&2)),grid=int(bool(needs(m)&4)),pixels_motion=int(bool(needs(m)&8)),joint=int(bool(m&16))))
 def matrix(label,data,per):
  lines=[label+' = {']
  for x in range(0,len(data),per):lines.append(' '+','.join(data[x:x+per])+',')
  return '\n'.join(lines)+'\n};\n'
 text='// Frozen N1-V3. Score scale 1/256 (forest) or 1/32 (LUT) log2 odds.\n'
 text+=matrix('constexpr Head bank[]',list(map(arr,heads)),8)
 text+=matrix('constexpr uint32_t roots[]',list(map(str,rootpos)),16)
 text+=matrix('constexpr Split nodes[]',[str(a+(b<<8)+(d<<16))+'u' for a,b,d in nodes],12)
 text+=matrix('constexpr Lut tables[]',look,1)
 put(cm/'N1Models.inl',text)
 for k,r in [('catalog_models',arms),('banks',audit),('candidates',compare)]:write(tables/(k+'.csv'),r)
 put(meta/'frozen.json',dict(bank=sha(cm/'N1Models.inl'),model={f.name:sha(f) for f in sorted(models.glob('*.json'))},learner={k:sha(lab/k)for k in ('train.py','low.py','dense.py','lut.cpp','lut_dense.cpp')},samples=sha(tables/'samples.csv')))
 log('done',len(rootpos),len(nodes),len(look),sha(cm/'N1Models.inl'))
if __name__=='__main__':export()
