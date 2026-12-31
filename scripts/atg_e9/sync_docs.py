"""Check only this study's staged documentation before a documentation-only commit."""
from common_report import *
import re
def stage(part,extra):
    relative=lambda p:str(p.resolve().relative_to(w))
    files={d/'README.md',D/'README.md',baseD/'README.md',baseD/'TS_Predictor_Experiment_Log.md',baseD/'TS_Predictor_Results_Ledger.md'}
    files.update(d/k for k in extra)
    files.update(p for p in (outD/part).rglob('*')if p.is_file())
    names={relative(p) for p in files}
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='codex/atg-e9-lab'
    assert all(n.startswith('docs/experiments/')for n in names)
    def git(*args):return subprocess.check_output(['git',*args],text=True)
    assert set(git('diff','--cached','--name-only').splitlines())<=names
    for f in files:
        assert f.is_file()and f.suffix in ('.csv','.md','.json','.txt') and f.stat().st_size>0
        if f.suffix=='.csv':
            rec=list(csv.reader(f.open()));assert len(rec)>1 and len({len(row) for row in rec})==1,f
        if f.suffix=='.json':json.loads(f.read_text())
    git('add','--',*sorted(names))
    subprocess.run(['git','diff','--cached','--check'],check=True)
    staged=git('diff','--cached','--name-only').splitlines()
    assert staged and set(staged)<=names
    nlinks=0
    for path in staged:
        text='\n'.join(x for x in git('diff','--cached','-U0','--',path).splitlines()if x.startswith('+'))
        assert not re.search(r'(?i)(/home/|\.codex/|/mnt/|BEGIN [A-Z ]*PRIVATE|TOKEN=|PASSWORD=|SECRET=|https?://[^ ]+:[^ ]+@|ghp_|sk-[a-zA-Z0-9]{14}|FIXME|TODO)',text),path
        if path.endswith('.md'):
            assert '\\n' not in re.sub(r'\\nu_\{[jk]-1\}', '', text),path
            for link in re.findall(r'\]\(([^)]+)\)',text):
                dst=(w/path).parent/link.split('#')[0]
                assert dst.resolve().is_relative_to(baseD.resolve()) and dst.is_file(),link
                nlinks+=1
    print('reviewed',len(staged),'staged documents; links',nlinks)
if __name__=='__main__':stage(sys.argv[1],sys.argv[2:])

