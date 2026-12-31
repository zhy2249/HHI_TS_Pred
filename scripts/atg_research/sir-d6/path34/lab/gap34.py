from thirtyfour import *
def gap34(save=True):
 refs={a['i']:a for a in tab30('integer')if a['label']=='Slim30'}
 allout=[]
 for part in ('train','select'):
  rows=tab34('gap_'+part);a=by(rows,lambda u:u['i']);expected={u['i']:u for u in tab28('latent_'+part)}
  assert set(expected)==set(a)
  for i,rr in a.items():
   assert co[i]['part']==part and int(co[i]['regular'])+int(co[i]['ep'])==sum(int(r['n'])for r in rr)
   assert all(expected[i]['digest']==r['teacherDigest']for r in rr)
   if part=='select':assert all((r['slimBits'],r['slimDigest'])==(refs[i]['payload'],refs[i]['digest']) for r in rr)
  for cfg in ('LB','RA'):
   sel=[k for k in a if co[k]['cfg']==cfg]
   def row(key,y):
    m={i:[r for r in a[i]if y(int(r['role']),int(r['inter']))]for i in sel}
    def avg(t):return mean(mean(100*sum(float(r[t])for r in m[i])/int(co[i]['bits'])for i in seq)for seq in by(sel,lambda i:co[i]['seq']).values())
    c,s,j=map(avg,['current','slim','joint'])
    return dict(part=part,cfg=cfg,subset=str(key),n=sum(sum(int(r['n'])for r in s0)for s0 in m.values()),curr=c,slim=c-s,joint=c-j,gap=s-j,kl=avg('kl'),cov=avg('cov'))
   def one(k):return row(k,lambda r,i:r==k)
   own=[one(k)for k in sorted(set(int(z['role'])for z in rows))]
   extra=[row('all',lambda r,i:True),row('regular',lambda r,i:r<37),row('bypass',lambda r,i:r>=37),row('intra',lambda r,i:r<37 and i==0),row('inter',lambda r,i:r<37 and i==1),row('coef',lambda r,i:r==31 or 13<=r<=16),row('node',lambda r,i:r<37 and r!=31 and not 13<=r<=16)]
   allout+=extra+own
   if save:
    print(part,cfg,*(r['subset']+' '+str(round(r['gap'],4)) for r in extra))
    print('gap:kl',*('%s=%.4f:%.4f'%(r['subset'],r['gap'],r['kl'])for r in sorted(own,key=lambda z:-z['gap'])[:10]))
 if save:save34('gap',allout)
 assert tab34('gap')==[{k:str(v)for k,v in u.items()}for u in allout]
if __name__=='__main__':gap34()
