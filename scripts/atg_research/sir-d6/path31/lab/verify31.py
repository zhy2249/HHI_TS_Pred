import csv,hashlib,statistics,math,json
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent.parent
def read(name):
 with (root/'tables'/(name+'.csv')).open()as f:return list(csv.DictReader(f))
def check():
 seen=set()
 pilot=json.loads((root/'release/pilot.json').read_text())
 for key,h in pilot['files'].items():
  options=[root/k/key for k in ('lab','work','tables')]
  f,=[f for f in options if f.is_file()];assert hashlib.sha256(f.read_bytes()).hexdigest()==h
 assert (root/'lab/review31.cpp').read_text()==(root/'lab/single31.cpp').read_text().replace('set=="train"||set=="select"','set=="check"&&plan=="small"')
 refs={q['label']:q for q in read('resources')}
 assert len(refs)==3 and len(read('negative'))==15 and all(int(t['rc'])!=0 and not int(t['decoded'])for t in read('negative'))
 count=0
 for part,num,frames in [('select',25,1761),('check',35,2496)]:
  samples=read(part+'_actual');index={(r['label'],r['i']):r for r in samples}
  assert len(samples)==len(index)==4*num
  assert sum(int(q['checked'])for q in samples)==frames
  clips=set(q['seq']for q in samples)
  assert not clips&seen and len(clips)==(4 if part=='select'else 6)
  seen.update(clips)
  summary={(r['label'],r['cfg']):r for r in read(part+'_fee_roll')}
  assert len(summary)==6
  records={(r['label'],r['i']):r for r in read(part+'_fee_points')}
  for card in read('cards'):
   name=card['name'];cfg=refs[name];assert cfg['params']=='0' and int(cfg['bytes'])==2*int(cfg['registers'])==int(card['bytes'])==int(cfg['object'])-4
   grid,trial=card['trial'],card['id']
   if part=='select':grid,trial=('plan','22')if name=='Tiny31'else('few','2'if name=='Pair31'else '29')
   values={q['i']:q for q in read(grid+'_'+part)if q['id']==trial}
   for regime in ('LB','RA'):
    v=summary[name,regime];cls=defaultdict(list);wins=0;tally=0
    for w in samples:
     if w['cfg']!=regime or w['label']!=name:continue
     i=w['i'];x=index['Current',i];n=int(x['bits'])
     assert w['ref']==x['bits']and w['identity']==card['code']and w['checked']==x['frames']==w['frames']and w['events']==x['events']
     assert w['reader']==cfg['program']and w['signal']in ('24','48')and len(w['log'])==64
     assert values[i]['digest']==w['digest']and values[i]['total']==w['payload']
     assert values[i]['base_digest']==x['digest']and values[i]['base']==x['payload']
     delta=n-int(w['bits']);assert delta==int(x['charge'])-int(w['charge'])
     fee=100*delta/n
     pts=records[name,i];assert abs(fee-float(pts['paid']))<1.e-10
     assert abs(fee-float(pts['payload'])+float(pts['signal'])+float(pts['wrap']))<1.e-10
     cls[w['seq']].append(fee);wins+=fee>0;tally+=1;count+=1
    assert wins==int(v['win'])and tally==int(v['n'])and len(cls)==int(v['clips'])
    assert abs(statistics.mean(statistics.mean(g)for g in cls.values())-float(v['paid']))<1.e-10
 assert count==180
 for e in read('example'):
  a={k:int(v)for k,v in e.items()};s=a['w0']+a['w1'];p=2*a['u']+1
  assert a['row']==a['u']+((p*(1024-p)*s+2**25)>>26)
  assert a['error']==1024*a['bin']-2*a['row']-1 and a['push']==(a['error']+2)>>2
  for j in '01':
   w=a['w'+j];assert a['next'+j]==max(-32768,min(32767,w+a['push']-((w+256)>>9)))
 intervals=read('pilot_time');assert len(intervals)==168
 rates=read('pilot_points')
 for row in rates:
  i=row['i'];q=row['label']
  def timing(tag):
   rs=[r for r in intervals if r['label']==tag and r['i']==i and int(r['cycle'])]
   assert sorted(int(z['order'])for z in rs)==list(range(6))and all(z['frames']==z['checked']for z in rs)
   return statistics.median(float(z['cpu'])for z in rs)
  assert abs(100*timing(q)/timing('Current')-float(row['time']))<1.e-8
 for u in read('pilot_roll'):
  z=[v for v in rates if v['label']==u['label']and u['cfg']in ('all',v['cfg'])]
  assert abs(float(u['time'])-statistics.mean(float(x['time'])for x in z))<1.e-8
 print('OK: 180 native candidate records, 4257 verified frames, 15 rejections, 168 pilot timing records')
if __name__=='__main__':check()
