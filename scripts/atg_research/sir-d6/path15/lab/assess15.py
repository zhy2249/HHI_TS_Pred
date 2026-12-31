from fifteen import *
def assess(s,log=True):
 a=tab15(s);prior={(x['i'],x['label']):x for x in tab13('verified_select')};q=tab15('first')
 m={(t['i'],t['parent']):t for t in q if t['mode']=='orig'}
 for (i,p0),v in m.items():
  assert v['digest']==prior[(i,p0)]['digest']and abs(float(v['bits'])-float(prior[i,p0]['cost']))<1.e-5
 rows=[]
 for v in a:
  p0=v['parent'];i=v['i'];r=co[i];t=m[i,p0];q=m[i,'PrismS']
  assert r['part']=='select'and t['n']==v['n']
  diff=lambda key:100*(float(v[key])-float(t[key]))/int(r['bits'])
  loss,ep,initial=[diff(k)for k in ('bits','ep','first')]
  rows.append(dict(i=i,parent=p0,mode=v['mode'],cfg=r['cfg'],seq=r['seq'],qp=r['qp'],loss=loss,ep=ep,reg=loss-ep,first=initial,rest=loss-initial,vsS=100*(float(v['bits'])-float(q['bits']))/int(r['bits'])))
 f='loss ep reg first rest vsS'.split();names=['parent','mode']
 out=report(rows,f,names);clips=report(rows,f,names+['seq'])
 for v in out:
  g=[r['loss']for r in clips if all(v[k]==r[k]for k in names+['cfg'])]
  assert len(g)==4;v.update(low=min(g),high=max(g))
 if log:
  save15(s+'_avg',out);save15(s+'_clips',clips);save15(s+'_points',rows)
  for (p,k),v in by(out,lambda r:(r['parent'],r['mode'])).items():
   print(p,k,*[round(r['loss'],6)for r in v],*[round(r['vsS'],6)for r in v])
 return out
if __name__=='__main__':assess(sys.argv[1])
