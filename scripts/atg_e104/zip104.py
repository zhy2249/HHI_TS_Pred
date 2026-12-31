from common104 import *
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
    for name in sys.argv[1:]:
        base=R/'versions'/name;hh=base/'HHI'
        checks=hh/'E104-SHA256SUMS';assert sha(checks)==json.loads((base/'identity.json').read_text())['pack']
        maps=[h.split('  ',1)for h in checks.read_text().splitlines()]
        assert all(sha(hh/q)==h for h,q in maps)
        files=[hh/q for h,q in maps]+[checks]
        assert set(files)=={p for p in hh.rglob('*')if p.is_file()}
        def ok(path):
            try:
                with zipfile.ZipFile(path)as src:return src.testzip()is None
            except Exception:return False
        if all(ok(deliv/('E104-'+name+s))for s in ['-HHI.zip','-source.zip']):continue
        print('packing',name,flush=True)
        archive(base,files,'E104-'+name+'-HHI.zip')
        if name:archive(hh,[p for p in files if p.is_relative_to(hh/'source')],'E104-'+name+'-source.zip')
        sync()
    sync()

if __name__=='__main__':sources_only()



