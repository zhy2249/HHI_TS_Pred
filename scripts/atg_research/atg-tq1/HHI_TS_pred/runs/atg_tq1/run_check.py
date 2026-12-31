"""Run in a new temporary directory. The supplied archives are only opened for reading."""
from pathlib import Path
import argparse,subprocess as sp,sys,tempfile,hashlib,shutil,os
ROOT=Path(__file__).resolve().parent
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ps=argparse.ArgumentParser(description=__doc__)
    ps.add_argument('--archives',nargs=3,metavar=('E11_ROOT','E104_QUAD_TRACE','SPECTRUM_HEADER'))
    ps.add_argument('--no-lean',action='store_true')
    args=ps.parse_args()
    if args.archives:args.archives=[str(Path(x).resolve()) for x in args.archives]
    with tempfile.TemporaryDirectory(prefix="tq1-") as tmp:
        t=Path(tmp)
        def run(v):
            r=sp.run(v,cwd=t,check=True,text=True,capture_output=True,env=dict(os.environ,
                OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1"))
            return r.stdout
        def python(p,*argv):
            return run([sys.executable,str(ROOT/(p+'.py')),*argv])
        def same(n):
            assert digest(t/n)==digest(ROOT/'data'/n),n
            print('matched',n,digest(t/n)[:12])
        if not args.no_lean:
            a=run(['lean','+leanprover/lean4:v4.36.0',str(ROOT/'TQ1.lean')])
            assert 'sorryAx' not in a and a.count('depends on axioms')==7
            print('Lean kernel checked 7 reported declarations')
        print(python('verify'),end='')
        python('connected');python('probe')
        same('classes.csv');same('width.csv')
        if args.archives:
            python('diagnose',*args.archives)
            for p in ['signals','swaps','bridges','cells','sums','sources']:same(p+'.csv')
        else:
            for p in ['signals','swaps','bridges','cells','sums','sources']:
                shutil.copyfile(ROOT/'data'/(p+'.csv'),t/(p+'.csv'))
            print('Historical traces skipped. Recomputing from the supplied aggregate tables.')
        python('contrast');same('contrast.csv')
        print(python('counts'),end='')
if __name__=='__main__':main()
