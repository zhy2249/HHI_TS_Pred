"""Reproducible C/E-only native checks. No long-window re-encodes."""
from common104 import *
import tempfile,resource
def inventory(tag,root=W,apps=None):
    dest=R/'versions'/tag; pack=dest/'HHI'
    dirs=['cfg','source','models','tests','cmake','thirdparty']
    paths=[x for d in dirs for x in (root/d).rglob('*')if x.is_file()]+list((root/'scripts').glob('ts_*test.cpp'))
    paths+=[root/f for f in ['CMakeLists.txt','CMakePresets.json','Makefile','COPYING','README.md']]
    checks=[]
    def put(src,to):
        if to.exists():assert sha(src)==sha(to),to
        else:to.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(src,to)
    for x in sorted(paths):
        rel=x.relative_to(root)
        assert not any(a in str(rel)for a in ['.yuv','.o/','.part','__pycache__','.bin/']),rel
        put(x,pack/rel)
        checks.append(f'{sha(x)}  {rel}\n')
    check=pack/'E104-SHA256SUMS';write(check,''.join(checks))
    identity={'tag':tag,'pack':sha(check),'base':json.loads((R/'identity.json').read_text())['tree'],'apps':{}}
    for a in ['DecoderApp','EncoderApp','DecoderAnalyserApp']:
        put((apps or root/'bin/release')/a,dest/a)
        identity['apps'][a]=sha(dest/a)
    write(dest/'identity.json',json.dumps(identity,indent=2));sync()
    print(tag,len(paths),'saved',identity,flush=True)
def checkapp(tag,role='DecoderApp'):
    f=R/'versions'/tag
    assert sha(f/role)==json.loads((f/'identity.json').read_text())['apps'][role];return f/role
def exec_checked(args,dest,log='decoder.log',env=None):
    with (dest/log).open('wb')as fp:
        p=subprocess.Popen(list(map(str,args)),env=env or clean(),stdout=fp,stderr=fp,cwd=dest)
        _,stat,info=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(stat)
    text=(dest/log).read_text(errors='replace')
    if p.returncode:raise RuntimeError((dest,p.returncode,text[-410:]))
    return text,info.ru_utime+info.ru_stime,info.ru_maxrss
def decode(tag,exe,mode,stream,dest,k,n,p,expectsha=None,rawout=True):
    dest.mkdir(exist_ok=True,parents=True)
    j=dest/'receipt.json'
    if j.exists():
        try:u=json.loads(j.read_text())
        except (ValueError,OSError):u={}
        if u and u['input']==sha(stream) and u['decoder']==sha(exe) and u['md5']==n and u['profile']==mode and (not rawout or u['samples']):
            assert not expectsha or u['samples']==expectsha
            return u
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        raw=P(tmp)/'decoded.yuv'
        args=[exe,'-b',stream]+(['-o',raw] if rawout else [])
        s,cpu,rss=exec_checked(args,dest)
        check=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',s)
        assert len(check)==n and check==json.loads((p/'ready.json').read_text())['md5'],(k,mode,s[-500:])
        if mode>=0:assert f'E10.4 decoder revision={tag} profile={mode}\n' in s,s[:700]
        h=sha(raw)if rawout else ''
        assert not expectsha or h==expectsha,(k,h,expectsha)
        sec=float(re.search(r'Total Time:\s+([0-9.]+) sec',s)[1])
        data=dict(case=k,profile=mode,input=sha(stream),decoder=sha(exe),frames=n,md5=len(check),samples=h,current=expectsha or '',cpu=cpu,reported=sec,rss=rss)
        write(j,json.dumps(data))
        with j.open("rb")as fp:os.fsync(fp.fileno())
        return data
def at(k):
    return next(x for x in sources(DEV+PRIMARY+CHECK)if x[1]==k)
def baseline():
    return {x['case']:x['cur_sha']for x in rows(OLD/'docs/experiments/results/atg_e9_20261217/part11/checks.csv')if x['reference']==sha_ref}
sha_ref=json.loads((R/'identity.json').read_text())['reference']['DecoderApp']
def roster(tag):
    return {j+1:q.split()[0]for j,q in enumerate((R/tag/'order.txt').read_text().splitlines())}
