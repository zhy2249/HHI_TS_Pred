"""Post-freeze comparison of W1, C1 and D1 on identical new positions. Not used for selection."""
from core103 import *
from observe103 import app
import numpy as np
w=R/'cross'
w.mkdir(exist_ok=True)
refs=rows(R/'independent/Current_points.csv')
jobs=[]
for row in refs:
    k=row['case'];v=R/'independent/Current'/k
    assert sha(v/'stream.bin')==row['sha256']
    folder=w/'trace'/k;folder.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        s,_,_=exec_checked([app,'-b',v/'stream.bin'],folder,env=dict(clean(),E10_CAPTURE=tmp))
        md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)
        assert len(md)==3
        for i in range(3):
            a=np.fromfile(P(tmp)/f'{i}.nodes','u1').reshape(-1,400)
            a[:,:112].copy().tofile(folder/f'{i}.nodes')
            shutil.copyfile(P(tmp)/f'{i}.events',folder/f'{i}.events')
    write(folder/'ready.json',json.dumps(dict(md5=md)))
    jobs.append(f'new {k} 3 {folder}\n')
write(w/'files.txt',''.join(jobs))
compile_cpp('reference103');subprocess.run([R/'reference103',w],check=True)
for rec in refs:
    folder=w/'trace'/rec['case']
    blob=(R/'independent/Current'/rec['case']/'stream.bin').read_bytes()
    assert rewrite(blob,folder,folder,3)[0]==blob
table=[]
def fields(x):
    return {k:x[k]for k in ('case','title','start','frames','qp','category','name','bits','file_bits','sha256','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','status')}
for row in refs:table.append(dict(scope='new3',**fields(row)))
for tag,engine,enabled in [('W1','prefix103',2),('C1','strict_replay',4),('D1','price_replay',4)]:
    meta=R2 if tag=='W1'else R
    info=json.loads((meta/tag/'version.json').read_text())
    src=meta/info['phase']/info['model'];folder=w/tag
    dst=folder/info['model']
    folder.mkdir(exist_ok=True)
    if not dst.exists():dst.symlink_to(src,target_is_directory=True)
    write(folder/'order.txt',info['model']+' '+str(enabled)+'\n')
    if engine=='prefix103':compile_cpp(engine)
    subprocess.run([R/engine,w,'new',tag],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
    for row in refs:
        k=row['case'];old=w/'trace'/k
        ref=(R/'independent/Current'/k/'stream.bin').read_bytes()
        f=folder/'streams'/info['model']/k
        blob=signal(rewrite(ref,old,f,3)[0],info['sps'])
        bit=f/'stream.bin';bit.write_bytes(blob)
        dec=meta/'versions'/tag/'DecoderApp'
        assert sha(dec)==json.loads((dec.parent/'identity.json').read_text())['apps']['DecoderApp']
        data=decode(tag,dec,-1 if tag=='W1'else 1,bit,w/'decoded'/tag/k,k,3,old,row['recon'])
        b=count(blob);proof=dict(scope='new3',**fields(row))
        proof.update(name=tag,sha256=sha(bit),bits=b,file_bits=len(blob)*8,rate_kbps=float(row['rate_kbps'])*b/int(row['bits']),status='postfreeze_replay_checked')
        table.append(proof)
    print('decoded',tag)
summarize(table,w/'cross',[(v,'W1')for v in ('C1','D1')])
print('completed',len(table));sync()
