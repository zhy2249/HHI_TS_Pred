from pathlib import Path as P
import re,sys,csv,json,hashlib,subprocess
import check as ch
def syms(file):
 raw=subprocess.check_output(['nm','-SC','--radix=d',file],text=True)
 return [(int(t[1]),t[2],t[3])for line in raw.splitlines() if ' e10::'in line and len(t:=line.split(None,3))==4]
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def read(f):return list(csv.DictReader(P(f).open()))
info=[]
for m in ['old3','g3']:
 names=syms(ch.app(m))
 rom=sum(size for size,k,n in names if k in ['r','R','u','d','D'])
 code=sum(size for size,k,n in names if k in ['T','t','W'])
 print(m,rom,code)
 info.append(dict(program=m,bytes=ch.app(m).stat().st_size,rom=rom,functions=code))
ch.hub.dump(P('cert/resource.csv'),info)
def avgTable(d,nm):
 data=read(P(d,'CE32/means.csv'))
 rows=[q for q in data if q['scope']=='CE32' and q['method']==nm and q['category']=='CE']
 total=reads=0
 for key in ch.testcases:
  for row in read(P(d,'priced',key,'families.csv')):
   if row['method']==nm:
    total+=int(row['events']);reads+=int(row['conditions'])
 assert len(rows)==1 and total==32291633 and reads%6==0,(d,nm,total)
 return dict(phase=d,model=nm,reads=reads/total/6,**{k:rows[0][k]for k in ch.hub.BD})
results=[]
for d in ['screen','histscreen','balanced','tier','retrained','quant','lanes','nibble','mix','frozen']:
 for line in P(d,'order.txt').read_text().splitlines():
  results.append(avgTable(d,line.split()[0]))
print('screen rows',len(results))
ch.hub.dump(P('cert/screen.csv'),results)
# Verify the row lookup of the actual ship candidate, all 97 x 512 inputs.
src=P('release/source/Lib/CommonLib/Contexts.cpp').read_text()
mat=list(map(int,re.findall('[0-9]+',P('lab/E10/Rows.inc').read_text().split('= {')[1])))
data=src[src.index('constexpr Ratio oddsRatio[97]'):];data=data.split('};')[0]
pairs=[tuple(map(int,z))for z in re.findall(r'\{(\d+),(\d+)\}',data)]
assert len(pairs)==97 and len(mat)==49664
for i,(a,b) in enumerate(pairs):
 for j in range(512):
  x=(2*j+1)*a;y=(1023-2*j)*b
  assert (x<<9)//(x+y)==mat[i*512+j]
print('odds checked')
curves=read('cert/curves.csv'); seq=[z for z in curves if z['method']=='g3' and z['reference']=='cur']
print([(v['title'],round(float(v['bd_611_pct']),5))for v in seq])
