from driver11 import *
import numpy as np
project=R/'probe'
anchors={x['case']:x for x in rows(R/'cases.csv')if x['scope']not in FITTING}
def record(case):
    sc,k,n,p=case
    dest=R/'stamps'/k
    dest.mkdir(exist_ok=True,parents=True)
    j=dest/'ready.json';table=dest/'marks.bin';app=project/'DecoderApp'
    v=read_valid(j)
    if v and v['raw']==sha(p/'input.bin')and v['app']==sha(app)and v['marks']==sha(table):return v
    assert sha(app)==json.loads((project/'sha.json').read_text())['DecoderApp']
    log,_,_=exec_checked([app,'-b',p/'input.bin'],dest,env=dict(clean(),E11_CAPTURE=str(table)))
    md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',log)
    assert len(md)==n and md==json.loads((p/'ready.json').read_text())['md5']
    z=np.fromfile(table,np.dtype([('id','<u8'),('f','<i4',12)]));assert table.stat().st_size==56*len(z)>0
    a=z['f'];mask=(a[:,2]==1)&(a[:,3]>0)&(a[:,10]==0)&(a[:,11]==0)
    y=a[mask];ep=np.maximum(y[:,5]-y[:,3],0)
    v=dict(case=k,frames=n,bits=int(anchors[k]['bits']),raw=sha(p/'input.bin'),app=sha(app),marks=sha(table),tus=len(z),channels=len(y),dq0=int((a[:,2]==0).sum()),dq1=int((a[:,2]==1).sum()),dq2=int((a[:,2]==2).sum()),signs=int(a[:,4].sum()),inside=int(y[:,5].sum()),eligible=int((ep>=1).sum()),pair=int((ep>=2).sum()),triple=int((ep>=3).sum()),quad=int((ep>=4).sum()),tail=int(ep.sum()),regular=int(np.minimum(y[:,5],y[:,3]).sum()),outside=int((y[:,4]-y[:,5]).sum()))
    write(j,json.dumps(v));sync();print('captured',k,v['eligible'],v['bits'],flush=True);return v
def match(arg):
    case,core=arg
    sc,k,n,p=case;assert sc=='main'
    home=R/'probe_run'/k;mark=home/'checked.json'
    with (R/('point-'+k+'.lock')).open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        data=read_valid(mark)
        if data:
            assert sha(home/'stream.bin')==data['stream']==sha(p/'input.bin')and data['prices']==sha(home/'pricing.bin')
            return data
        exe=project/'EncoderApp';assert sha(exe)==json.loads((project/'sha.json').read_text())['EncoderApp']
        args,meta,fps=params(home,exe,anchors[k])
        launch(home,args,{'E11_TARGET':str(R/'stamps'/k/'marks.bin')},core,meta)
        v=home/'stream.bin'
        assert v.read_bytes()==(p/'input.bin').read_bytes()and sha(home/'rec.yuv')==baseline()[k]
        h,psnr,cpu=summary_ts(home/'encode.log',n,v.read_bytes(),fps)
        assert all(float(x)==float(rows0)for x,rows0 in zip(psnr,[next(t for t in rows(R/'reference.csv')if t['case']==k)[f'psnr_{c}_db']for c in 'yuv']))
        data=dict(case=k,stream=sha(v),recon=sha(home/'rec.yuv'),prices=sha(home/'pricing.bin'),observations=(home/'pricing.bin').stat().st_size//80)
        assert (home/'pricing.bin').stat().st_size==80*data['observations'] and data['observations']>0
        write(mark,json.dumps(data));sync();print('matched',data,flush=True);return data
def run():
    for _ in range(400):
        if(project/'sha.json').exists():break
        time.sleep(2)
    assert(project/'sha.json').exists()
    pts=[x for x in sources(DEV)if x[1].endswith(('27','37'))]
    for t in pts:record(t)
    with futures.ThreadPoolExecutor(4)as pool:
        running=[pool.submit(match,arg)for arg in zip(pts,[0,2,6,8])]
        with futures.ThreadPoolExecutor(2)as dec:
            allx=list(dec.map(record,sources(DEV+PRIMARY+CHECK)))
            assert len(allx)==48
            dump(R/'marks.csv',allx);sync()
        parts=[x.result()for x in running]
        dump(R/'matched.csv',parts);sync()
if __name__=='__main__':run()

