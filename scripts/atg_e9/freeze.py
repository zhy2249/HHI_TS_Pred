"""Package source and record identities under runs; never auto-stage source files."""
from foundation import *
import shutil
def freeze(key,programs=False):
    target=r/'versions'/key;target.mkdir(exist_ok=True,parents=True)
    old=[x.split('  ',1)[1]for x in (r/'CP3-SHA256SUMS').read_text().splitlines()]
    candidates=[str(x.relative_to(w))for x in (w/'source/Lib/CommonLib').glob('Atg9*')]
    items=sorted(set(old+candidates))
    src=target/'HHI'
    for file in items:
        dest=src/file;dest.parent.mkdir(exist_ok=True,parents=True)
        if dest.is_file():assert sha(w/file)==sha(dest),dest
        else:shutil.copy2(w/file,dest)
    s=''.join(sha(src/k)+'  '+k+'\n' for k in items)
    f=src/'E9-SHA256SUMS'
    if f.is_file():assert f.read_text()==s
    else:f.write_text(s)
    print(key,len(items),sha(f))
    if programs:
        apps={}
        for file in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:
            x=w/'bin/release'/file;p=target/file
            if p.exists():assert sha(x)==sha(p)
            else:shutil.copy2(x,p)
            apps[file]=sha(p)
        (target/'identity.json').write_text(json.dumps(dict(source=sha(f),apps=apps),indent=2)+'\n')
if __name__=='__main__':freeze(sys.argv[1],len(sys.argv)>2)

