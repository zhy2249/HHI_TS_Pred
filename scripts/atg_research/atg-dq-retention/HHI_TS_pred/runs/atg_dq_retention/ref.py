from pathlib import Path as P
import hashlib, json, subprocess, statistics as stat, csv, re, os, sys
R=P(__file__).resolve().parent
W=R.parents[1];home=P.home();wt=home/'.codex/worktrees'
E=wt/'atg-e11/HHI_TS_pred/runs/atg_e11_20261218'
Q=wt/'atg-e104/HHI_TS_pred/runs/atg_e104_20261218/quad/trace'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.read_text().splitlines()))
def save(p,a):
    p.parent.mkdir(exist_ok=True,parents=True)
    with p.open('w',newline='')as f:
        wr=csv.DictWriter(f,a[0].keys(),lineterminator='\n');wr.writeheader();wr.writerows(a)
def jsonfile(p):return json.loads(p.read_text())
cat={x['case']:x for x in read(E/'cases.csv')}
files={x[1]:P(x[3]) for x in [s.split()for s in (E/'files.txt').read_text().splitlines()]}
def area(k):
    p=files[k]; data=jsonfile(p/'ready.json')
    assert cat[k]['sha256']==data['hash']==sha(p/'input.bin')
    return p,data
def run(case,app,path,env):
    p,data=area(case)
    path.mkdir(exist_ok=True,parents=True)
    args=[str(app),'-b',str(p/'input.bin')]
    out=subprocess.run(args,env=dict(os.environ,**env),cwd=path,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    a=out.stdout.decode(errors='replace')
    (path/'decoder.log').write_text(a)
    assert out.returncode==0,(case,out.returncode,a[-500:])
    assert re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',a)==data['md5'] and len(data['md5'])==int(cat[case]['frames'])
    return dict(case=case,binary=sha(app),input=data['hash'],frames=len(data['md5']),md5=data['md5'],cmd=args)
def source(case):
    row=cat[case];text=(W/'cfg/per-sequence'/(row['title']+'.cfg')).read_text()
    get=lambda k:re.search(k+r'\s*:\s*(\S+)',text)[1]
    src=next((home/'videos').glob('class*/'+get('InputFile')))
    assert get('InputBitDepth')=='8' and get('InputChromaFormat')=='420'
    size=int(get('SourceWidth'))*int(get('SourceHeight'))*3//2
    with src.open('rb')as f:
        f.seek(size*int(row['start'])); raw=f.read(size*int(row['frames']))
    assert len(raw)==size*int(row['frames']) and hashlib.sha256(raw).hexdigest()==jsonfile(E/'local'/case/'record.json')['raw']
    return dict(TQ_RAW=str(src),TQ_W=get('SourceWidth'),TQ_H=get('SourceHeight'),TQ_START=row['start'])
P3=W.parents[1]/'atg-tq3/HHI_TS_pred/runs/atg_tq3'
keys=[k for k,v in cat.items()if v['scope']=='hold' and v['qp']in['27','37']]
assert len(keys)==4
T4=W.parents[1]/'atg-tq4/HHI_TS_pred/runs/atg_tq4'
