from thirtyfive import *
def scripts(save=True):
 def keep(f,s):
  if save:put(lab35/f,s)
  assert (lab35/f).read_text()==s
 t=(lab34/'panel34.py').read_text()
 i=t.index('def emit(');j=t.index('def manifest(',i)
 t=t[:i]+'''def emit(save=False):
 from writer35 import emit as writer
 writer(False)
 if save:build34('panel34',['-w'])
'''+t[j:]
 t=t.replace('check34','check35').replace('lock34','lock35').replace('pub34','pub35').replace('matrix34','matrix35').replace('work34','work35').replace('lab34','lab35').replace('panel34','panel35').replace('build34','build35').replace('account34','account35').replace('out34','out35').replace('tab34','tab35').replace('save34','save35').replace('Slim30','Radius34').replace('SIR-D6-34','SIR-D6-35')
 t=t.replace('from build33 import app as slimexe','from build34 import exe as oldapp\nfrom final35 import reader')
 t=t.replace("slimexe('Radius34','Small')","oldapp('Radius34')").replace("bins.update({k:exe(k)","bins.update({k:reader(k)")
 t=t.replace("tab33('source')","tab34('ctc')").replace("tb33/'source.csv'","tb34/'ctc.csv'")
 i=t.index('previous={');j=t.index('def zone(',i)
 t=t[:i]+"""previous={(r['cid'],r['label']):dict(**r,app=r['decoder'])for r in tab34('ctc')if r['label']=='Radius34'}
"""+t[j:]
 t=t.replace('return file0(x,k)if k in originals else','return work34/"ctc"/x["cid"].zfill(3)/"Radius34.bin" if k=="Radius34"else file0(x,k)if k in originals else')
 t=t.replace(" if label in originals:return verifylog(lg,truth,label)",''' if label=='Radius34':
  from panel34 import checklog as prior
  return prior(lg,truth,label)
 if label in originals:return verifylog(lg,truth,label)''')
 t=t.replace("assert verify=='137dc5604b80ad3e9ea11fecd23006ace1ec58c6cb94bafe4819a580c6b2d18c'","assert verify==sha(pub35/'frozen.json')")
 keep('panel35.py',t)
 keep('clock35.py',(lab34/'clock34.py').read_text().replace('panel34','panel35').replace('save34','save35').replace('tab34','tab35'))
 t=(lab34/'curves34.py').read_text()
 t=t.replace('out34','out35').replace('read34','read35').replace('send34','send35')
 t=t.replace('Slim30','Radius34').replace('Refit34','Pool35').replace('Offset34','Line35').replace("'Pool35','Radius34','Line35'","'Pool35','End35','Line35'")
 t=t.replace("def project(q,ref,rate):","ids.append('Slim30')\npairs+= [('Line35','End35'),('Slim30','Current')]+[(n,'Slim30')for n in ('Radius34','Pool35','End35','Line35')]\ndef project(q,ref,rate):").replace("len(rows)==352","len(rows)==396")
 t=t.replace("for n in ids[6:] for r in","for n in ids[5:] for r in").replace("('Pool35','A4','Joint27')]","('Pool35','A4','Joint27') if n!=r]")
 keep('curves35.py',t)
 t=(lab34/'time34.py').read_text().replace('out34','out35').replace('read34','read35').replace('send34','send35')
 t=t.replace("vsSlim","vsRadius").replace("vsRefit","vsPool").replace('Slim30','Radius34').replace('Refit34','Pool35')
 t=t.replace("rom=22235 if n=='567'else 26540","rom=22235 if n=='567'else 26540 if n=='Radius34'else int(next(x['fixed']for x in read35('cards')if x['label']==n))")
 keep('time35.py',t)
 t=(lab34/'leave34.py').read_text().replace("out34","out35").replace("read34","read35").replace("send34","send35").replace('Slim30','Radius34').replace('Refit34','Pool35')
 t=t.replace("for cfg in ['LB','RA']:", "for cfg in ['LB','RA']:").replace("else ['Radius34','Pool35'])", "else ['Radius34','Pool35']+(['End35'] if n=='Line35'else []))")
 keep('leave35.py',t)
if __name__=='__main__':scripts()
