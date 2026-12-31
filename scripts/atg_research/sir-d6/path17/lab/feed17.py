from check17 import *
def feed(write=True):
 raw=tab17('feedback')
 prev={(t['num'],t['i']):t for t in tab17('check_17a')}
 ref={t['i']:t for t in tab16('trial')if t['model']=='Z4_71'and t['engine']=='384'}
 orig={t['i']:t for t in tab17('ablation')if t['id']=='0'}
 names=['arm','num','feedback','speed','gain']
 x=[]
 for r in raw:
  i=r['i'];q=co[i];assert q['part']=='select';base=ref[i]
  if r['gain']=='64'and r['feedback']=='0'and r['speed']=='11':
   a=prev[r['num'],i]; assert a['hash']==r['hash']and a['payload']==r['payload']
  rel=lambda k:100*(float(r[k])-float(orig[i][k]if k!='payload'else base[k]))/int(q['bits'])
  x.append(dict(i=i,seq=q['seq'],cfg=q['cfg'],qp=q['qp'],**{t:r[t]for t in names},loss=rel('cost'),byte=rel('payload'),first=rel('first'),later=rel('cost')-rel('first'),ep=rel('ep'),limit=int(r['limit'])))
 f=['loss','byte','first','later','ep','limit'];r=report(x,f,names);v=report(x,f,names+['seq'])
 for a in r:
  b=[u['byte']for u in v if a['arm']==u['arm']and a['cfg']==u['cfg']]
  a.update(best=min(b),worst=max(b),wins=sum(t<=0 for t in b))
 if write:
  save17('feed_avg',r);save17('feed_points',x);save17('feed_clips',v)
 for i,z in by(r,lambda r:r['arm']).items():print(*[z[0][k]for k in names],*[round(t[q],5)for q in ['byte','first','later']for t in z])
if __name__=='__main__':feed()
