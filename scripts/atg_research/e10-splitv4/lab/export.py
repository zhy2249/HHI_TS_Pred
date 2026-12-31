from scope import *
def pick(code,axis):
 b=base(code);m=mask(code);g=kind(code);k=trainid(b)
 if axis and b<2:return '',{},0
 if axis or g==6:f=f'v{stem(code)}_{axis}.json';return f,rd(models/f),8
 if g==5:f=f'h{k}_{m}.json';return f,rd(models/f),0
 f=f't{k}_{m}.json';q=rd(models/f)['variants'][str(g)]
 return f,q,q['precision']
def owner(i):
 if i<2:return 'B'
 for k,z in zip([26,48,68,108,128,160,192,224],'SPRVJFHA'):
  if i<k:return z
 raise ValueError
def arr(a):return '{'+','.join(map(str,a))+'}'
def check_width(row,prec):
 assert len(row['weights'])==64 and len(row['fields'])==len(row['thresholds'])==6
 assert 0<=min(row['fields'])<=max(row['fields'])<224
 assert 0<=min(row['thresholds'])<=max(row['thresholds'])<=255
 assert min(row['weights'])>=-(1<<(prec-1))and max(row['weights'])<(1<<(prec-1))
def export():
 records=[];audit=[];group=[];nodes=[];roots=[];ll=[];ss=[];dest=[(0,0,0,0,0)]*(641*4);cache={};addr={}
 for code in modes:
  b=base(code);k=trainid(b);m=mask(code)
  sig=dict(mode=code,variant=families[kind(code)],background=sets[b],mask=m,extra=name(m),method=prof(code),sps=hex(uid(code)))
  storage=0
  for axis in range(4):
   file,q,prec=pick(code,axis)
   if not file:continue
   hits=cc.Counter();n0=q['n'];key=file,kind(code)if not axis else 0;depth=1
   if prec:
    row=q['rules'];assert n0==len(row)
    target=ll if prec==8 else ss;start=len(target);e=cc.Counter()
    size=n0*(76 if prec==8 else 44)
    for r in sorted(row,key=lambda x:x.get('power',0)):
     check_width(r,prec)
     w=r['weights']
     power=r.get('power',0)
     assert 0<=power<=3 and (prec==4 or not power)
     e[power]+=1;hits.update(r['fields'])
     if prec==4:
      packed=[(w[i]&15)|((w[i+1]&15)<<4)for i in range(0,64,2)]
      assert [(((packed[j//2]>>(4*(j%2)))&15)^8)-8 for j in range(64)]==w
      w=packed
     if key not in cache:target.append('{'+arr(r['fields'])+','+arr(r['thresholds'])+','+arr(w)+'}')
    if key not in cache:cache[key]=start,n0,e[0],e[0]+e[1],e[0]+e[1]+e[2]
    if not axis:
     a0=[(r['fields'],r['thresholds'])for r in row]
     if kind(code)!=6:
      if (k,m) in addr:assert addr[k,m]==a0[:22]
      else:addr[k,m]=a0[:22]
   else:
    start=len(roots);size=4*n0;depth=q['depth'];e=cc.Counter()
    for tree in q['forest']:
     size+=len(tree)*4
     if key not in cache:roots.append(len(nodes))
     for j,(idx,th,step)in enumerate(tree):
      if idx<0:
       assert -32768<=th<32768 and not step
       val=((th+32768)<<16)+255
      else:
       assert 0<=idx<224 and 0<=th<=255 and 0<step<65536 and j+step<len(tree)
       hits[idx]+=1;val=(step<<16)+(th<<8)+idx
      if key not in cache:nodes.append(str(val)+'u')
    if key not in cache:cache[key]=start,n0,0,0,0
   assert set(hits).issubset(fields(k,0 if axis else m)),(file,axis,code)
   dest[code*4+axis]=cache[key];storage+=size+8
   groups=cc.Counter()
   for f,v in hits.items():groups[owner(f)]+=v
   audit.append(dict(**sig,axis=axis,model=file,digest=sha(models/file),precision=prec,units=n0,conditions=sum(hits.values()),fields=len(hits),depth=depth,layout_B=size+8,e1=e[0],e2=e[1],e4=e[2],e8=e[3],**{'uses_'+h:groups[h]for h in 'BSPRVJFHA'}))
  a=next(t for t in audit if t['mode']==code and not t['axis'])
  records.append(dict(**sig,split_only=int(b<2),precision=a['precision'],units=a['units'],fields=a['fields'],SF_weights_B=a['precision']*a['units']*8,SF_model_B=a['layout_B'],fixed_B=storage+388,tag_map=int(b in (1,2)),pixels=int(b in (1,2,3)),motion=int(b in (1,2,3)),history=int(bool(m&2)),edge=int(bool(m&1))))
 for b,m in jobs():
  q=rd(models/f't{b}_{m}.json')
  assert q['source']==sha(models/f'h{b}_{m}.json')
  h=rd(models/f'h{b}_{m}.json')
  group.append(dict(train_background=sets[b],extra=name(m),fit=h['fit'],dev=h['dev'],rounds=h['n'],best_gain=h['gain'],keys=q['kept'],**{families[int(k)]:t['dev']for k,t in q['variants'].items()}))
 def line(desc,a,n):
  return 'constexpr '+desc+'[]={\n'+'\n'.join(' '+','.join(a[i:i+n])+',' for i in range(0,len(a),n))+'\n};\n'
 text='// SplitFlag. Q8 and Q4 share the same 1/32 log2-odds unit.\n'
 text+=line('Head heads',list(map(arr,dest)),8)+line('T8 t8',ll,1)+line('T4 t4',ss,1)+line('uint32_t trees',list(map(str,roots)),16)+line('uint32_t forest',nodes,12)
 put(cm/'N1Models.inl',text)
 for k,a in [('models',records),('banks',audit),('selection',group)]:write(tables/(k+'.csv'),a)
 put(meta/'frozen.json',dict(bank=sha(cm/'N1Models.inl'),model={f.name:sha(f)for f in sorted(models.glob('*.json'))},learner={k:sha(lab/k)for k in ('scope.py','train.py','low.py','lut_dense.cpp','collect.py')},samples=sha(tables/'samples.csv')))
 log('frozen',len(audit),len(nodes),len(ll),len(ss))
if __name__=='__main__':export()
