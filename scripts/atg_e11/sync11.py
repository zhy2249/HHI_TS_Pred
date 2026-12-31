from records11 import *
def git(*args):return subprocess.check_output(['git',*args],cwd=W,text=True)
def stage():
    assert git('branch','--show-current').strip()=='codex/atg-e11'
    pick=[D/'README.md',D/'results/README.md',D/'TS_Predictor_Experiment_Log.md',D/'TS_Predictor_Results_Ledger.md']
    pick+=[p for f in [d,M]for p in sorted(f.rglob('*'))if p.is_file()]
    paths=[str(f.relative_to(W))for f in pick]
    prev=git('diff','--cached','--name-only').splitlines()
    assert set(prev).issubset(paths)
    for name in pick:
        assert (name.suffix in ('.md','.json','.csv') or name.name in ('mathtest.txt','lean.txt'))and name.stat().st_size<1500000 and not name.is_symlink()
        if name.suffix=='.csv':
            raw=list(csv.reader(name.open()));assert len(raw)>1 and len(set(map(len,raw)))==1,name
        if name.suffix=='.json':
            k=json.loads(name.read_text())
            if name.name=='catalog.json':
                for f,h in k['sources'].items():assert sha(name.parent/f)==h
    git('add','--',*paths)
    staged=git('diff','--cached','--name-only').splitlines()
    assert staged and set(staged).issubset(paths)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    links=0
    for name in staged:
        add='\n'.join(line[1:]for line in git('diff','--cached','-U0','--',name).splitlines()if line.startswith('+')and not line.startswith('+++'))
        assert not re.search(r'(?i)(/home/|\.codex/|/mnt/|BEGIN [A-Z ]*PRIVATE|TOKEN=|PASSWORD=|SECRET=|https?://[^ ]+:[^ ]+@|ghp_|sk-[a-zA-Z0-9]{14}|FIXME|TODO)',add),name
        if name.endswith('.md'):
            for dst in re.findall(r'\]\(([^)]+)\)',add):
                if dst.startswith('https://'):continue
                dest=(W/name).parent/dst.split('#')[0]
                assert dest.resolve().is_relative_to(D.resolve()) and dest.is_file(),(name,dst)
                links+=1
    print('docs',len(staged),'links',links)
    print(git('diff','--cached','--stat').splitlines()[-1])
if __name__=='__main__':stage()





