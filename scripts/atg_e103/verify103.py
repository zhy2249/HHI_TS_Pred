from common103 import *
import zipfile,tempfile
with tempfile.TemporaryDirectory(dir=R)as root:
    root=P(root)
    for f in ['E103-C1-HHI','E103-Research']:
        with zipfile.ZipFile(R/'delivery'/(f+'.zip'))as arc:
            assert not arc.testzip()
            arc.extractall(root)
    h=root/'HHI';e=root/'E103'
    env=dict(clean(),PYTHONPATH=str(e/'calculator'))
    def run(args,cwd=e):
        subprocess.run(args,cwd=cwd,check=True,env=env)
    run(['sha256sum','--check','--status','E103-SHA256SUMS'],h)
    run(['sha256sum','--check','--status','SHA256SUMS'])
    run(['python3','-B','verify.py'])
    run(['python3','-B','-m','unittest','test_ts_results_ledger.QPResultsTests'])
    run(['g++','-std=c++17','-O3','-fopenmp','-Iinclude','lab/math103.cpp','-o',root/'opt'])
    assert json.loads(subprocess.check_output([root/'opt'],text=True))==json.loads((e/'results/Core/numerical.json').read_text())
    run([P.home()/'.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean','lean/Proof.lean'])
    run(['g++','-std=c++17','-O2','lab/proofchord.cpp','-o',root/'chord'])
    assert subprocess.check_output([root/'chord'])==(e/'results/Core/finite.csv').read_bytes()
    print('all checks passed',flush=True)



