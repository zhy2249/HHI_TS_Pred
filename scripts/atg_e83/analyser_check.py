"""Exercise the statistics-bearing decoder after its counter lifetime fix."""
from pathlib import Path
import sys,csv,json,re,subprocess,hashlib,os,resource,tempfile
base,exe,out=map(Path,sys.argv[1:4])
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def digest(x):return hashlib.sha256(x.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as tmp,out.open('w') as fp:
    w=csv.writer(fp,lineterminator='\n');w.writerow(['scope','case','profile','pictures','yuv_sha','analyser_sha'])
    for case in json.loads((base/'cases.json').read_text()):
        ref=''
        for m in (0,1,3,5,6):
            src=base/case['case']/f'v{m}.bin'
            assert digest(src)==case[str(m)]
            dst=Path(tmp)/'out.yuv'
            cmd=[str(exe),'-b',str(src),'-o',str(dst)]
            p=subprocess.run(cmd,capture_output=True)
            text=(p.stdout+p.stderr).decode(errors='replace')
            if p.returncode or re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',text)!=case['ref']:
                raise RuntimeError((case['case'],m,p.returncode,text[-400:]))
            if m==0:ref=digest(dst)
            assert ref==digest(dst)
            w.writerow([case['scope'],case['case'],m,len(case['ref']),ref,digest(exe)])
            dst.unlink()
        print(case['case'],'OK',flush=True)
