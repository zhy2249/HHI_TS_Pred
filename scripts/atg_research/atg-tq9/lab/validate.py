from base import *
def equal(a,b):return np.isclose(float(a),float(b),atol=2e-8,rtol=2e-7)
def validate():
 s=read(T/'summary.csv');w=read(T/'wide.csv');p=read(T/'points.csv')
 assert len(p)==32 and len(w)==26*8
 assert sum(int(r['tu'])for r in w if r['split']=='all')==401902
 assert sum(int(r['tu'])for r in p if r['scope']=='short')==22776
 assert sum(int(r['tu'])for r in p if r['scope']=='long')==118485
 for row in p:
  assert equal(float(row['dist'])+float(row['rate']),row['gain'])
  assert equal(float(row['first'])+float(row['rest']),row['gain'])
  assert equal(float(row['paid'])+int(row['flag'])*100/int(row['whole_bits']),row['gain'])
 for r in read(T/'effects.csv'):assert abs(float(r['end']))<1e-9 and equal(r['silent'],r['B'])
 assert equal(s[3]['gain'],.04241977673328544)
 assert equal(s[0]['gain'],.3079554585909798)
 for i,p in enumerate(read(T/'p8.csv')):
  q=next(v for v in read(T/'plans.csv')if int(v['i'])==i and v['gate']=='nonIBC' and v['K']=='8' and float(v['cap'])==8)
  assert equal(p['g'],q['gain'])and equal(float(p['D'])+float(p['R']),p['g'])and float(p['low'])<=float(p['g'])+1e-8<=float(p['high'])+2e-8
  y=read(T/'rivals.csv')[i]
  assert float(p['g'])<=float(y['best'])+1e-8
  assert equal(float(y['mustChangeL'])+float(y['sameL']),y['best'])
 m=read(T/'matched.csv');assert sum(int(t['entries'])for t in m if t['scope']=='all')==25481
 assert sum(int(t['mismatches'])for t in m if t['scope']=='all')==23396
 print('All identities OK. Checked 32 points, 401902 wide TUs, 25481 host entries.')
if __name__=='__main__':validate()
