from thirtyfive import *
import assay35,emit35,pack35,result35,stream35,grad35,law35,basis35,chain35,calls35
import build35,check35,held35,speed35,flat35,final35,lock35,writer35,generate35
import panel35,clock35,back35,audit35,limits35,units35,both35,local35
def verify():
 assert lock35.lock(True)=='1ae5beec67a2caf802ade6e804d7d04ef1d93fd1e28691a940cf31294d3df5e8'
 assert all(v['digest']==v['second']==sha(work35/f"P{v['mode']}p{v['phase']}.f32")for v in tab35('repeat'))
 assert len(tab35('repeat'))==2
 assert len(tab35('incidence'))==1204 and sum(int(r['total'])for r in tab35('allocation'))==82027481
 assay35.assay(False);emit35.emit(False);pack35.emit(False);pack35.pack(False);result35.report35(False)
 stream35.emit(False);grad35.report(False);law35.compare(False);basis35.more(False);basis35.tot(False);chain35.check(False)
 calls35.stats();limits35.bound35();build35.generate(False);writer35.emit(False);generate35.scripts(False)
 check35.test('select',True);held35.check(True);final35.approve(False)
 speed35.measure(True);speed35.report35(False);flat35.measure(True);flat35.report35(False);units35.pilot(False)
 panel35.testpanel(True);clock35.six(True);back35.six(True)
 units35.modelinfo(False);audit35.audit35(False);both35.compare(False);local35.check()
 assert (r35/'logs/integer').read_text().strip()==f'{14323*6145} {24577*61}'
 assert tab35('final_negative')==tab35('negative')
 d={(r['label'],r['ref'],r['cfg'],r['seq']):r for r in tab34('bd')}
 for r in tab35('bd'):
  k=r['label'],r['ref'],r['cfg'],r['seq']
  if k in d:assert all(r[c]==d[k][c]for c in ('bd_y_pct','bd_u_pct','bd_v_pct','bd_611_pct'))
 for r in tab35('native_check'):
  if r['label']in ['Pool35','Line35','End35']:assert r['program']==sha(final35.reader(r['label']))
 assert len(tab35('component'))==20 and len(tab35('timing'))+len(tab35('reversed'))==504
 import paper35
 paper35.paper(False)
 print('verified training trajectory, all controls, integer bounds, native identities, two timing campaigns and report')
if __name__=='__main__':verify()
