from data import *
def build():
 for old in [0,1]:
  name='a4time' if old else 's16time'
  args=['g++','-std=c++17','-O3','-march=native','-DNDEBUG','-I'+str(d5/'speed/build')]
  if old:args+=['-DORIGINAL','-DWIDTH=48','-ffast-math']
  args+=[lab/'measure.cpp']
  if old:args.append(d5/'speed/build/predict.o')
  args+=['-o',work/name]
  subprocess.run(args,check=True)
def go():
 build();rows=[];meta={int(a['i']):a for a in load('cohort')}
 refs={(int(x['i']),tag):x for tag in ('four','shift') for x in load('packed_'+tag)}
 stamps={}
 for i in (31,35,61,65,85,88,117,120):
  r=meta[i];assert r['part']=='select'
  for j,o in enumerate([['A4','four','shift'],['shift','A4','four'],['four','shift','A4']]):
   for tag in o:
    app=work/('a4time'if tag=='A4'else's16time')
    params=['taskset','-c','4',app,tag,('bvi/%03d/sample.rich'%i) if tag=='A4'else str(i)]
    v=subprocess.run(params,check=True,capture_output=True,text=True,cwd=d5 if tag=='A4'else root)
    n,digest,ns=v.stdout.split();assert int(n)==int(r['regular'])+int(r['ep'])
    if tag!='A4':assert refs[i,tag]['rows']==digest
    assert stamps.setdefault((i,tag),digest)==digest
    rows.append(dict(i=i,seq=r['seq'],cfg=r['cfg'],qp=r['qp'],label=tag,round=j,position=o.index(tag),n=n,hash=digest,ns=int(ns),unit=float(ns)/int(n),app=sha(app)))
  save('local_clock',rows)
  print(i,[round(median(a['unit'] for a in rows if a['label']==k and a['i']==i),2) for k in ['A4','four','shift']],flush=True)
if __name__=='__main__':go()
