from out35 import *
def audit35(save=False):
 labels0=labels[2:];expected={(u['cid'],u['label']):u for u in read35('ctc')}
 if save:
  dest=wk35/'audit'
  keys=['cid','inter','group','events','same0','same1','same2',*labels0,*['order'+k for k in labels0]]
  out=[]
  for cid in [v['cid']for v in read35('ctc')if v['label']==labels0[0]]:
   for row in csv.reader((dest/(cid.zfill(3)+'.row')).open()):
    assert row[0]==cid and len(row)==len(keys)
    out.append(dict(zip(keys,row)))
  send35('audit',out,True)
 data=read35('audit');assert len(data)==44*14
 each=[];groups=[]
 for cid,raw in by(data,lambda a:a['cid']).items():
  b=expected[cid,'Current'];q=int(b['ref_bits'])
  ep=int(expected[cid,'Current']['events'])-sum(int(z['events'])for z in raw)
  assert ep>0
  for n in labels0:
   r=expected[cid,n]
   assert all(v['order'+n]==r['order']for v in raw)
   assert abs(sum(float(z[n])for z in raw)+ep-float(r['nominal']))<.005
  for label,part in [('all',raw),('intra',[z for z in raw if z['inter']=='0']),('inter',[z for z in raw if z['inter']=='1'])]+[(k,[z for z in raw if z['group']==str(j)])for j,k in enumerate(['split','sig','gt1','gt2','gt3','gt47','other'])]:
   n=sum(int(z['events'])for z in part)
   def improve(i,j):return sum(float(z[labels0[i]])-float(z[labels0[j]])for z in part)*100/q
   each.append(dict(cid=cid,cfg=b['cfg'],seq=b['seq'],qp=b['qp'],part=label,count=n,pool=improve(0,1),end=improve(1,2),line=improve(2,3),total=improve(0,3),**{f'changed{t}':n-sum(int(z[f'same{t}'])for z in part)for t in range(3)}))
 for (c,k),rr in by(each,lambda z:(z['cfg'],z['part'])).items():
  groups.append(dict(cfg=c,part=k,events=sum(z['count']for z in rr),**{t:mean(z[t]for z in rr)for t in ['pool','end','line','total']},**{f'diff{t}':sum(z[f'changed{t}']for z in rr)for t in range(3)}))
 for k,v in [('component_points',each),('component',groups)]:send35(k,v,save)
 if save:
  for r in groups:print(r['cfg'],r['part'],*[round(r[k],6)for k in ['pool','end','line','total']])
if __name__=='__main__':audit35(True)
