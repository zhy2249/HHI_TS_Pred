from sixteen import *
def evaluate(tag,save=True):
 source={z['i']:z for z in tab16('gradient')if z['model']=='ref'}
 known={z['i']:z for z in tab16('metric_select')}
 assert set(source)==set(known)and len(known)==25
 for i,z in source.items():
  k=known[i];assert z['changed']=='0'and z['digest']==k['digest']and abs(float(z['base'])-float(k['base']))<1e-6
 out=[]
 for z in tab16(tag):
  i=z['i'];ref=source[i];q=co[i]
  assert q['part']=='select'and q['regular']==z['n']
  diff=lambda k:100*(float(ref[k])-float(z[k]))/int(q['bits'])
  out.append(dict(i=i,cfg=q['cfg'],seq=q['seq'],qp=q['qp'],key=z['model'],gain=diff('bits'),base=diff('base'),ep=diff('ep'),changed=100*int(z['changed'])/int(z['n'])))
 score=report(out,['gain','base','ep','changed'],['key'])
 clips=report(out,['gain','base','ep','changed'],['key','seq'])
 for v in score:
  q=[z['gain']for z in clips if z['key']==v['key']and z['cfg']==v['cfg']]
  v.update(worst=min(q),best=max(q),wins=sum(x>0 for x in q))
 if save:
  save16(tag+'_score',score);save16(tag+'_clips',clips);save16(tag+'_points',out)
  for k,rows in by(score,lambda z:z['key']).items():print(k,*[round(r[t],5)for t in ['gain','base','worst']for r in rows])
 return score
if __name__=='__main__':evaluate(sys.argv[1])
