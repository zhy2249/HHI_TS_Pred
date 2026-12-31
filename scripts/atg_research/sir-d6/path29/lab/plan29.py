from twentynine import *
def adapt(tag):
 src=(lab28/(tag+'28.py')).read_text()
 for k,r in [('twentyeight','twentynine'),('work28','work29'),('save28','save29'),('tab28','tab29'),('lab28','lab29'),('pub28','pub29'),('tb28','tb29'),('ctc28','ctc29'),('frozen28','frozen29'),('seal28','seal29'),('replay28','replay29'),('same28','bvi29'),('bvi28','bvi29'),('matrix28','matrix29')]:
  src=src.replace(k,r)
 return src
def prep():
 s=adapt('bvi').replace("for x in tab29('cards')}}","for x in tab29('cards')},0xd6f4:'Lite28'}").replace("values())[3:]","values())[3:-1]")
 s=s.replace("baseline={(r['i'],r['label']):r for r in tab24('review')}","baseline={(r['i'],r['label']):r for r in tab28('review')}")
 s=s.replace("tag in ('Current','567','Joint24')","tag in ('Current','567','Joint24','Lite28')").replace("  if dev and tag in cand:",'''  if dev and tag=='Lite28':
   x,=[r for r in tab28('pre2')if r['label']==tag and r['i']==i]
   assert x['stream']==dig and q['digest']==x['digest']
  if dev and tag in cand:''')
 s=s.replace("32 if dev","24 if dev")
 put(lab29/'bvi29.py',s)
def paper():
 s=adapt('ctc').replace('import ctc27 as base','import ctc28 as base').replace("old=tab27('ctc')","old=tab28('ctc')").replace('prev=sha(pub27/','prev=sha(pub28/').replace('matrix27.json','matrix28.json').replace("sha(tb27/","sha(tb28/")
 s=s.replace(" assert frozen29()=='d3dec770afd3185af5f5467295c1b55e61fbec6026f91662926260a52baefc31'"," assert frozen29()==sha(dist/'frozen.json')")
 s=s.replace('len(index)==1320 and len(frozen)==4','len(index)==1496 and len(frozen)==3').replace("tab29('pre2')","tab29('pre')").replace('labels[:-4]','labels[:-3]').replace("'Lite28'", "'Lite28'")
 s=s.replace('base.check_executables()','''assert sha(pub28/'matrix28.json')==json.loads((dist/'frozen.json').read_text())['parent']''')
 put(lab29/'ctc29.py',s.replace('SIR-D6-28-R2','SIR-D6-29-R1').replace('assert len(out)==4','assert len(out)==len(frozen)'))
 s=adapt('clock').replace("'Joint27',*frozen","'Joint27','Lite28',*frozen")
 put(lab29/'clock29.py',s.replace('len(rows)==1496','len(rows)==44*len(labels)'))
 s=adapt('time').replace("'Joint27']+","'Joint27','Lite28']+").replace("'Joint27':42116","'Joint27':42116,'Lite28':23156").replace("int(z['fixed'])","int(z['full'])")
 put(lab29/'time29.py',s.replace("vs567=ratio('567'),wall","vs567=ratio('567'),vsLite=ratio('Lite28'),wall").replace("'vs567','wall'","'vs567','vsLite','wall'"))
 s=adapt('rd').replace("'Line28','Lite28']","'Line28','Lite28','Lean29','Core29','Duo29']").replace('ids[30:', 'ids[34:').replace('ids[2:30]', 'ids[2:34]').replace('30)for y in ids[34:','34)for y in ids[34:')
 put(lab29/'rd29.py',s)
def initial():
 lookup={z['key']:z['name'] for z in tab29('cards')}
 save29('packed',[dict(i=r['i'],label=lookup[r['name']],digest=r['digest'],payload=r['payload'],cost=r['nominal'])for r in tab29('merge')if r['name']in lookup])
if __name__=='__main__':prep();initial();paper()
