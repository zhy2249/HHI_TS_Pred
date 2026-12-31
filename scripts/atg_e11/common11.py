"""C/E manifest and immutable anchor checks for E10. No video encoding."""
import os,csv,hashlib,subprocess,sys,json,re,time,statistics as stat,struct,concurrent.futures as futures,shutil
from pathlib import Path as P
W=P(__file__).resolve().parents[2];T=W/'scripts/atg_e11';R=W/'runs/atg_e11_20261218';W1=W.parents[1]/'atg-e101/HHI_TS_pred';R1=W1/'runs/atg_e101_20261218';T1=W1/'scripts/atg_e101';W10=W.parents[1]/'atg-e10/HHI_TS_pred';R10=W10/'runs/atg_e10_20261217';T10=W10/'scripts/atg_e10'
OLD=W.parents[1]/'atg-e9-lab/HHI_TS_pred';O=OLD/'runs/atg_e9_20261217';D=W/'docs/experiments';M=D/'results/atg_e11_20261218';M1=D/'results/atg_e101_20261218';M10=D/'results/atg_e10_20261217'
W2=W.parents[1]/'atg-e102/HHI_TS_pred';R2=W2/'runs/atg_e102_20261218';T2=W2/'scripts/atg_e102';M2=D/'results/atg_e102_20261218'
W3=W.parents[1]/'atg-e103/HHI_TS_pred';R3=W3/'runs/atg_e103_20261218';T3=W3/'scripts/atg_e103';M3=D/'results/atg_e103_20261218'
W4=W.parents[1]/'atg-e104/HHI_TS_pred';R4=W4/'runs/atg_e104_20261218';T4=W4/'scripts/atg_e104';M4=D/'results/atg_e104_20261218'
MAIN=P('/home/zhy/HHI/HHI_TS_pred')
REF=MAIN/'build/retrained-cabac-20261211-verified/reference-bin'
S17=O/'versions/S17'
sys.path[:0]=[str(W/'scripts'),str(OLD/'scripts/atg_e85'),str(OLD/'scripts/atg_e81')]
from rates import curve,BD,self_test,rows
from streams import count,escape,nal,typ,prefix,rewrite
from validate import signal
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def clean():return {k:v for k,v in os.environ.items()if not k.startswith(('HHI_ATG','TS_','E10_','E101_','E102_','E103_','E104_','E11_','HHI_E11','E9_','ATG_'))}
def write(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.part')
    tmp.write_text(s);tmp.replace(p)
def dump(p,a):
    p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.part')
    with tmp.open('w',newline='')as f:
        c=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n')
        c.writeheader();c.writerows(a)
    tmp.replace(p)
def sync():subprocess.run(['sync','-f',R],check=True)
def compile_cpp(name,extra=[]):
    subprocess.run(['g++','-std=c++17','-O3','-fopenmp','-Wall','-Wextra','-I'+str(T),'-I'+str(T4),'-I'+str(T3),'-I'+str(T2),'-I'+str(T1),'-I'+str(R1/'versions/E2/HHI/source/Lib/CommonLib'),'-I'+str(W/'source/Lib/CommonLib'),*extra,T/(name+'.cpp'),'-o',R/name],check=True)
FITTING=['fit','transfer']
DEV=['main']
PRIMARY=['history','dev32','unseen32']
CHECK=['hold','extra']
TAGS=FITTING+DEV+PRIMARY+CHECK
TITLES=['BasketballDrill','BQMall','PartyScene','RaceHorsesC','FourPeople','Johnny','KristenAndSara']
def sources(tags=TAGS):
    for line in (O/'cases.txt').read_text().splitlines():
        sc,k,n,base=line.split()
        if sc not in tags:continue
        yield sc,k,int(n),P(base)/'data'/k
def audit():
    self_test()
    z=json.loads((D/'results/retrained_cabac_anchor_20261211.json').read_text())
    assert z['source_git_tree']==subprocess.check_output(['git','rev-parse','266ce7b:source'],cwd=W,text=True).strip()
    assert sha(MAIN.parent/z['reference_archive']['archive'])==z['reference_archive']['sha256']
    for e in ['EncoderApp','DecoderApp']:assert sha(REF/e)==z['build']['binaries']['reference'][e]
    assert sha(W/'source/Lib/CommonLib/Contexts.inl')==z['preprocessor']['raw_table_sha256']
    assert re.search(r'NumSignPred\s+:\s*4',(W/'cfg/encoder_lowdelay_nx2High.cfg').read_text())
    old={x['case']:x for x in rows(OLD/'docs/experiments/results/atg_e9_20261217/part11/s17_points.csv')if x['name']=='Current'and x['category']in ('C','E')}
    fit={x['key']:x for x in rows(O/'base/catalog.csv')if x['scope']in FITTING}
    records=[];inp=[]
    for sc,k,n,p in sources():
        a=json.loads((p/'ready.json').read_text());f=p/'input.bin';h=sha(f)
        assert h==a['hash']and len(a['md5'])==n
        b=count(f.read_bytes())
        assert all((p/f'{i}.rbsp').stat().st_size>0 for i in range(n))
        if sc in FITTING:
            ref=fit[k];title=k.split('_')[0]if sc=='fit'else k.split('_')[1]
            start=int(k.split('_s')[-1].split('_')[0]);qp=int(k.rsplit('_q',1)[1])
        else:
            ref=old[k];title=ref['title'];start=int(ref['start']);qp=int(ref['qp'])
        assert b==int(ref['bits'])and h==ref['sha256']and int(ref['frames'])==n
        assert title in TITLES
        record=dict(scope=sc,case=k,title=title,category='C'if title in TITLES[:4]else'E',start=start,frames=n,qp=qp,bits=b,sha256=h)
        records.append(record);inp.append(f'{sc} {k} {n} {p}')
    assert len(records)==69 and len(old)==48
    a=[x for x in records if x['scope']in PRIMARY];assert len(a)==28 and all(x['frames']==32 for x in a)
    assert {(x['title'],x['qp'])for x in a}=={(t,q)for t in TITLES for q in (22,27,32,37)}
    for i in records:
        if i['scope'] not in FITTING:continue
        for j in records:
            if j['scope']in FITTING or i['title']!=j['title']:continue
            assert i['start']+i['frames']<=j['start']or j['start']+j['frames']<=i['start'],(i,j)
    dump(R/'cases.csv',records);write(R/'files.txt','\n'.join(inp)+'\n')
    dump(R/'reference.csv',[old[x['case']]for x in records if x['scope']not in FITTING])
    write(R/'identity.json',json.dumps(dict(commit=z['codec_commit'],tree=z['source_git_tree'],reference=z['build']['binaries']['reference'],contexts=z['preprocessor']['raw_table_sha256'],cfg=sha(W/'cfg/encoder_lowdelay_nx2High.cfg'),prior='580c5bc8ae5cff838dd0d093550d3692ecabd7db',objective=sha(R/'objective.md')),indent=2))
    for group in [FITTING,DEV,PRIMARY,CHECK]:
        g=[x for x in records if x['scope']in group]
        print(group,len(g),sum(x['frames']for x in g),sum(x['bits']for x in g))
    sync()
if __name__=='__main__':audit()





