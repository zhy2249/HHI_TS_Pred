from out34 import *
from sample34 import example
from curves34 import recalc
from time34 import report
def verify_local():
 f=pub34/'frozen.json'
 assert sha(f)=='137dc5604b80ad3e9ea11fecd23006ace1ec58c6cb94bafe4819a580c6b2d18c'
 data=json.loads(f.read_text());panel=json.loads((pub34/'matrix34.json').read_text())
 assert panel['plan']==sha(f) and panel['src']==sha(root/'path34/lab/panel34.cpp') and panel['order']==labels
 for k,h in data['files'].items():
  if Path(k).suffix not in ('','.o'):assert sha(root/k)==h,k
 for r in data['candidates']:
  n=r['label']
  assert sha(wk34/(n+'.bin'))==r['packed']
  assert sha(wk34/(r['key']+'.bin'))==r['raw']
  assert panel['apps'][n]==data['files'][f'path34/work/{n}/Read{n}']
  assert int(r['size'])+14134==int(r['fixed'])==26540 and int(r['live'])+1104==int(r['all'])==1744
 ctc=read34('ctc')
 assert len(ctc)==264 and len({(v['cid'],v['label'])for v in ctc})==264
 assert sum(int(r['checked'])for r in ctc if r['label']in labels[3:])==4272
 for r in ctc:
  assert r['decoder']==panel['apps'][r['label']]
  assert r['frames']==r['checked']and len(r['stream'])==len(r['log'])==64
  assert r['header'] in (['0']if r['label']=='Current'else['24','48'])
 for part,count in [('select',588),('check',2496)]:
  rows=read34('native_'+part)
  assert sum(int(r['checked'])for r in rows)==count
  for r in rows:
   if r['label']in labels[3:]:assert r['program']==panel['apps'][r['label']]
  account34(part)
 assert len(read34('negative'))==18 and all(r['frames']=='0'and r['code']!='0' for r in read34('negative'))
 assert len(read34('orbit'))==475 and len(read34('int'))==325
 assert len(read34('share'))==1125 and len(read34('hold'))==2825
 groups=[set(r['seq']for r in read34('split')if r['part']==n)for n in ['train','select','check']]
 assert [len(z)for z in groups]==[19,4,6] and len(set.union(*groups))==29
 assert all(not any(s.startswith(v['seq']+'_')for s in set.union(*groups))for v in ctc)
 example();clock34();recalc();report()
 gap=read34('gap');assert all(abs(float(v['gap'])-(float(v['joint'])-float(v['slim'])))<1e-9 for v in gap)
 assert len(read34('bd'))==220 and len(read34('qp'))==880
 print('Verified model layout, identity, 43 BVI streams, 44 CTC cases, 220 direct curves, 880 QP contributions, 6-point timing and BVI costs.')
if __name__=='__main__':verify_local()
