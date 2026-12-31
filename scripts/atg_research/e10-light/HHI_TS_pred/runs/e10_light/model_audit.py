from pathlib import Path as P
import re,json,csv,sys,hashlib,statistics,subprocess
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
u=P(sys.argv[1]);w1=P(sys.argv[2]);base=P('release/source/Lib/CommonLib');s=(base/'Contexts.cpp').read_text()
start=s.index('struct Ratio {')
odds=s[start:s.index('\n}\n} // namespace e10',start)]
P('diag/map-check.cpp').write_text('#include <cstdint>\n#include <cstdio>\n#include "../lab/E10/Rows.inc"\n'+odds+'''
int main() {
  for (int h = 0; h < 97; ++h)
    for (unsigned r = 0; r < 512; ++r)
      if (oddsRow(r,h)!=odds[h*512+r]) return 1;
  printf("%d outputs exactly equal, %zu bytes vs %zu\\n",97*512,sizeof(oddsRatio),sizeof(odds));
}
''')
subprocess.run(['g++','-O2','-std=c++17','-fsanitize=undefined','-fno-sanitize-recover=undefined','diag/map-check.cpp','-o','diag/map-check'],check=True)
subprocess.run(['diag/map-check'],check=True)
assert (w1/'source/Lib/CommonLib/E102Engine.cpp').read_text().split('#include "E102/State.h"\n')[1].rsplit('#endif',1)[0].replace('e102','e10') in s
u3=(u/'versions/U3p/HHI/source/Lib/CommonLib/E10/Interval.inc').read_text()
assert u3[u3.index('  case 0: {'):u3.index('  case 20: {')] in s
def matrix(src):return src.split('matrix[][64]={\n')[1].split('\n};')[0].splitlines()
assert matrix(s)==matrix(u3)[:524] and len(matrix(s))==524
print('W1 engine and 20 U3p deep plans identical, 524 matrix rows identical')
def tab(p):return list(csv.DictReader(open(p)))
def stats(p):
 return {k:sum(int(r[k])for r in tab(p))for k in ['tests','events','changes']} if False else None
data={}
keys=[k['case']for k in tab('cases.csv')if k['scope']in ['history','dev32','unseen32']]
assert len(keys)==28
trans=0;tests=0;events=0;valid=0;gain=0;groups=[];used=set();activation=0
for i in range(20):
 t=P('V1/bal',str(i)+'.bound').read_text().splitlines();nr,bits=map(int,t[0].split());assert bits==6
 fields={int(f) for j in range(nr) for f in t[65*j+1].split()[::2]}
 assert all(x in [0,1] or 176<=x<=200 or 208<=x<=219 or 228<=x<=232 or 238<=x<=319 for x in fields)
 used|=fields
 rows=[q for k in keys for q in tab(P('V1/priced')/k/'families.csv') if int(q['syntax'])==i]
 total=sum(int(x['events']) for x in rows); cnt=sum(int(x['conditions']) for x in rows)
 active=cnt//(bits*nr) if nr else 0
 assert cnt==active*bits*nr
 activation+=active
 events+=total;tests+=cnt;trans+=nr
 groups.append(dict(family=i,tables=nr,events=total,active=active,comparisons=cnt,price_saving=sum(float(x['price'])for x in rows)))
print('group1 tables',trans,'fields',len(used),'events',events,'active',activation,'activation%',activation*100/events,'avg compares',tests/events,'max',max(t['tables']for t in groups)*6)
with open('verify/group1_activity.csv','w')as f:
 writer=csv.DictWriter(f,fieldnames=list(groups[0]));writer.writeheader();writer.writerows(groups)
print('tables including uint16 pairs and 1362 families, descriptor cost separately')
print('W1 coeff 9152+1362. V1 direct',64*trans+388+1362,'V1 address operands +3B each',64*trans+388+1362+3*trans*6,'U3p direct',524*192+40+388+1362)
print('Contexts.cpp',len(s.splitlines()),'lines')
print('V1 vs original ratio',abs(-1.2450507116572955/-1.3320455675498943))
print('frozen',sha('frozen.txt'),sha(base/'Contexts.cpp'))
