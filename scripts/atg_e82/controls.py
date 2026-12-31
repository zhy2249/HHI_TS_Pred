"""Compatibility and failure controls using existing E8.1 smoke streams only."""
from pathlib import Path
import subprocess,os,json,sys,csv
from bench import measure,sha
def check(on,off,folder,out):
    rows=[]
    for m in range(5):
        stat=json.loads((folder/f'v{m}'/'run.json').read_text())
        path=folder/f'v{m}'/'stream.bin'
        if sha(path)!=stat['stream']:raise RuntimeError("smoke identity mismatch")
        import re
        marks=re.findall(r'\[MD5:([^]]+)\]',(path.parent/'encode.log').read_text())
        for sw in (0,1,None):
            exe=off if sw is None else on
            measure(exe,path,m,marks,sw)
            rows.append(dict(profile=m,setting=sw if sw is not None else 'off_build',active=int(m==3 and sw==1),frames=len(marks),sha=stat['stream']))
    for exe,val in [(on,'2'),(on,'1x'),(off,'1')]:
        p=subprocess.run([str(exe),'--help'],env=dict(os.environ,HHI_ATG_E82=val),capture_output=True)
        if p.returncode!=2 or b'Invalid or unavailable HHI_ATG_E82' not in p.stderr:raise ValueError(val)
    with out.open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
    print('15 valid decodes and 3 denied selectors checked')
if __name__=='__main__':check(*map(Path,sys.argv[1:5]))
