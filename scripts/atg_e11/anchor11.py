from guide11 import *
def run():
    commit=identity['commit']
    tree=subprocess.check_output(['git','rev-parse',commit+':source'],text=True).strip()
    assert tree==identity['tree']
    before={row.split('\t')[1]:row.split()[2]for row in subprocess.check_output(['git','ls-tree','-r',commit,'--','source','cfg'],cwd=W,text=True).splitlines() if '\t' in row}
    log=[];cached={}
    for name in release:
        p=R/'versions'/name/'HHI'
        z={l.split('  ',1)[1]:l.split('  ',1)[0]for l in (p/'E11-SHA256SUMS').read_text().splitlines()}
        assert z['cfg/encoder_lowdelay_nx2High.cfg']==identity['cfg']
        for path,h in z.items():
            if not path.startswith(('source/','cfg/')):continue
            if h not in cached:
                x=(p/path).read_bytes();assert hashlib.sha256(x).hexdigest()==h
                cached[h]=hashlib.sha1(('blob '+str(len(x))+'\0').encode()+x).hexdigest()
            if before.get(path)!=cached[h]:
                assert path.startswith('source/')and not any(j in path for j in ['AdaptiveLoopFilter','SampleAdaptiveOffset','InterPrediction','TrQuant.cpp','Contexts.inl']),path
                log.append(dict(version=name,path=path,type='edited'if path in before else 'new',file=h))
        assert not set(before)-set(z),(name,sorted(set(before)-set(z))[:3])
    dump(test/'changes.csv',log)
    print('interface delta',len(log),'over',len(before),'files per source',flush=True)
    flags=[]
    for name,p in [('Current',MAIN/'build/retrained-cabac-20261211-verified/current'),('W1',W2/'build/vscode-r'),('E10.4',W4/'build/vscode-r'),('E11',W/'build/vscode-r'),('archive',R/'fromzip/HHI/build/vscode-r'),('F',R/'circuit/HHI/build/vscode-r'),('H1',R/'analytic/HHI/build/vscode-r'),('H2',R/'active/HHI/build/vscode-r'),('V',R/'lane/HHI/build/vscode-r')]:
        f=p/'source/Lib/CommonLib/CMakeFiles/CommonLib.dir/flags.make'
        x=[t for t in f.read_text().splitlines() if t.startswith(('CXX_DEFINES =','CXX_FLAGS ='))]
        assert len(x)==2
        flags.append(dict(group=name,defines=x[0],flags=x[1],digest=hashlib.sha256(('\n'.join(x)+'\n').encode()).hexdigest()))
    assert len({x['digest']for x in flags})==1
    dump(test/'flags.csv',flags);print('matched common flags',flags[0]['digest']);sync()
if __name__=='__main__':run()
