from fresh104 import *
import fcntl
out=R/'price'
os.environ['E4_INTERVAL']='73'
def expected(a,tag):
    return sha(R/tag/'streams'/roster(tag)[1]/a['case']/'stream.bin')
def dev(record):
    seq=W/'cfg/per-sequence'/(record['title']+'.cfg')
    src=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    val=lambda k:int(re.search(k+r'\s*:\s*(\d+)',seq.read_text())[1])
    assert val('InputBitDepth')==8 and val('InputChromaFormat')==420
    stride=val('SourceWidth')*val('SourceHeight')*3//2
    with src.open('rb')as fp:
        fp.seek(record['start']*stride);plain=fp.read(3*stride)
    assert len(plain)==3*stride
    record.update(samples=hashlib.sha256(plain).hexdigest(),sequence=sha(seq),cfg=json.loads((R/'identity.json').read_text())['cfg'])
    return record
def run(pair):
    tag,record=pair
    pol=record['pricing']
    label=tag+'R'+str(pol)
    name,k,qp=record['title'],record['case'],record['qp']
    start,n,core=record['start'],record['frames'],record['cpu_id']
    prog=REF if tag=='Current'else R/'versions'/tag
    mode=0 if tag=='Current'else 1
    if tag!='Current':
        for wait in range(240):
            if (prog/'identity.json').exists()and (R/tag/'smoke.csv').exists():break
            time.sleep(3)
    for app in ['EncoderApp','DecoderApp']:
        if tag=='Current':assert sha(prog/app)==json.loads((R/'identity.json').read_text())['reference'][app]
        else:checkapp(tag,app)
    cfg=W/'cfg/encoder_lowdelay_nx2High.cfg';seq=W/'cfg/per-sequence'/f'{name}.cfg'
    src=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    assert sha(cfg)==record['cfg'] and sha(seq)==record['sequence']
    dest=out/label/k;dest.mkdir(exist_ok=True,parents=True)
    bit=dest/'stream.bin';rec=dest/'verified.json'
    if rec.is_file():
        data=json.loads(rec.read_text())
        assert data['encoder']==sha(prog/'EncoderApp')and data['decoder']==sha(prog/'DecoderApp')and data['sha256']==sha(bit)
        return data
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        enc=dest/'rec.yuv';dec=P(tmp)/'dec.yuv'
        args=['taskset','-c',core,prog/'EncoderApp','-c',cfg,'-c',seq,'-i',src,'-fs',start,'-f',n,'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
        print(time.asctime(),'start',tag,k,flush=True)
        reuse=False
        # Only the approved video binary and these video assets run in the checkpoint process.
        env=dict(USER=os.environ['USER'],HOME=str(P.home()),PATH='/usr/bin:/bin',LANG='C',HHI_ATG_E104_RDO=str(pol),DMTCP_GZIP='1')
        log=dest/'encode.log'
        cli=[str(k)for k in args[3:]]
        conf=dict(pricing=pol,id=sha(prog/'EncoderApp'),raw=record['samples'],app=cli)
        meta=dest/'runplan.json'
        if meta.exists():assert json.loads(meta.read_text())==conf
        else:write(meta,json.dumps(conf))
        if not log.exists()or 'Total Time:' not in log.read_text(errors='ignore'):
            images=list(dest.glob('ckpt_EncoderApp_*.dmtcp'))
            assert len(images)<=1
            opt=['--new-coordinator','--ckptdir',dest,'--interval','0']
            cmd=([tools/'dmtcp_restart',*opt,images[0]] if images else [tools/'dmtcp_launch',*opt,'--gzip','/bin/bash','-c','log=$1; shift; exec "$@" > "$log" 2>&1','encoder',log,*cli])
            print('resume'if images else 'starting',tag,k,flush=True)
            os.sched_setaffinity(0,{core+int(os.environ.get('E104_LANE',0))})
            with (dest/'guard.log').open('ab')as fp:guarded(cmd,env,dest,dest,tools,fp)
        s=log.read_text()
        assert f'E10.4 split pricing={pol}\n' in s
        if pol<=1:
            assert sha(bit)==expected(record,tag)
        cpu=rss=''
        shutil.copyfile(log,dest/'encoder.log')
        if tag!='Current':assert f'revision={tag} profile={mode}\n'in s
        check=official_summary if tag=='Current' else checked_summary
        a,psnr,seconds=check(dest/'encoder.log',n,bit.read_bytes(),30 if name=='RaceHorsesC'else 60)
        s,dcpu,drss=exec_checked(['taskset','-c',core,prog/'DecoderApp','-b',bit,'-o',dec],dest)
        if tag!='Current':assert f'E10.4 decoder revision={tag} profile={mode}\n'in s
        md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
        assert len(md)==n and md==[z[-1]for z in a]and (reuse or enc.read_bytes()==dec.read_bytes())
        b=count(bit.read_bytes())
        data=dict(record,scope='native3',name=label,profile=mode,bits=b,file_bits=bit.stat().st_size*8,sha256=sha(bit),rate_kbps=b*(30 if name=='RaceHorsesC'else 60)/n/1000,psnr_y_db=psnr[0],psnr_u_db=psnr[1],psnr_v_db=psnr[2],encoder=sha(prog/'EncoderApp'),decoder=sha(prog/'DecoderApp'),enc_sec=seconds,enc_cpu=cpu,enc_rss=rss,dec_cpu=dcpu,dec_rss=drss,md5=len(md),recon=sha(dec),encoder_recon=sha(enc) if not reuse else "",decoder_recon=sha(dec),check="hash_SEI"if reuse else "hash_SEI+samples",status='native_checkpoint')
        data.update(frame_md5=md,continued=bool(images)if 'images'in locals()else None)
        if pol<=1:assert sha(dec)==baseline()[k]
        if pol==1:
            lines=[dict(re.findall(r'(\w+)=([\d.-]+)',x))for x in log.read_text().splitlines()if x.startswith('E104Audit ')]
            assert len(lines)>=2,lines
            dump(dest/'shadow.csv',[dict(case=k,**x)for x in lines])
        write(rec,json.dumps(data,indent=2))
        print(time.asctime(),'verified',tag,k,flush=True);sync()
        return data



def steps(tag,prices,scope):
    assert scope in ('main','hold')
    work=[]
    for p in prices:
        mode=int(p[0]);qps=[int(p[i:i+2])for i in range(1,len(p),2)]or[22,27,32,37]
        assert mode in [0,1,2,3,4]
        for sc,k,n,_ in sources([scope]):
            qp=int(k.split('q')[-1])
            if qp not in qps:continue
            name=k.split('_')[1];start=int(k.split('_')[2][1:])
            assert name in ['RaceHorsesC','FourPeople'] and n==3
            t=dev(dict(case=k,title=name,start=start,frames=n,qp=qp,category='E'if name=='FourPeople'else'C',pricing=mode))
            work.append(t)
    return work
def launch(tag,prices,scope):
    out.mkdir(exist_ok=True)
    work=steps(tag,prices,scope)
    for _ in range(400):
        if (R/tag/'smoke.csv').exists():break
        time.sleep(3)
    assert (R/tag/'smoke.csv').exists()
    def one(t):
        core=t['cpu_id']
        dest=out/(tag+'R'+str(t['pricing']))/t['case']
        os.sched_setaffinity(0,{core})
        with (out/f"{dest.parent.name}-{dest.name}.lock").open('a')as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            try:return run((tag,t))
            except subprocess.CalledProcessError:
                if (dest/'verified.json').is_file()or not list(dest.glob('ckpt_EncoderApp_*.dmtcp')):raise
                for x in P('/proc').glob('[0-9]*/cwd'):
                    try:assert x.resolve()!=dest
                    except OSError:pass
                backup=R/'checkpoint-failure'/(dest.parent.name+'-'+dest.name+'-'+str(time.time_ns()))
                backup.parent.mkdir(exist_ok=True);dest.rename(backup)
                print('retry failed checkpoint',dest,flush=True)
                return run((tag,t))
    lanes=list(map(int,os.getenv('PRICELANES','0,2,4,6,8,10').split(',')))
    for j,t in enumerate(work):
        t['cpu_id']=lanes[j%len(lanes)]
    def lane(core):
        return [one(t)for t in work if t['cpu_id']==core]
    with futures.ThreadPoolExecutor(len(lanes))as pool:a=sum(pool.map(lane,lanes),[])
    assert len(a)==len(work)>0
    dump(out/(tag+'-'+scope+'-'+'_'.join(prices)+'.csv'),a)
    print('verified',tag,len(a));sync()
if __name__=='__main__':launch(sys.argv[1],sys.argv[3:],sys.argv[2])



