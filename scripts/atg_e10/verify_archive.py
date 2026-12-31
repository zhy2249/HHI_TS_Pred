from hub import *
import zipfile,tempfile
with tempfile.TemporaryDirectory(dir=R)as root:
    root=P(root)
    for f in ['E10-U3p-HHI','E10-Research']:
        with zipfile.ZipFile(R/'delivery'/(f+'.zip'))as arc:
            assert not arc.testzip()
            arc.extractall(root)
    h=root/'HHI';e=root/'E10'
    env=dict(clean(),PYTHONPATH=str(e/'calculator'))
    def run(args,cwd=e):
        subprocess.run(args,cwd=cwd,check=True,env=env)
    run(['sha256sum','--check','--status','E10-SHA256SUMS'],h)
    run(['sha256sum','--check','--status','SHA256SUMS'])
    run(['python3','-B','verify.py'])
    run(['python3','-B','-m','unittest','test_ts_results_ledger.QPResultsTests'])
    run(['g++','-std=c++17','-O3','-fopenmp','-Ilab','-I../HHI/source/Lib/CommonLib','lab/proof_opt.cpp','-o',root/'opt'])
    run([root/'opt'])
    run([P.home()/'.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean','lean/Interval.lean'])
    print('all checks passed',flush=True)
