from thirtyfour import *
import asset34,build34,check34,clock34,contrast34,cost34,create34,curves34,gap34,hold34,leave34,lock34,orbitpack34,out34,panel34,paper34,project34,rank34,review34,sample34,screen34,share34,solve34,speed34,verify_local34
def verify(full=True):
 assert lock34.lock(True)=='137dc5604b80ad3e9ea11fecd23006ace1ec58c6cb94bafe4819a580c6b2d18c'
 check34.test('select',True);check34.test('check',True)
 panel34.testpanel(True);clock34.six(True);speed34.measure(True);speed34.report34(False)
 gap34.gap34(False);share34.readout(False);hold34.emit(False);review34.hold34(False);cost34.stats(False);create34.gen(False);rank34.rank34(False)
 if full:
  project34.project34(False);solve34.run(False);contrast34.contrast(False);screen34.solve34(False)
 for part in ['train','select']:
  record={r['i']:r for r in tab34('use_'+part)}
  for r in tab34('coordinate_'+part):
   assert all(record[r['i']][k]==r[k]for k in ('teacher','slim','bits'))
   assert co[r['i']]['part']==part
  for r in tab34('gap_'+part):
   assert record[r['i']]['teacher']==r['teacherDigest']and record[r['i']]['slim']==r['slimDigest']
 for w in tab34('repeat'):
  assert w['digest']==w['second']==sha(work34/f"R{w['mode']}p{w['phase']}.f32")
 assert len(tab34('repeat'))==6
 assert all(n in tab30('ctc')for n in tab34('historical'))
 base={(z['cfg'],z['seq'],z['label'],z['ref']):z for z in tab30('bd')}
 for u in tab34('bd'):
  ix=(u['cfg'],u['seq'],u['label'],u['ref'])
  if ix in base:assert all(u[k]==base[ix][k]for k in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct'))
 assert sum(int(x['wins'])for x in tab34('matched_qp')if x['label']=='Radius34'and x['ref']=='Slim30')==35
 assert len([r for r in tab34('bd')if r['label']=='Radius34'and r['ref']=='Slim30'and float(r['bd_611_pct'])<0])==11
 sample34.example(False,True);asset34.resource34();verify_local34.verify_local();leave34.compute()
 paper34.paper(False)
 print('Finished local validation',full,flush=True)
if __name__=='__main__':verify('light'not in sys.argv)
