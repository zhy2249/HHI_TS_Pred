from common102 import *
import zipfile,sys,os
deliv=R/'delivery';deliv.mkdir(exist_ok=True)
def archive(root,items,output):
    f=deliv/output
    with zipfile.ZipFile(f.with_suffix('.zip.pending'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
        for p in sorted(items):
            if p.is_file():
                assert not p.is_symlink() and p.suffix not in ['.yuv','.bin','.log','.so','.o','.a','.exe','.pyc','.out','.rbsp']
                z.write(p,p.relative_to(root))
    f.with_suffix('.zip.pending').replace(f)
    with zipfile.ZipFile(f)as z:assert z.testzip()is None
    print(f.name,len(items),f.stat().st_size,sha(f),flush=True)
def sources_only():
    for name in ['W1','U1','V3','V2','U2','P2']:
        base=R/'versions'/name;hh=base/'HHI'
        checks=hh/'E102-SHA256SUMS';assert sha(checks)==json.loads((base/'identity.json').read_text())['pack']
        maps=[h.split('  ',1)for h in checks.read_text().splitlines()]
        assert all(sha(hh/q)==h for h,q in maps)
        files=[hh/q for h,q in maps]+[checks]
        assert set(files)=={p for p in hh.rglob('*')if p.is_file()}
        if (deliv/('E102-'+name+'-HHI.zip')).exists() and (deliv/('E102-'+name+'-source.zip')).exists():continue
        archive(base,files,'E102-'+name+'-HHI.zip')
        if name in ['W1','U1','V3','V2','U2','P2']:archive(hh,[p for p in files if p.is_relative_to(hh/'source')],'E102-'+name+'-source.zip')
    sync()

if __name__=='__main__':sources_only()