def validate(tag,quick=False,workers=4):
    exe=checkapp(tag);names=roster(tag);ref=baseline()
    plan=[]
    for case in sorted(sources(DEV+PRIMARY+CHECK),key=lambda a:(a[2],a[1].split('_q')[-1]!='37','RaceHorsesC'not in a[1],a[1])):
        sc,k,n,p=case
        assert k in ref
        if quick and k!='lowdelay_RaceHorsesC_s224_f3_q37':continue
        for profile,model in ({0:'Current',**names} if quick else names).items():
            plan.append((case,profile,model))
    def single(row):
        (sc,k,n,p),v,m=row
        stream=R/tag/'streams'/m/k/'stream.bin'if v else p/'input.bin'
        dest=R/tag/'decoded'/m/k
        try:
            out=decode(tag,exe,v,stream,dest,k,n,p,ref[k])
            print('ok',k,v,out['md5'],flush=True)
            return dict(method=m,**out)
        except Exception as x:
            print('ERROR',m,k,str(x)[:410],flush=True)
            if not quick:raise
    with futures.ThreadPoolExecutor(workers) as pool:records=[x for x in pool.map(single,plan)if x]
    assert len(records)==len(plan)and len(plan)>0
    dump(R/tag/('smoke.csv'if quick else 'decoded.csv'),records)
    print(tag,'checked',len(records),sum(t['md5'] for t in records));sync()
def encode(tag,v,k,label,tool=None,default=False):
    sc,k,n,p=at(k)
    assert sc in DEV+CHECK and n<=4
    title=k.split('_')[1];start=int(k.split('_')[2][1:]);qp=int(k.split('_q')[1])
    assert title in TITLES
    exe=tool or checkapp(tag,'EncoderApp')
    dec=checkapp(tag)
    cfg=W/'cfg/encoder_lowdelay_nx2High.cfg';seq=W/'cfg/per-sequence'/(title+'.cfg')
    assert sha(cfg)==json.loads((R/'identity.json').read_text())['cfg']
    raw=next((P.home()/'videos').glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    dest=R/tag/'native'/label/k;dest.mkdir(parents=True,exist_ok=True)
    match=R/tag/'streams'/roster(tag)[v]/k/'stream.bin' if v else p/'input.bin'
    rawsha=baseline()[k]
    status=dest/'verified.json'
    if status.exists():
        u=json.loads(status.read_text())
        assert u['encoder']==sha(exe) and u['decoder']==sha(dec) and u['input']==sha(match)==sha(dest/'stream.bin') and u['samples']==rawsha
        return u
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        stream=dest/'stream.bin';enc=P(tmp)/'encoder.yuv'
        args=[exe,'-c',cfg,'-c',seq,'-i',raw,'-fs',start,'-f',n,'-q',qp,'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',stream,'-o',enc]
        env=clean()if default or tool else dict(clean(),HHI_ATG_E104=str(v))
        write(dest/'request.json',json.dumps(dict(sequence=sha(seq),cfg=sha(cfg),encoder=sha(exe),mode=v,default=default,command=list(map(str,args))),indent=2))
        print(time.asctime(),'encode',tag,label,k,v,flush=True)
        s,cpu,rss=exec_checked(args,dest,'encoder.log',env)
        assert tool or f'revision={tag} profile={v}\n'in s
        assert sha(enc)==rawsha,(dest,'encoder_yuv',sha(enc),rawsha)
        assert stream.read_bytes()==match.read_bytes(),(dest,sha(stream),sha(match),count(stream.read_bytes()),count(match.read_bytes()))
        proof=decode(tag,dec,v,stream,dest,k,n,p,rawsha)
        proof.update(encoder=sha(exe),enc_cpu=cpu,enc_rss=rss,bits=count(stream.read_bytes()),file_bytes=stream.stat().st_size,expected=sha(match),enc_samples=sha(enc),label=label)
        write(status,json.dumps(proof,indent=2))
        sync()
        print(time.asctime(),'verified',k,v,proof['bits'],cpu,flush=True)
        return proof

def lock(tag,group,m,check_build=True,full=True):
    if check_build:
        limit=time.time()+900
        while time.time()<limit:
            path=R/('build'+tag+'.log')
            if path.is_file():
                line=path.read_text(errors='replace')
                if 'error:'in line:raise RuntimeError('check build log')
                if 'Built target EncoderApp'in line and 'Built target DecoderAnalyserApp'in line and 'gmake[1]: Leaving' in line:break
            time.sleep(3)
        else:raise RuntimeError('build timed out')
    assert any(f'revision[]="{tag}"'in (W/f).read_text()for f in ['source/Lib/CommonLib/E104/Model.h','source/Lib/CommonLib/E104Engine.cpp'])
    inventory(tag)
    dest=R/tag;dest.mkdir(exist_ok=True)
    write(dest/'order.txt',m+' 0\n')
    if not (dest/'streams').exists():(dest/'streams').symlink_to(R/group/'streams',target_is_directory=True)
    validate(tag,True,workers=2)
    if full:validate(tag,False,workers=3)
if __name__=='__main__':
    cmd,tag,*fields=sys.argv[1:]
    if cmd=='lock':lock(tag,*fields)
    elif cmd=='encode':encode(tag,int(fields[0]),fields[1],fields[2],default='default'in fields)





