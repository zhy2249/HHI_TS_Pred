from trees import *
import zipfile,re,csv
def package():
 entry=['CMakeLists.txt','CMakePresets.json','Makefile','COPYING','source','cfg','thirdparty','cmake','models','scripts','tests']
 files=[]
 for n in entry:
    p=H/n
    if p.is_file():files.append(P(n))
    else:files+=[f.relative_to(H)for f in sorted(p.rglob('*'))if f.is_file()]
 orig=X/'prod3'
 assert len(files)==len(set(files))and not any(f.suffix in ('.bin','.pyc','.o','.a','.cmt','.yuv','.log','.exe')for f in files)
 assert not any((H/f).is_symlink()for f in files)
 for f in files:
    if f.suffix in ['.h','.cpp','.inl','.txt','.py','.md']and b'/home/zhy/'in (H/f).read_bytes():raise ValueError(f)
 with zipfile.ZipFile(B/'e10-mixed/source.zip')as z:
    assert sha(B/'e10-mixed/source.zip')=='39c60a7c460e388ed43f1ab8623e28d58d2223267da735524d6552958e22da71'
    srcs=set(P(n)for n in z.namelist()if not n.endswith('/'))
    assert srcs<=set(files)
    for f in srcs:assert z.read(str(f))==(orig/f).read_bytes()
 diff=[f for f in files if not (orig/f).exists()or sha(H/f)!=sha(orig/f)]
 assert all(f.parts[0]=='source'or f==P('CMakeLists.txt')for f in diff)
 assert (H/'source/Lib/CommonLib/E10ModelWeights.inl').read_bytes()==(R/'plain.inl').read_bytes()
 assert '#define JVET_BJUT_ATG_E10 3' in (H/'source/Lib/CommonLib/TypeDef.h').read_text()
 def emit(target,items,prefix):
    tab=W.parent/target
    if not tab.exists():
        with zipfile.ZipFile(tab,'x',zipfile.ZIP_DEFLATED,compresslevel=7)as z:
            for f in items:z.write(H/f,prefix+str(f))
    with zipfile.ZipFile(tab)as z:
        assert z.testzip()==None and len(items)==len(z.namelist())
        for f in items:assert z.read(prefix+str(f))==(H/f).read_bytes()
    print(tab.name,len(items),sha(tab),flush=True)
    return tab
 whole=emit('CabacModelTraining-HHI.zip',files,'HHI/')
 patch=emit('CabacModelTraining-M1-patch.zip',diff,'')
 with open('changes.csv','w')as f:
    writer=csv.writer(f,lineterminator='\n');writer.writerow(['file','before','after'])
    for q in diff:writer.writerow([q,sha(orig/q)if (orig/q).exists()else 'new',sha(H/q)])
 save(R/'artifact.json',{z.name:dict(hash=sha(z),length=z.stat().st_size)for z in [whole,patch]})
 # Overlay the incremental package on the verified M1 source tree and compare all build inputs.
 with zipfile.ZipFile(patch)as p:
    for file in files:
        b=p.read(str(file))if str(file)in p.namelist()else(orig/file).read_bytes()
        assert b==(H/file).read_bytes()
 out=R/'clean'
 if not out.exists():
    with zipfile.ZipFile(whole)as z:z.extractall(out)
 print('overlay verified',len(files))
if __name__=='__main__':package()
