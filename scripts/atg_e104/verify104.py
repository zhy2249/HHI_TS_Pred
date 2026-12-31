from common104 import *
import zipfile,tempfile
with tempfile.TemporaryDirectory(dir=R)as root:
    root=P(root);dl=R/'delivery'
    with zipfile.ZipFile(dl/'E104-Research.zip')as z:
        assert z.testzip()is None;z.extractall(root)
    with zipfile.ZipFile(dl/'E104-L1-HHI.zip')as z:
        assert z.testzip()is None;z.extractall(root)
    h=root/'HHI';e=root/'E104'
    def run(args,cwd=e):
        subprocess.run(args,cwd=cwd,check=True,env=dict(clean(),PYTHONPATH=str(e/'calculator')))
    run(['sha256sum','--status','-c','E104-SHA256SUMS'],h)
    run(['sha256sum','--status','-c','SHA256SUMS'])
    run(['python3','-B','verify.py'])
    run(['python3','-B','-m','unittest','test_ts_results_ledger.QPResultsTests'])
    run([P.home()/'.elan/toolchains/leanprover--lean4---v4.36.0/bin/lean','-j','1','lean/Proof.lean'])
    run(['python3','-B','smoke.py',R/'fromzip/HHI','L1'])
    assert sha(e/'E104.pdf')==sha(dl/'E104.pdf')
    for k,v in json.loads((e/'research/code_packages.json').read_text()).items():assert sha(dl/k)==v
    run(['sha256sum','-c','--status','SHA256SUMS'],dl)
    print('all final offline and runtime checks passed')

