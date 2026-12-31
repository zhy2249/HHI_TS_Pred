from pathlib import Path as P
import csv,sys,hashlib,subprocess,json,math,statistics
from collections import defaultdict
R=P(__file__).resolve().parent
old=P.home()/'.codex/worktrees/atg-e11/HHI_TS_pred/runs/atg_e11_20261218'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def save(p,rows):
    with p.open('w',newline='')as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
cat={q['case']:q for q in read(old/'cases.csv')}
files={q['case']:q for q in read(old/'planes.csv')}
def selected(groups):
    for k,q in cat.items():
        if q['scope']in groups and int(q['qp']) in (22,37):yield k
def get(k):
    p=old/'complete'/k/'moments.bin';t=files[k]
    assert sha(p)==t['sha']and t['input']==cat[k]['sha256'] and int(t['md5'])==int(cat[k]['frames'])
    return p
def run(groups):
    allrows=[];counters=defaultdict(lambda:[0]*8)
    path=R/'hist';path.mkdir(exist_ok=True)
    for k in selected(groups):
        dst=path/(k+'.csv')
        text=subprocess.check_output([R/'measure',get(k),dst],text=True)
        print(k,text.strip())
        for j in read(dst):
            key=tuple(int(j[x])for x in ('abs','lo','hi'))
            z=counters[key]
            for i,n in enumerate(('n','err','y','sse','gain','den','basegain','cross')):z[i]+=float(j[n])
    for key,z in sorted(counters.items(),key=lambda x:-x[1][0])[:30]:
        n=int(z[0]);print(key,n,*(round(v/n,4)for v in z[1:5]))
    print('beta',sum(y[-1]for y in counters.values())/(2*sum(y[5]for y in counters.values())))
if __name__=='__main__':run(sys.argv[1:] or ['main'])
