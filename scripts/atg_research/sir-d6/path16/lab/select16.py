from sixteen import *
def analyze():
 r=tab16('raw');assert len(r)==25*17*10
 known={(x['i'],x['label']):x for x in tab15('verified_select')}
 rows=[];fees=[]
 for (i,name,f,s),g in by(r,lambda x:(x['i'],x['name'],int(x['target']),int(x['operation']))).items():
  z=known[i,name];assert len(g)==10 and sum(int(x['events'])for x in g)==int(z['n'])
  if not s:assert all(x['digest']==z['digest']for x in g)
  v=co[i];assert v['part']=='select'
  b=100/int(v['bits']);d=dict(i=i,cfg=v['cfg'],seq=v['seq'],qp=v['qp'],model=name,target=f,op=s)
  def total(k,h):return sum(float(x[k])for x in h)
  def change(k,u,h):return b*(total(k,h)-total(u,h))
  q=[x for x in g if f<0 or int(x['family'])==f]
  assert abs(total('teacher',g)-float(z['cost']))<.0001
  loss=change('test','teacher',g);own=change('test','teacher',q)
  rows.append(dict(**d,net=change('origin','test',g),loss=loss,own=own,cross=loss-own,kl=b*total('kl',g),current=change('origin','base',q),rate=100*total('events',q)/int(z['n']),touch=100*total('changed',q)/int(z['n'])))
  for x in g:
   h=[x];fees.append(dict(**d,group=x['family'],loss=change('test','teacher',h),current=change('origin','base',h),full=change('origin','teacher',h),kl=b*total('kl',h)))
 stats=report(rows,'net loss own cross kl current rate touch'.split(),['model','target','op'])
 save16('scopes',stats);save16('scopes_points',rows);save16('prices',report(fees,['loss','current','full','kl'],['model','target','op','group']))
 for k,a in by(stats,lambda x:(x['model'],x['target'],x['op'])).items():
  print(*k,*[round(r[t],5)for t in ['loss','current','cross','touch']for r in a])
if __name__=='__main__':analyze()
