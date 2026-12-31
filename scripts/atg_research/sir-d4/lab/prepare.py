from base import *
d3=p/'sir-d3'
def prepare():
 files=['m30.h','family.h','N4_final_Wide','N5_final_Free','Q06_final_Fine','Q06_final_Positive','Q14_final_Balance','Q14_final_Positive','q1_data.h','data.h','E10Probability.h','syntax.csv','review.csv','edges.txt']
 expected=idx(at(u,'files'),'file');sr=[]
 for name in files:
  f=cp(u/'meta'/name)
  if name!='edges.txt':assert sha(f)==expected[name,]['sha256']
  sr.append(dict(name=name,sha256=sha(f)))
 save('metadata',sr)
 for name in ['cases','baseline','d1']:save(name,at(d3,name))
 save('inputs',at(u,'inputs'))
 save('history',[{k:r[k]for k in ['case','task','n','raw_cost','parent_cost']}for r in at(u,'parts') if r['version']=='567'])
 cases=ctcs()
 listing=[]
 for r in get('inputs'):
  name=r['case'];q=cases[name]
  assert r['source']==q['source']
  loc=p/'e10-st2/traces'/name/'events.dat';nj0=nj/'raw'/name
  if q['window']=='hold' and (p/'e10-n1v5/hold'/name/'events.dat').is_file():loc=p/'e10-n1v5/hold'/name/'events.dat'
  bank=p/('e10-r1-split'if q['window']=='main'else'e10-r1-splitflag')/'work'/name/'banks.dat';one=l/'work'/name/'n1.dat'
  if q['window']=='later':bank=nj0/'banks.dat';loc=nj0/'events.dat';one=nj0/'n1.dat'
  paths=[loc,bank,one,nj0/'g4.dat',nj0/'g5.dat',p/'e10-q2/wire'/name/'g2.dat',p/'e10-q2/wire'/name/'g3.dat']
  for path,k in zip(paths,['events','banks','n1','n4','n5','q06','q14']):
   assert sha(path)==r[k],(name,k)
  listing.append(' '.join([name,q['frames'],q['ref_bits'],*map(str,paths)])+'\n')
  if len(listing)%16==0:print('verified',len(listing),flush=True)
 write(work/'list.txt',''.join(listing))
 os.sync()
 subprocess.run(['g++','-std=c++17','-O3','lab/samples.cpp','-o','work/samples'],check=True)
 subprocess.run(['work/samples'],check=True)
 check()
def check():
 hh=get('alignment')
 for label,ref,o0,u0 in [('group','baseline','bits','base'),('role','history','parent_cost','raw_cost')]:
  out=by(hh,lambda r:(r['case'],r[label]));z=[]
  for r in get(ref):
   s=out[r['case'],r['task'if label=='role'else label]]
   assert sum(int(y['n'])for y in s)==int(r['n'])
   z.extend([abs(sum(float(y[k])for y in s)-float(r[t]))for k,t in [('base',u0),('old',o0)]])
  assert max(z)<1e-6;print(label,max(z))
 arr=[dict(case=case,records=(work/(case+'.obs')).stat().st_size//16,sha=sha(work/(case+'.obs')))for case in ctcs()]
 assert sum(r['records']for r in arr)==66630792
 save('checked',arr)
 os.sync()
if __name__=='__main__':prepare()
