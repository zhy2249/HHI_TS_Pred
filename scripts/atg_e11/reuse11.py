from records11 import *
from native11 import *
import numpy as np,probe104
def collect(data):
    # This routine only writes below side/. The E10.4 observation and replay programs are read-only.
    side=R/'side';g=side/'quad';app=R10/'observe/Observer'
    g.mkdir(parents=True,exist_ok=True)
    probe104.R=side;probe104.root=g
    shutil.copyfile(R4/'quad/observe.sha',g/'observe.sha')
    summary=[];jobs=[]
    for z in data:
        k=z['case'];n=int(z['frames']);assert n==3
        path=side/'trace'/k;path.mkdir(exist_ok=True,parents=True)
        stream=R/'native/Q3'/k/'stream.bin'
        assert sha(stream)==z['sha256']
        shutil.copyfile(stream,path/'input.bin')
        with tempfile.TemporaryDirectory(dir=path)as tmp:
            s,_,_=exec_checked([app,'-b',path/'input.bin'],path,env=dict(clean(),E10_CAPTURE=tmp))
            md=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s);assert len(md)==n
            for i in range(n):
                a=np.fromfile(P(tmp)/f'{i}.nodes','u1').reshape(-1,400)
                a[:,:112].copy().tofile(path/f'{i}.nodes')
                shutil.copyfile(P(tmp)/f'{i}.events',path/f'{i}.events')
            write(path/'ready.json',json.dumps(dict(md5=md)))
        probe104.collect(('test',k,n,path))
        jobs.append(f'new {k} {n} {path}\n')
    for k in [side,g]:write(k/'files.txt',''.join(jobs))
    subprocess.run([R4/'reference104',side],cwd=side,check=True)
    for z in data:
        path=side/'trace'/z['case'];s=(path/'input.bin').read_bytes()
        assert count(s)==int(z['bits']) and rewrite(s,path,path,3)[0]==s
    keep=[project(x,scope='CE3')for x in data]
    for tag in ['K2','W1','M4','H1']:
        ref=R2 if tag=='W1'else R if tag=='H1'else R4
        v=json.loads((ref/tag/'version.json').read_text());model=v['model']
        src=side if tag=='W1'else g
        folder=src/tag;folder.mkdir(exist_ok=True)
        if tag=='H1':
            write(folder/'order.txt','physical 15\n')
            engine=[R/'physical11',g,'new','side/quad/H1',R]
        else:
            if not (folder/model).exists():(folder/model).symlink_to(ref/v['phase']/model,target_is_directory=True)
            write(folder/'order.txt',model+(' 2\n' if tag=='W1'else' 4\n'))
            engine=[R3/'prefix103'if tag=='W1'else R4/'fixed104',src,'new',tag]
        subprocess.run(engine,cwd=side,env=dict(clean(),OMP_NUM_THREADS='1'),check=True)
        dec=ref/'versions'/tag/'DecoderApp'
        assert sha(dec)==json.loads((dec.parent/'identity.json').read_text())['apps']['DecoderApp']
        regular=rows(ref/v['phase']/'dev/points.csv')
        audit={x['case']:x for x in rows(ref/tag/'decoded.csv')}
        for z in data:
            k=z['case'];p=side/'trace'/k;f=folder/'streams'/model/k
            base,=[x for x in regular if x['case']==k and x['name']==model]
            assert base['sha256']==audit[k]['input'] and audit[k]['samples']==z['current_samples']
            keep.append(project(base,scope='CE3',alias=tag,status='original_path_verified'))
            bit=f/'stream.bin';v0=signal(rewrite((p/'input.bin').read_bytes(),p,f,3)[0],v['sps'])
            bit.write_bytes(v0)
            u=decode(tag,dec,-1,bit,side/'decoded'/tag/k,k,3,p,z['samples'])
            summary.append(dict(tag=tag,**u))
            t=project(z,scope='CE3',alias=tag+'+Q3',status='closed_path_replay_with_decode')
            t.update(sha256=sha(bit),rate_kbps=count(v0)*float(z['rate_kbps'])/int(z['bits']),bits=count(v0),file_bits=len(v0)*8)
            if tag=='H1':
                other=R/'native/H2'/k
                assert sha(other/'stream.bin')==sha(bit),k
                t['status']='native_and_replay_identical'
            keep.append(t)
        print('priced and decoded',tag,len(data),flush=True);sync()
    keep+=[project(t)for t in rows(R/'Orbit/dev/points.csv')if t['name']=='Current']
    base=['K2','W1','M4','H1']
    matrix(trials,keep,[('Current',x)for x in ['Q3']+base+[t+'+Q3'for t in base]]+[(t,t+'+Q3')for t in base]+[('Q3','H1+Q3')],'reuse_')
    dump(trials/'reuse_decoded.csv',summary);sync()
if __name__=='__main__':
    path=R/'native/H2_main_all_1_3_points.csv'
    while not path.is_file():time.sleep(3)
    a=rows(path);assert len(a)==16
    pick(path,trials/'active.csv')
    collect([z for z in a if z['name']=='Q3'])
    write(R/'side/reuse.ok',sha(trials/'reuse_decoded.csv'));sync()


