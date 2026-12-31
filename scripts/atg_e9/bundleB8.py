"""Local independent check package. Do not stage any model sources or test streams."""
from common_report import *
import zipfile,shutil,stat
part=outD/'part6'
dest=r/'reviewB8'
dest.mkdir(exist_ok=True)
art=r/'release'
def create():
    source=art/'E9-S10-HHI.zip'
    assert sha(source)=='53318847612f6b26fc0cbcdc556bad2bfbc81cf4b2f10ae5fbfa4cd1fba4a716'
    with zipfile.ZipFile(source,'r')as z:
        for v in z.infolist():
            assert not v.filename.startswith('/')and v.filename.startswith('HHI/')and '..'not in Path(v.filename).parts
            p=dest/v.filename
            if not p.exists()or p.read_bytes()!=z.read(v):
                z.extract(v,dest);p.chmod(stat.S_IMODE(v.external_attr>>16))
    cp(t/'verify_family.py',dest/'verify_family.py')
    for f in (part/'B8').glob('*.csv'):cp(f,dest/'evidence/B8'/f.name)
    for v in rows(part/'B8/ritual_points.csv'):
        key=v['case'];folder=v['source'].split('/')[1]
        src0=r/'fresh'/key/'stream.bin'if v['name']=='Current'else r/folder/key/'stream.bin'
        assert sha(src0)==v['sha256']
        cp(src0,dest/'streams'/key/(v['name']+'.bin'))
    assert len(list((dest/'streams').glob('*/*.bin')))==80
    print('assembled',flush=True)
    subprocess.run(['sync','-f',r],check=True)
def test():
    create()
    cmd0=['python3','verify_family.py','--decoder',str(r/'QA/S10/HHI/bin/release/DecoderApp'),'--output',str(r/'crossB8'),'--jobs','3']
    subprocess.run(cmd0,cwd=dest,check=True,env=dict(clean(),PYTHONPATH='',PYTHONDONTWRITEBYTECODE='1'))
    summary=r/'crossB8'/sha(r/'QA/S10/HHI/bin/release/DecoderApp')/'native.csv'
    assert len(rows(summary))==80
    cp(summary,part/'B8/single_decoder.csv')
    subprocess.run(['sync','-f',r],check=True)
def pack():
    create()
    files=['verify_family.py','README.md','E9-B8.pdf']
    for k in ('HHI','evidence','streams'):files+=[str(f.relative_to(dest))for f in sorted((dest/k).rglob('*'))if f.is_file()]
    assert len(files)==len(set(files))and not [h for h in files if '/build/'in h or '__pycache__'in h]
    assert len([p for p in files if p.endswith('.bin')and p.startswith('streams/')])==80
    sums=dest/'CHECKSUMS'
    sums.write_text(''.join(sha(dest/x)+'  '+x+'\n' for x in sorted(files)))
    name=art/'E9-Independent-B8.zip';z0=name.with_suffix('.part')
    with zipfile.ZipFile(z0,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
        for key in sorted(files+['CHECKSUMS']):
            p=dest/key
            v=zipfile.ZipInfo('E9-B8/'+key,date_time=(2026,12,17,0,0,0))
            v.external_attr=((0o100755 if p.stat().st_mode&0o111 else 0o100644)<<16)
            z.writestr(v,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
    z0.replace(name)
    with zipfile.ZipFile(name,'r')as z:
        assert not z.testzip()
        z.extractall(r/'QA/independent')
    proof=r/'QA/independent/E9-B8'
    subprocess.run(['sha256sum','-c','--quiet','CHECKSUMS'],check=True,cwd=proof)
    subprocess.run(['python3','verify_family.py'],cwd=proof,check=True,env=dict(clean(),PYTHONPATH='',PYTHONDONTWRITEBYTECODE='1'))
    print(sha(name),name.stat().st_size,'verified')
    (art/'SHA256SUMS-B8').write_text(sha(name)+'  '+name.name+'\n')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':
    if sys.argv[1]=='test':test()
    if sys.argv[1]=='pack':pack()
