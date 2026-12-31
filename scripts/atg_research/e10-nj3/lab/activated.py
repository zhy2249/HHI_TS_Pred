from play import *
def audit():
 pieces=[];pairs=[];summary=[]
 for g in priority:
  z=key(g,'S');m=int(tab[z,]['route'].split()[atom0[g]])
  rec=next(q for q in get('banks')if int(q['bank'])==m);f,cap,bits,v=model(rec['file'])
  for cfg in ['LB','RA']:
   q0=np.zeros((len(v),ntag[g],64),np.int64);reads=0
   for k,r in tests.items():
    if r['window']!='main' or r['cfg']!=cfg:continue
    x=np.memmap(raw(k)/f'g{g}.dat',dtype=np.uint8,mode='r').reshape(-1,width[g]+8)
    hits=x[:,6].astype('i')*64;inter=(x[:,7]&1)!=0;long=(x[:,7]&2)==0
    for j,line in enumerate(v):
     ix=hits+x[:,8+line[0]]
     if inv[g][line[0]]['gate']=='A':ix=ix[inter if j<cap else inter&long]
     elif j>=cap:ix=ix[long]
     a=np.bincount(ix,minlength=64*ntag[g]).reshape(-1,64)
     for t in range(ntag[g]):
      if line[1+t]:
       q0[j,t]+=a[t];reads+=int(a[t].sum())
    del x
   ref=next(t for t in get('activity')if t['scope']=='main'and t['cfg']==cfg and t['name']==z)
   assert int(ref['loads'])==reads
   for j,line in enumerate(v):
    coeff=np.array(line[1:1+ntag[g]],dtype=int)[:,None]
    hit=(q0[j]>0)&(np.array(line[7:])!=line[6])
    any0=hit.any(axis=0);two=hit.sum(axis=0)>1
    opp=(((coeff<0)&hit).any(axis=0)&((coeff>0)&hit).any(axis=0))
    fields=dict(trial=z,cfg=cfg,order=j,field=inv[g][line[0]]['name'])
    pieces.append(dict(**fields,live=int(any0.sum()),shared=int(two.sum()),opposite=int(opp.sum()),shared_access=int(q0[j,:,two].sum()),opposite_access=int(q0[j,:,opp].sum()),reads=int(q0[j].sum())))
    for a,b in itertools.combinations(range(ntag[g]),2):
     ab=hit[a]&hit[b]
     pairs.append(dict(**fields,task1=a+1,task2=b+1,same_cell=int(ab.sum()),min_count=int(np.minimum(q0[j,a],q0[j,b])[ab].sum()),opposite=int(line[a+1]*line[b+1]<0)))
   sub=pieces[-len(v):];summary.append(dict(trial=z,cfg=cfg,tables=len(v),**{n:sum(q[n]for q in sub)for n in ['live','shared','opposite','shared_access','opposite_access','reads']}))
   log(z,cfg,*list(summary[-1].values())[3:])
 write(tables/'cells.csv',pieces);write(tables/'overlap.csv',pairs);write(tables/'reach.csv',summary)
if __name__=='__main__':audit()
