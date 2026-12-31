from pathlib import Path as P
import csv,statistics as st,json,hashlib,math
from bdr import bd_rate
root=P(__file__).resolve().parent
def read(k):return list(csv.DictReader((root/k).read_text().splitlines()))
for page in ['hCE32','uCE32','CE32','gCE32','hParts','halt3','halt32']:
    a={ (z['title'],z['name'],int(z['qp'])):z for z in read('data/'+page+'/points.csv')}
    for file in ['curve','qp']:
        for result in read('data/'+page+'/'+file+'.csv'):
            comp=[]
            for c in 'yuv':
                line=[[],[]]
                for p in (22,27,32,37):
                    for j,m in enumerate(('Current',result['method'])):
                        k=m if file=='curve' or p==int(result['point'])else 'Current'
                        z=a[result['title'],k,p];line[j].append((float(z['psnr_'+c+'_db']),float(z['rate_kbps'])))
                v=bd_rate(*line)[0];assert abs(v-float(result['bd_'+c+'_pct']))<1e-7
                comp.append(v)
            assert abs((6*comp[0]+comp[1]+comp[2])/8-float(result['bd_611_pct']))<1e-7
    for row in read('data/'+page+'/mean.csv'):
        qs=[float(x['bd_611_pct'])for x in read('data/'+page+'/curve.csv') if x['method']==row['method']and row['category']in ('CE',x['category'])]
        assert abs(st.mean(qs)-float(row['bd_611_pct']))<1e-7
        if row['category']=='CE':print(page,row['method'],round(st.mean(qs),6))
x=json.loads((root/'example.json').read_text())
data=(root/'headgrid4.bin').read_bytes()
assert hashlib.sha256(data).hexdigest()=='e3e3a6292e4ff0a7b73ef68d402839cb277aa08fedb9742de4cff08dd0b29e08'
def word(i):return int.from_bytes(data[i:i+2],'little',signed=True)
i=8;at=0;inds=[]
for _ in range(word(6)):
    f,n=data[i:i+2];i+=2
    inds.append(at+sum(x['x'][f]>word(i+2*j)for j in range(n)))
    i+=2*n;at+=1+n
bias=[word(i+2*j)for j in range(8)];i+=16
def s8(v):return v-256 if v>=128 else v
z=[b+4*sum(s8(data[i+8*a+j])for a in inds) for j,b in enumerate(bias)]
assert z==x['z']
h=[int(math.copysign(round(128*math.tanh(min(512,(abs(v)+2)//4)/128)),v))for v in z]
assert h==x['h']
d=int(math.copysign((abs(sum(h))+4)//8,sum(h)))
a=(2*x['r']+1)*round(2**(20+max(d,0)/32));b=(1023-2*x['r'])*round(2**(20+max(-d,0)/32))
assert 512*a//(a+b)==x['row']
rows=read('stats/cpuPack.csv')
def agg(m):
    return sum(st.median(float(q['cpu'])for q in rows if q['case']==k and q['method']==m)for k in sorted(set(r['case']for r in rows)))
print('packed H8 CPU',100*agg('H8')/agg('original'))
print('verified actual row',x['row'])
