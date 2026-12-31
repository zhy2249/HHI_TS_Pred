from samples import *
from validation import program
import re
source={'LB_HIGH':next(P(x.split()[-1])for x in (A/'files.txt').read_text().splitlines()if x.split()[1]=='BasketballDrill_s192_q27')/'input.bin',
'RA_HIGH':X/'anchors/RA_Johnny_s352_n33_q37/stream.bin','LB_crop':X/'pilot/LB/old0/v.bin','RA_crop':X/'pilot/RA/old0/v.bin'}
def fields(q):
 return {x:dict(re.findall(r'(\w+)=(\w+)',line))for line in q.splitlines() if line.startswith('sample=')for x in [line.split()[0].split('=')[1]]}
def verify(m):
    trainer=H/'bin/release/CabacModelTraining'
    exe=program(m,True)/'CabacModelCollect';d=R/'verify_tapes'/f'g{m}';d.mkdir(exist_ok=True,parents=True)
    lines=[];expected=fields((R/f'fitted/g{m}.eval').read_text())
    for tag,p in source.items():
        dest=d/(tag+'.cmt')
        if not dest.exists():
            run(R,[exe,'-b',p,'-o',dest],d/(tag+'.log'))
        assert f'CabacModelCollect group={m}'in (d/(tag+'.log')).read_text()
    synced(d/'data.tsv',(R/f'examples/g{m}/train.tsv').read_bytes())
    out=subprocess.check_output([trainer,'evaluate','--group',str(m),'--manifest',d/'data.tsv','--initial',R/f'fitted/g{m}.inl'],cwd=R,text=True)
    synced(d/'match.log',out)
    actual=fields(out)
    assert len(actual)==4 and actual==expected,(m,actual,expected)
    for k,v in actual.items():print(m,k,v['bins'],v['feedback'],v['model_bytes'],v['rows'],flush=True)
if __name__=='__main__':
 for i in sys.argv[1:]:verify(int(i))
