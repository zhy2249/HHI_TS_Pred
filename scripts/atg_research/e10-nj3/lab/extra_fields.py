# A small, declared dictionary of cheap predicates on existing observations.
# No access to the output symbol or to any not-yet-decoded portion of the current syntax.
def extra(g):
 if g==4:
  # Use the task's own axis throughout a primary-prefix test; XY share the cell.
  z={'i':'(task==1?int(evidence.hy):int(evidence.hx))','j':'(task==1?int(evidence.hx):int(evidence.hy))',
   'end':'(task==1?int(evidence.my):int(evidence.mx))','side':'(task==1?h:w)','other':'(task==1?w:h)',
   'top':'(task==1?int(evidence.highest[0]):int(evidence.highest[1]))',
   'left':'(task==1?int(evidence.highest[1]):int(evidence.highest[0]))',
   'fill':'(task==1?int(evidence.fillL):int(evidence.fillA))','mask':'int(a.mask)','pred':'int(evidence.prediction)',
   'hist':'int(p.history&1)','n':'(int(evidence.mx)+int(evidence.my))','plane':'int(a.plane)',
   'sum':'(int(evidence.hx)+int(evidence.hy))','dist':'(end-i)','wide':'(side-other)','dp':'(int(raw)-int(p.last))'}
  source=[
  'dist<=1 dist<=3 i<=3 raw<=156 top<=2 mask<=9',
  'dist<=2 i<=1 side<=4 hist<=0 top<=4 plane<=1',
  'dist<=4 sum<=3 n<=9 left<=1 raw<=320 j<=1',
  'i<=2 i<=4 top<=3 fill<=8 wide<=0 pred<=5',
  'sum<=4 dist<=6 mask<=10 plane<=1 top<=1 raw<=96',
  'i<=0 i<=1 side<=3 fill<=7 raw<=384 hist<=0',
  'dist<=1 dist<=5 top<=3 left<=4 n<=12 dp<=0',
  'sum<=6 sum<=9 j<=2 wide<=-1 raw<=230 fill<=6',
  'i<=3 dist<=3 other<=4 plane<=1 n<=7 top<=5',
  'sum<=7 n<=14 raw<=184 dp<=-64 left<=2 pred<=10',
  'i<=5 j<=3 side<=4 top<=0 hist<=0 wide<=0',
  'dist<=7 top<=4 left<=3 raw<=400 mask<=12 n<=10',
  'sum<=5 n<=8 raw<=56 side<=3 fill<=11 mask<=9',
  'j<=0 j<=4 dist<=2 dist<=4 raw<=129 left<=4',
  'i<=2 sum<=6 n<=11 hist<=0 pred<=5 top<=1',
  'dist<=3 i<=6 wide<=1 fill<=4 left<=3 raw<=296',
  'i<=1 sum<=5 wide<=0 top<=4 n<=10 mask<=10',
  'side<=3 other<=3 i<=3 j<=2 raw<=310 hist<=0']
 elif g==5:
  z={'i':'int(a.step)','j':'int(a.nz)','end':'(int(N)-int(s))','top':'int(a.mask)','edge':'int(a.edge)',
   'left':'int(evidence.prediction)','plane':'int(a.plane)','hist':'int(p.history&1)','sub':'int(a.sub)',
   'dx':'(int(x)+int(y))','low':'std::min(int(x),int(y))','cross':'(int(x)-int(y))',
   'size':'(w+h)','ex':'(int(mass)-int(occ))','amp':'(int(mass)-2*int(occ))','tail':'(int(mass)-3*int(occ))',
   'rel':'(int(mass)-(int(task)+1)*int(occ))','pos':'int(s)','dp':'(int(raw)-int(p.last))','dd':'(int(u)+int(v)-int(x)-int(y))',
   'rise':'(int(i)-2*int(j))','diag':'(int(a.x)>int(a.y)?int(a.x):int(a.y))'}
  source=[
  'ex<=2 occ<=1 dx<=5 low<=1 j<=1 raw<=148',
  'amp<=0 amp<=4 i<=4 j<=2 end<=4 hist<=0',
  'tail<=2 occ<=2 ex<=6 pos<=6 size<=7 left<=5',
  'ex<=0 ex<=4 dx<=7 edge<=1 plane<=1 dp<=0',
  'rel<=0 rel<=4 occ<=2 low<=2 j<=4 raw<=266',
  'ex<=8 tail<=0 occ<=3 size<=8 end<=12 hist<=0',
  'rise<=0 pos<=3 dx<=4 occ<=1 raw<=94 top<=12',
  'rise<=4 i<=8 j<=1 amp<=1 size<=7 low<=1',
  'amp<=-1 ex<=5 j<=3 dx<=10 dd<=1 raw<=212',
  'tail<=1 tail<=5 occ<=2 i<=3 left<=10 top<=9',
  'rel<=2 ex<=1 occ<=0 j<=2 low<=1 dp<=-64',
  'size<=9 dx<=10 end<=4 cross<=0 amp<=3 raw<=356',
  'end<=0 end<=2 occ<=1 ex<=2 top<=10 plane<=1',
  'j<=1 j<=4 i<=4 mass<=8 dx<=6 size<=6',
  'dx<=3 dx<=7 occ<=2 ex<=6 pos<=6 hist<=0',
  'low<=2 diag<=4 rel<=2 rel<=6 raw<=140 top<=12',
  'ex<=3 occ<=3 tail<=-2 i<=6 raw<=112 left<=6',
  'ex<=1 amp<=1 j<=5 dp<=0 size<=8 end<=16',
  'rel<=1 occ<=1 low<=2 dx<=6 dd<=2 rise<=1',
  'i<=3 j<=3 ex<=3 cross<=1 raw<=74 top<=10',
  'ex<=2 occ<=2 dp<=64 j<=2 pos<=10 raw<=187',
  'end<=8 rise<=2 raw<=320 size<=8 left<=5 hist<=0',
  'rel<=-1 dx<=4 i<=8 occ<=3 amp<=1 plane<=1',
  'amp<=0 occ<=0 hist<=0 j<=1 dp<=12 size<=5']
 else:return []
 import re
 def expand(x):
  return re.sub(r'\b[A-Za-z]+\b',lambda m:expand(z[m.group()]) if m.group()in z and m.group()!=x and m.group()not in ('i','j') else m.group(),x)
 # Variables i and j are expanded only in the few compound definitions.
 for k in ['dist','rise']:
  if k in z:z[k]=z[k].replace('end-i',z['end']+'-'+z['i']).replace('int(i)-2*int(j)',z['i']+'-2*'+z['j'])
 if 'wide' in z:z['wide']='('+z['side']+'-'+z['other']+')'
 rows=[]
 for line in source:
  cols=[]
  for k,t in enumerate(line.split()):
   a,b=t.split('<=')
   cols.append('((int('+z.get(a,a)+')<='+b+')<<'+str(k)+')')
  assert len(cols)==6
  rows.append(' | '.join(cols))
 return rows

