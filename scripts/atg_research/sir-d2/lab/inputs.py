from base import *
def init():
 for name in ['m30.h','data.h','q1_data.h','syntax.csv','review.csv','E10Models.inl','E10Probability.h','N4_final_Wide','N5_final_Free','Q06_final_Positive','Q14_final_Positive','Q06_final_Fine','Q14_final_Balance','family.h','r1.txt','Contexts.h','CommonDef.h']:
  f=cp(u/'meta'/name)
  hx=next((r['sha256']for r in at(u,'files')if r['file']==name),None)
  assert hx==sha(f) or name=='r1.txt'
 cp(l/'tables/inventory.csv','n1.csv');cp(nj/'tables/addresses.csv','n45.csv');cp(q/'tables/dictionary.csv','q.csv')
 cp(z/'lab/ZeroLayout.inc')
 assert sha(meta/'E10Models.inl')==sha(q/'HHI/source/Lib/CommonLib/E10Models.inl')
 save('sources',[dict(name=a.name,digest=sha(a),bytes=a.stat().st_size)for a in sorted(meta.iterdir())if a.suffix in ['.h','.inc','.inl','.csv']or a.name=='r1.txt'or '_final_'in a.name])
def plan():
 prior=idx(at(g,'bvi'),'case');wire=idx(q2('wire'),'case')
 tests=idx(at(u,'availability'),'case')
 zhold=by(at(z,'addresses_bvi3'),lambda r:r['case']);packed=idx(at(z,'collect_bvi3'),'case')
 ctc=idx(q2('proof'),'case')
 old=native=idx([r for r in nj3('test')+nj3('later')+nj3('bvi') if r['part']=='0'],'case','family')
 fit=[];held=[];receipt=[];done=[];add=[]
 B=q2('inputs');U=q2('cases')
 assert len(B)==137 and len(U)==64
 assert not {r['seq']for r in B}&{r['seq']for r in U}
 assert not {r['source']for r in B}&{r['source']for r in U}
 for i,case in enumerate(B+U):
  bvi=i<len(B);k=case['case'];paths0=[];cert=dict(case=k,corpus='BVI'if bvi else 'CTC',source=case['source'])
  def check(name,f,h):
   assert f.is_file() and sha(f)==h,(name,f,h)
   paths0.append(str(f));cert[name]=h
  if bvi:
   assert case['source']==packed[k,]['stream']==prior[k,]['source']
   check('n1',l/'work'/k/'n1.dat',prior[k,]['data'])
  else:
   stage=case['window']
   n1=(nj/'raw' if stage=='later'else l/'work')/k/'n1.dat'
   bank=(nj/'raw' if stage=='later'else p/('e10-r1-split'if stage=='main'else'e10-r1-splitflag')/'work')/k/'banks.dat'
   check('n1',n1,ctc[k,]['N1'])
  for j in range(2,7):
   r=old[k,str(j)];assert r['stream']==case['source']
   check('f'+str(j),nj/'raw'/k/f'g{j}.dat',r['sha'])
  for j in ('2','3'):
   check('q'+j,q/'wire'/k/('g'+j+'.dat'),wire[k,]['h'+j]if bvi else ctc[k,]['q06'if j=='2'else 'q14'])
  if bvi:
   dr=z/'packed/3'/k
   h=hashlib.sha256();paths0.append(str(dr))
   for r in zhold[k]:
    fn=dr/(r['first']+'.dat');digest=sha(fn)
    h.update(bytes.fromhex(digest))
    if int(r['first']) in (156,193,229,244,259,274,302,350):
     add.append(dict(case=k,start=r['first'],n=r['events'],kept=r['kept'],sha=digest))
   assert h.hexdigest()==packed[k,]['samples'],k
   cert.update(cmt=packed[k,]['cmt'],packed=h.hexdigest(),bank='')
   fit.append(' '.join([k,*paths0])+'\n')
  else:
   check('bank',bank,ctc[k,]['banks'])
   if tests[k,]['full']=='1':check('cmt',ma/'traces/3'/(k+'.cmt'),tests[k,]['sha256'])
   else:paths0.append('-');cert['cmt']=''
   cert['packed']=''
   held.append(' '.join([k,*paths0])+'\n')
  receipt.append(cert)
  if (i+1)%20==0:print(i+1,flush=True)
 save('inputs',receipt);save('cases',U);save('availability',list(tests.values()))
 save('bvi',[{k:c[k]for k in ['case','role','seq','cfg','qp','frames','source']}for c in B]);save('other_inputs',add)
 write(work/'train.list',''.join(fit));write(work/'valid.list',''.join(held))
if __name__=='__main__':init();plan()
