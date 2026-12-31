from records11 import *
release='T1 J128 J64 B2 F4 F5 D1'.split()
def main():
    for t in tags+['Q1','Q2','R1','D1']:
        folder=R/'versions'/t/'HHI'
        assert json.loads((folder.parent/'identity.json').read_text())['pack']==sha(folder/'E11-SHA256SUMS')
        subprocess.run(['sha256sum','--status','-c','E11-SHA256SUMS'],cwd=folder,check=True)
        for app in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:checkapp(t,app)
    def execute(command,*params):
        subprocess.run([sys.executable,'-Bu',T/(command+'11.py'),*params],check=True)
    execute('foot',*tags)
    execute('abi',*tags,'D1')
    for kind in ['costs','abi','sizes']:pick(R/'resource'/(kind+'.csv'),cost/(kind+'.csv'))
    for t in tags:
        p=R/t
        pick(p/'version.json',cost/t/'version.json')
        pick(p/'shape.csv',cost/t/'shape.csv')
        if (R/'resource'/(t+'_groups.csv')).is_file():pick(R/'resource'/(t+'_groups.csv'),cost/t/'groups.csv')
    write(R/'resource/ready.json',json.dumps(dict(tags=tags,release=release)));sync()
    execute('zip',*release)
    out=R/'delivery';checks={}
    for t in release:
        for suff in ['HHI','source']:
            f=out/('E11-'+t+'-'+suff+'.zip')
            checks[f.name]=sha(f)
    write(R/'source-packages.json',json.dumps(checks,indent=1));sync()
if __name__=='__main__':main()
