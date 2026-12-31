"""Reproduce published 13/11-point E4 diagnostics on the original event archive only."""
import sys,hashlib,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
def run(e4,r):
    work=e4/'scripts/atg_e4'
    er=e4/'runs/atg_e4_20261214'
    inc=e4/'source/Lib/CommonLib'
    assert hashlib.sha256((inc/'AtgE4Table.inc').read_bytes()).hexdigest()=='0010de20de7feda5177b883c8e20e37cb98ec7ac080b8578897a7823f5be7a87'
    root=r/'audit';root.mkdir(exist_ok=True,parents=True)
    comp=['g++','-std=c++17','-O3','-I'+str(inc),'-I'+str(work)]
    for src,target in [(work/'fit.cpp','fit'),(here/'audit.cpp','summary')]:
        subprocess.run([*comp,src,'-o',root/target],check=True)
    for model in ('full','static','value','context'):
        dest=root/model;dest.mkdir(exist_ok=True)
        with (dest/'log.txt').open('wb') as f:
            subprocess.run([root/'fit',er,dest,model],stdout=f,check=True)
        if model=='full':
            for j in range(4):
                p=f'table{j}.txt'
                assert (dest/p).read_bytes()==(work/'freeze'/p).read_bytes()
        print(model,(dest/'log.txt').read_text().splitlines()[3],flush=True)
    subprocess.run([root/'summary',er,root],check=True)
    for x in ['original','recover']:print((root/(x+'.csv')).read_text())
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
