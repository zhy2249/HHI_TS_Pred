from records import *
import zipfile,shutil
doc=P(os.environ['U'])/'docs/experiments'
def package(label,files,top):
 assert len(files)==len(set([key for key,src in files]))
 keys=sorted(files);target=out/(label+'.zip')
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    hashes=[]
    for key,src in keys:
        assert src.is_file() and not src.is_symlink()
        z.write(src,top+'/'+key)
        hashes.append(sha(src)+'  '+key+'\n')
    z.writestr(top+'/SHA256SUMS',''.join(hashes))
 with zipfile.ZipFile(target)as z:
    assert z.testzip()==None
    for key,src in keys:assert z.read(top+'/'+key)==src.read_bytes()
 print(label,len(keys)+1,target.stat().st_size,sha(target),flush=True)
 files=[]
def main_pack():
 assert len((out/'proofs.log').read_text().splitlines())==42
 for w in ['sorryAx','warning:','error:']:assert w not in (out/'proofs.log').read_text()
 proofs=[('lab/'+s,out/'lab'/s)for s in ['TQ8.lean','Shape.lean']]+[(v,out/v)for v in ['proofs.sh','proofs.log']]
 package('TQ8-Lean',proofs+[('README.md',out/'lean_guide.md')],'TQ8-Lean')
 src=proofs+[(s,out/s) for s in ['TQ8.pdf','README.md','scope.md','lock.md','fit.npz','evidence.npz','cosine.npz','verify.py','verification.log']]
 src+=[('lab/'+x.name,x)for x in (out/'lab').glob('*.py')if x.name not in ['pack.py','register.py']]
 src+=[('tables/'+x.name,x)for x in (doc/'results/atg_tq8').iterdir()]
 src+=[('notes/'+x.name,x)for x in (doc/'atg_tq8').glob('*.md')]
 for p in Z.glob('*.csv'):assert (doc/'results/atg_tq8'/p.name).read_bytes()==p.read_bytes()
 package('TQ8-materials',src,'TQ8')
 (out/'TQ8-SHA256.txt').write_text(''.join(sha(out/k)+'  '+k+'\n' for k in ['TQ8.pdf','TQ8-Lean.zip','TQ8-materials.zip']))
if __name__=='__main__':main_pack()
