"""Frozen crosschecks on untouched positions and historical B. Never used for tuning."""
from native104 import *
import observe104,probe104
import numpy as np
def manifest(bench):
    if bench=='B':
        items=list(sources(['classB','freshB']))
        original={u['case']:u for u in rows(OLD/'docs/experiments/results/atg_e9_20261217/part11/s17_points.csv')if u['name']=='Current'}
        checks=baseline()
        assert len(items)==12
        res=[]
        for sc,k,n,p in items:
            z=original[k]
            assert z['sha256']==sha(p/'input.bin') and z['scope']in ['B3','B8'] and n==int(z['frames'])
            res.append(dict(z,frames=n,recon=checks[k],parent=p))
        return res
    assert bench=='new'
    z=rows(R/'independent/Current_points.csv')
    assert len(z)==8
    return [dict(x,scope='new3',frames=3,parent=R/'independent/Current'/x['case'])for x in z]
def traces(bench,dest,refs):
    def gather(z):
        k=z['case'];n=z['frames'];p=z['parent']
        if bench=='B':
            observe104.collect(('test',k,n,p))
        else:
            path=R/'trace'/k;path.mkdir(exist_ok=True,parents=True)
            if not (path/'input.bin').is_file():(path/'input.bin').symlink_to(p/'stream.bin')
            assert sha(path/'input.bin')==z['sha256']
            with tempfile.TemporaryDirectory(dir=path)as tmp:
                s,_,_=exec_checked([observe104.app,'-b',path/'input.bin'],path,env=dict(clean(),E10_CAPTURE=tmp))
                md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
                assert len(md)==n
                for i in range(n):
                    a=np.fromfile(P(tmp)/f'{i}.nodes','u1').reshape(-1,400)
                    a[:,:112].copy().tofile(path/f'{i}.nodes')
                    shutil.copyfile(P(tmp)/f'{i}.events',path/f'{i}.events')
            write(path/'ready.json',json.dumps(dict(md5=md)))
            z['parent']=p=path
        probe104.collect(('test',k,n,p))
    with futures.ThreadPoolExecutor(2)as ex:list(ex.map(gather,refs))
    jobs=''.join("new "+z['case']+" "+str(z['frames'])+" "+str(z['parent'])+'\n'for z in refs)
    for path,location in [('historic',R/'trace'),('bounded',R/'quad/trace')]:
        w=dest/path;w.mkdir(exist_ok=True)
        if not(w/'trace').exists():(w/'trace').symlink_to(location,target_is_directory=True)
        write(w/'files.txt',jobs)
    if bench=='new':
        compile_cpp('reference104')
        subprocess.run([R/'reference104',dest/'historic'],check=True)
    for z in refs:
        path=z['parent'];n=z['frames'];orig=(path/'input.bin').read_bytes()
        assert rewrite(orig,path,path,n)[0]==orig and int(z['bits'])==count(orig)
def check(bench,tags):
    refs=manifest(bench)
    dest=R/('transferB'if bench=='B'else'cross')
    dest.mkdir(exist_ok=True)
    assert (R/'independent/freeze_L1.json').exists()
    info={}
    for t in tags:
        base=R2 if t=='W1'else R3 if t=='E2'else R
        info[t]=json.loads((base/t/'version.json').read_text())
        if base==R:
            assert len(rows(R/t/'decoded.csv'))==48
            v=info[t]
            stats=next(x for x in rows(base/v['phase']/'ce/means.csv')if x['method']==v['model'] and x['category']=='CE')
            assert int(stats['wins'])==7 and float(stats['bd_611_pct'])<0
    proof={'programs':info,'scope':bench,'current':{z['case']:z['sha256']for z in refs},'locked':sha(R/'independent/freeze_L1.json')}
    seal=dest/'seal.json'
    assert not seal.exists()or json.loads(seal.read_text())==proof
    write(seal,json.dumps(proof,indent=1));sync()
    traces(bench,dest,refs)
    cols=['scope','case','title','category','start','frames','qp','name','bits','file_bits','sha256','rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']
    points=[dict({k:z[k]for k in cols},status='original_current')for z in refs];records=[]
    for tag in tags:
        hist=tag in ['W1','E2'];base=R2 if tag=='W1'else R3 if tag=='E2'else R
        src=dest/('historic'if hist else 'bounded')
        folder=src/tag;folder.mkdir(exist_ok=True)
        v=info[tag];nm=v['model']
        if not (folder/nm).exists():(folder/nm).symlink_to(base/v['phase']/nm,target_is_directory=True)
        write(folder/'order.txt',nm+(' 2\n' if tag=='W1'else' 4\n'))
        exe=R3/'prefix103' if tag=='W1'else R/'fixed104'
        subprocess.run([exe,src,'new',tag],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        dec=base/'versions'/tag/'DecoderApp'
        assert sha(dec)==json.loads((dec.parent/'identity.json').read_text())['apps']['DecoderApp']
        for row in refs:
            k=row['case'];n=row['frames'];p=row['parent']
            f=folder/'streams'/nm/k
            blob=signal(rewrite((p/'input.bin').read_bytes(),p,f,n)[0],v['sps'])
            bit=f/'stream.bin';bit.write_bytes(blob)
            q=decode(tag,dec,-1 if hist else 1,bit,dest/'decoded'/tag/k,k,n,p,row['recon'])
            records.append(dict(tag=tag,**q))
            b=count(blob)
            points.append(dict({t:row[t]for t in cols if t not in ('name','sha256','bits','file_bits','rate_kbps')},name=tag,sha256=sha(bit),bits=b,file_bits=len(blob)*8,rate_kbps=float(row['rate_kbps'])*b/int(row['bits']),status='replay_decoded'))
        print(bench,tag,'decode checked',flush=True);sync()
    pts={(x['title'],x['name'],int(x['qp'])):x for x in points}
    scores=[curve(pts,t,ref,tag)for t in sorted(set(x['title']for x in points))for ref in ('Current','E2','W1')for tag in tags if tag!=ref and (ref=='Current'or tag not in ['E2','W1'])]
    assert len(records)==len(refs)*len(tags) and max(x['gap']for x in scores)<1.e-8
    dump(dest/'points.csv',points);dump(dest/'curves.csv',scores);dump(dest/'decoded.csv',records)
    print(bench,len(records),'streams',sum(x['md5']for x in records),'frames');sync()
if __name__=='__main__':
    tags=['E2','W1','L1','L3','K2','M1','M2','M4']
    for i in range(1000):
        if all((R/t/'decoded.csv').exists()for t in tags[2:]):break
        time.sleep(2)
    for bench in sys.argv[1:]:
        dest=R/('transferB'if bench=='B'else'cross')
        if not (dest/'decoded.csv').exists() or len(rows(dest/'decoded.csv'))!=(96 if bench=='B'else 64):check(bench,tags)

