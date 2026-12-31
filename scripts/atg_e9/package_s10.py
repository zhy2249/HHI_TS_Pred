"""Local checkpoint, no encoder invocation and no remote sync."""
from foundation import *
import combine,zipfile,stat
z=r/'release'
z.mkdir(exist_ok=True)
qa=r/'QA/S10'
qa.mkdir(exist_ok=True,parents=True)
doc=D/'atg_e9_20261217/part5'
h=r/'versions/S10/HHI'
manifest=h/'E9-SHA256SUMS'
assert sha(manifest)=='296722b5f1713cf015d19c5814c85a6288d00918f8a02aae491668b65c08cae9'
files={}
def put(p,loc):
    assert p.is_file()and not p.is_symlink(),p
    assert str(loc) not in files and not Path(loc).is_absolute()and '..' not in Path(loc).parts,loc
    files[str(loc)]=p
for line in manifest.read_text().splitlines():
    a,path=line.split('  ',1)
    assert sha(h/path)==a
    put(h/path,path)
assert len(files)==1372
out=[]
def pack(name,items):
    outpath=z/(name+'.zip')
    scratch=outpath.with_suffix('.partial')
    with zipfile.ZipFile(scratch,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as fd:
        for key,p in sorted(items.items()):
            entry=zipfile.ZipInfo(key,date_time=(2026,12,17,0,0,0))
            entry.external_attr=((0o100755 if isinstance(p,Path)and p.stat().st_mode&0o111 else 0o100644)<<16)
            fd.writestr(entry,p.read_bytes()if isinstance(p,Path)else p,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
    scratch.replace(outpath)
    with zipfile.ZipFile(outpath,'r')as f:
        assert not f.testzip()
        for p in f.infolist():
            to=qa/p.filename
            if to.exists() and sha(to)==bytedigest(f.read(p)):continue
            f.extract(p,qa)
            to.chmod(stat.S_IMODE(p.external_attr>>16))
    out.append(f'{sha(outpath)}  {outpath.name}\n')
    print(name,len(items),outpath.stat().st_size,out[-1].strip(),flush=True)
pack('E9-S10-source-only',{k:p for k,p in files.items()if k.startswith('source/')})
put(manifest,manifest.name)
put(t/'START-S10.md','START-S10.md')
put(r/'pdf/E9-S10.pdf','E9-S10.pdf')
for parent,sel in [('scripts/atg_e9','verify_s10.py'),('scripts/atg_e85','rates.py time85.py remux.py'),('scripts/atg_e81','ledger.py streams.py validate.py catalog.json'),('scripts','ts_results_ledger.py ts_fixed_analyze.py ts_fixed_workbook_analysis.py xlsm_table_fill.py ts_predictor_naming.py'),('docs/experiments/atg_e9','12_stencil.md 13_build.md')]:
    for f in sel.split():put(w/parent/f,Path(parent)/f)
for p in doc.rglob('*'):
    if p.is_file():put(p,p.relative_to(w))
checks=''.join(f'{sha(p)}  {k}\n'for k,p in sorted(files.items()))
pack('E9-S10-HHI',{'HHI/'+k:p for k,p in files.items()}|{'HHI/PACKAGE-SHA256SUMS':checks.encode()})
media={}
allcases={k:p for tag,k,n,p in combine.inventory()}
for v in rows(doc/'s10_points.csv')+rows(doc/'market.csv'):
    k,meth=v['case'],v['name']
    if meth not in ('Current','E85-M','s3_synth','s8_fused_hi','s9_pressure','s9_adaptive','s10_pair','s10_range','s10_pairLite','s10_metadata'):continue
    p=allcases[k]/'input.bin' if meth=='Current' else r/('rows' if meth=='E85-M' else meth)/k/'stream.bin'
    assert p.is_file()and sha(p)==v['sha256']and p.stat().st_size*8==int(v['file_bits']),(k,meth,p)
    media[f'E9-S10-streams/{k}/{meth}.bin']=p
assert len(media)==450
pack('E9-S10-streams-local',media)
(z/'SHA256SUMS-S10').write_text(''.join(out))
