from prepare7 import *
import zipfile,difflib,os
def mkzip(name,items):
 dst=deploy/name
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for k,p in items:z.write(p,k)
 with zipfile.ZipFile(dst)as z:
    assert len(set(z.namelist()))==len(items)
    assert z.testzip()==None
    for k,p in items:assert z.read(k)==p.read_bytes()
 with dst.open('rb')as fp:os.fsync(fp.fileno())
 r=dict(name=name,files=len(items),bytes=dst.stat().st_size,sha256=sha(dst))
 print(r,flush=True);return r
def package():
 version='source/Lib/CommonLib/version.h'
 base=set(subprocess.check_output(['git','-C',str(proj),'ls-tree','-r','--name-only','HEAD','source']).decode().splitlines())
 files=sorted((str(p.relative_to(app)),p)for p in app.rglob('*')if p.relative_to(app).parts[0] not in ['lib','build','bin'] and p.is_file()and str(p.relative_to(app))!=version)
 assert all(not p.is_symlink()for n,p in files)
 source=[(n,p)for n,p in files if n.startswith('source/')]
 assert {k for k,_ in source}==base|{'source/Lib/CommonLib/TQ7Inverse.inl','source/Lib/CommonLib/TQ7Weights.inl'}
 diff='';changes=[]
 for k,p in files:
    r=e_base/k
    if k in base:assert sha(proj/k)==sha(r)
    if r.exists()and sha(p)==sha(r):continue
    src=r.read_text()if r.exists()else''
    piece=''.join(difflib.unified_diff(src.splitlines(keepends=True),p.read_text().splitlines(keepends=True),fromfile=('a/'+k if r.exists() else '/dev/null'),tofile='b/'+k))
    diff+=piece
    changes.append(dict(file=k,lines_added=sum(a.startswith('+')for a in piece.splitlines()[2:]),lines_removed=sum(a.startswith('-')for a in piece.splitlines()[2:]),original=sha(r)if r.exists()else'',current=sha(p)))
 assert len(changes)==13,changes
 write('changes.csv',changes);synced(deploy/'TQ7.patch',diff)
 with tempfile.TemporaryDirectory(dir=f)as tmp:
    for name,p in files:
        if (e_base/name).exists()and any(t['file']==name for t in changes):
            out=P(tmp)/name;out.parent.mkdir(exist_ok=True,parents=True);shutil.copy(e_base/name,out)
    subprocess.run(['patch','-p1','-s','-i',str(deploy/'TQ7.patch')],cwd=tmp,check=True)
    for t in changes:assert sha(P(tmp)/t['file'])==t['current']
 meta=[mkzip('TQ7-N1-source.zip',source),mkzip('TQ7-N1-HHI.zip',[('HHI/'+n,p)for n,p in files])]
 save(f/'bundle.json',dict(archives=meta,original='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',patch=sha(deploy/'TQ7.patch'),goal=sha(deploy/'TQ7.md'),lock=sha(f/'fixed.sha')))
 table=[]
 for name,d in [('Current',e_base),('off',ctrl),('N1',app)]:
    for exe in ('EncoderApp','DecoderApp','DecoderAnalyserApp','CabacTraining'):
        p=d/'bin/release'/exe
        if not p.exists():assert name=='Current';continue
        a=subprocess.check_output(['size',str(p)]).decode().splitlines()[1].split()
        table.append(dict(mode=name,executable=exe,bytes=p.stat().st_size,text=a[0],data=a[1],bss=a[2],sha=sha(p),macros=sha(d/'source/Lib/CommonLib/TypeDef.h')))
 write('programs.csv',table)
if __name__=='__main__':package()
