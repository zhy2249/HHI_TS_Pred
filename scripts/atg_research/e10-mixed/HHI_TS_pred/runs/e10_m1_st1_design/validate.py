from study import *
from xml.etree import ElementTree as et
import math
assert len(trials)==13 and len({r['sps'] for r in trials})==13
for j,r in enumerate(trials[1:],1):
 assert r['reference']==trials[0]['run']and r['status']=='planned' and int(r['macro'])==j
 assert r['sps'] not in {'0xA301','0x5D01','0xB501'}
assert len({r['field']for r in read(S/'allowed.csv')})==232
claims=read(A/'A0_standalone_review.csv')
doc=(S.parent/'standalone.md').read_text()
for k in re.findall(r'\]\(([^)]+)\)',doc):assert (S.parent/k).resolve().is_file(),k
matched=0
for l in doc.splitlines():
 if l.startswith('| ')and '−'in l and l.endswith('% |'):
  key=l[2:3]
  y=[float(v['bd_611_pct']) for v in claims if v['method']==key]
  actual=[float(item.replace('−','-')) for item in re.findall(r'([−+0-9.]+)%',l)]
  assert len(y)==len(actual)==4 and all(abs(x-z)<0.000051 for x,z in zip(y,actual)),(key,y,actual)
  matched+=1
assert matched==9
with zipfile.ZipFile(O/'E10-M1-ST1.xlsx')as z:
 assert z.testzip()is None
 for fn in z.namelist():et.fromstring(z.read(fn))
 book=et.fromstring(z.read('xl/workbook.xml'));sheets=book.find('{*}sheets')
 assert len(sheets)==8
 for i,(s,n)in enumerate(zip(sheets,[12,9,12,48,208,12,208,232]),1):
  t=et.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
  rr=t.find('{*}sheetData').findall('{*}row')[3:];f=t.findall('.//{*}f')
  print(s.attrib['name'],len(rr),len(f));assert len(rr)==n
  if i==1:
   assert len(f)==48
   for j,r in enumerate(rr,4):
    formulas=[x.text for x in r.findall('.//{*}f')]
    assert len(formulas)==4
    for x,w in zip(formulas,['LB','RA','LB','RA']):
     assert f'$A{j}'in x and '"'+w+'"'in x and (('$51'in x and '=2' in x) or ('$211'in x and '=8' in x and 'ST1_00_ref'in x))
  if i in (4,5):
   assert all(all(x.find('{*}v')is None for x in r.findall('{*}c')[3 if i==4 else 4:-2]) for r in rr)
   assert len(f)==2*n
print('Validated, history and ST1 separated.')
