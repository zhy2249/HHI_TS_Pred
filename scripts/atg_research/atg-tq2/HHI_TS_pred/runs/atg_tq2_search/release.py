from package import *
from zipfile import ZipFile, ZIP_DEFLATED
from ref import area
def zipcase():
    plan=json.loads((R/'native-plan.json').read_text())
    for p,h in plan['sha'].items():assert sha(P0/p)==h
    files=[p.relative_to(P0) for name in ('source','cfg','thirdparty','tests','models','cmake','scripts') for p in sorted((P0/name).rglob('*'))if p.is_file()]
    files+=[P(k)for k in ('Makefile','CMakeLists.txt','CMakePresets.json','README.md','COPYING')]
    assert not any(q.suffix in ('.o','.yuv','.bin','.log','.pyc')for q in files)
    changed=[]
    for q in files:
        if q.parts[0]!='source':continue
        if not (W/q).exists()or sha(W/q)!=sha(P0/q):
            changed.append(dict(file=str(q),baseline=sha(W/q) if (W/q).exists()else 'new',candidate=sha(P0/q)))
    assert len(changed)==8 and not any('CABAC' in z['file'] for z in changed)
    save(R/'source.csv',changed)
    for src in (True,False):
        dest=W.parent/('TQ2-Z1-source.zip' if src else 'TQ2-Z1-HHI.zip')
        with ZipFile(dest,'w',ZIP_DEFLATED)as z:
            for q in files:
                if not src or q.parts[0]=='source':z.write(P0/q,str(q)if src else 'HHI/'+str(q))
        with ZipFile(dest)as z:
            assert z.testzip() is None
            for file in z.namelist():
                rel=file if src else file[4:]
                assert hashlib.sha256(z.read(file)).hexdigest()==sha(P0/rel)
            print(dest.name,len(z.namelist()),sha(dest),flush=True)
def reference():
    checks=[]
    d=P0/'bin/release/DecoderApp'
    for row in read(R/'native.csv'):
        root=R/'closed'/row['case']
        p,meta=area(row['case'])
        assert sha(p/'input.bin')==row['current_sha']
        assert sha(root/'new.bin')==row['new_sha']and sha(root/'encoded.yuv')==row['enc_rec']==sha(root/'decoded.yuv')==row['dec_rec']
        for tag,f,h in [('original',p/'input.bin',meta['md5']),('Z1',root/'new.bin',[q['md5'] for q in read(root/'frames.csv') if q['method']=='Z1'])]:
            t=subprocess.run([d,'-b',f],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True).stdout.decode(errors='replace')
            import re
            hashes=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',t)
            assert hashes==h and len(hashes)==3 and ('TQ2-Z1 decoder SPS D2B1' in t)==(tag=='Z1')
            checks.append(dict(case=row['case'],tag=tag,frames=len(hashes),hashes_ok=True,stream=sha(f),program=sha(d)))
    save(R/'dec_check.csv',checks)
if __name__=='__main__':reference();zipcase()
