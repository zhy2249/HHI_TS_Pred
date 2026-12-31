from light7 import *
import package7
from package7 import mkzip
import difflib,zipfile
def pack():
 h=L2
 base=set(subprocess.check_output(['git','-C',str(proj),'ls-tree','-r','--name-only','HEAD','source']).decode().splitlines())
 files=sorted((str(p.relative_to(h)),p)for p in h.rglob('*')if p.relative_to(h).parts[0]not in ['lib','bin','build']and p.is_file()and str(p.relative_to(h))!='source/Lib/CommonLib/version.h')
 source=[(k,p)for k,p in files if k.startswith('source/')]
 assert {k for k,_ in source}==base
 diff='';changes=[]
 for k,p in files:
    r=e_base/k
    if k in base:assert sha(proj/k)==sha(r)
    if sha(r)==sha(p):continue
    patch=''.join(difflib.unified_diff(r.read_text().splitlines(keepends=True),p.read_text().splitlines(keepends=True),fromfile='a/'+k,tofile='b/'+k))
    diff+=patch
    changes.append(dict(file=k,lines_added=sum(a.startswith('+')for a in patch.splitlines()[2:]),lines_removed=sum(a.startswith('-')for a in patch.splitlines()[2:]),original=sha(r),current=sha(p)))
 assert len(changes)==7,changes
 write('changesC2.csv',changes);synced(deploy/'TQ7-C2.patch',diff)
 with tempfile.TemporaryDirectory(dir=f)as tmp:
    for t in changes:
        out=P(tmp)/t['file'];out.parent.mkdir(exist_ok=True,parents=True);shutil.copy(e_base/t['file'],out)
    subprocess.run(['patch','-p1','-s','-i',str(deploy/'TQ7-C2.patch')],cwd=tmp,check=True)
    for t in changes:assert sha(P(tmp)/t['file'])==t['current']
 bundles=[mkzip('TQ7-C2-source.zip',source),mkzip('TQ7-C2-HHI.zip',[('HHI/'+n,p)for n,p in files])]
 save(f/'bundleC2.json',dict(archives=bundles,original='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',patch=sha(deploy/'TQ7-C2.patch'),goal=sha(deploy/'TQ7.md'),lock=sha(f/'fixedC2.sha')))
 table=csvread('programs.csv')
 for exe in ['EncoderApp','DecoderApp','DecoderAnalyserApp','CabacTraining']:
    p=h/'bin/release'/exe
    a=subprocess.check_output(['size',str(p)]).decode().splitlines()[1].split()
    table.append(dict(mode='C2',executable=exe,bytes=p.stat().st_size,text=a[0],data=a[1],bss=a[2],sha=sha(p),macros=sha(h/'source/Lib/CommonLib/TypeDef.h')))
 write('allprograms.csv',table)
if __name__=='__main__':pack()
