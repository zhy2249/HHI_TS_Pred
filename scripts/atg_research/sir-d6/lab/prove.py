from data import *
from zipfile import ZipFile
def close(a,b,tol=1.e-7):
 assert abs(float(a)-float(b))<=tol,(a,b)
def check():
 freeze=json.loads((release/'freeze.json').read_text())
 for n,digest in freeze['provenance'].items():
  f=root/n
  if f.is_file():assert sha(f)==digest,n
  else:assert n in ('work/align','work/SideObserver')
 r=load('cohort');assert len(r)==len({w['source']for w in r})==len({w['i']for w in r})==137
 assert len({w['seq']for w in r})==29
 assert all(len(set(x['part']for x in v))==1 for v in by(r,lambda a:a['seq']).values())
 meta={a['i']:a for a in r};ok=[]
 for k in ['train','select','check']:
  aux=load('aux_'+k)
  assert len(aux)=={'train':77,'select':25,'check':35}[k] and len({z['i']for z in aux})==len(aux)
  for w in aux:
   a=meta[w['i']];assert w['part']==a['part']==k and w['source']==a['source'] and w['frames']==a['frames']
   assert w['rich']==a['rich']and w['reg_no_site']==w['ep_no_site']=='0'
   assert int(w['n'])==int(a['regular'])+int(a['ep'])
   ok.append(w)
 assert sum(int(w['n'])for w in ok)==222127432 and sum(int(w['frames'])for w in ok)==3110
 for k in ['select','check']:
  selected=load('transfer_points_'+k)
  assert {x['i']for x in selected}=={a['i']for a in r if a['part']==k}
  pack={'select':'packed','check':'held'}[k]
  t0={v['i']:v for v in selected}
  charges=by(load('contribution_'+k),lambda x:x['i'])
  for i,z in charges.items():
   assert len(z)==38 and len(set(r['role']for r in z))==38
   for target in ['main','static4','static3','fix','terms','own','other','memory']:
    close(sum(float(r[target])for r in z)*100/int(meta[i]['bits']),t0[i][target])
   close(float(t0[i]['main'])-float(t0[i]['own']),t0[i]['cross'])
  sums={(z['label'],z['i']):z for z in load('quant_points_'+k)}
  for label in ['four','shift']:
   size={'four':71544,'shift':118776}[label];assert (release/(label+'.d6')).stat().st_size==size
   records=load(pack+'_'+label);assert set(w['i']for w in records)==set(t0)
   for w in records:
    i=w['i'];q=sums[label,i]
    close(100*float(w['total'])/int(meta[i]['bits']),t0[i][label])
    assert int(w['record_bytes'])==size and w['count']==q['n']
    assert int(w['count'])==int(meta[i]['regular'])+int(meta[i]['ep'])
  for v in load('transfer_'+k):
   z=[w for w in selected if w['cfg']==v['cfg']]
   for col in ['baseline','main','static4','fix','cross','within','interaction','four','shift']:
    close(v[col],mean(mean(float(r[col])for r in l)for l in by(z,lambda w:w['seq']).values()))
   print(k,v['cfg'],*[round(float(v[q]),6)for q in ('four','shift','cross')])
 z=load('avx');assert len(z)==60 and sum(int(r['n'])for r in z)==121354896
 for tag in ['four','shift']:
  archived={r['i']:r for f in ('packed','held') for r in load(f+'_'+tag)}
  assert len(archived)==60 and all(r[tag]==archived[r['i']]['rows'] and r['starts']==meta[r['i']]['frames'] for r in z)
 for r in load('timings'):
  for kind in ['A4','four','shift']:
   z=[float(v['unit'])for v in load('local_clock')if v['i']==r['i']and v['label']==kind]
   assert len(z)==3;close(r[kind],median(z))
 print('PASS 137 old BVI streams, 3110 frames, 60 points of paired integer arithmetic. No BD-rate.')
if __name__=='__main__':check()
