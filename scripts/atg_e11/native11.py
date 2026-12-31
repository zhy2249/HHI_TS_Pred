"""Reproducible C/E-only native checks. No long-window re-encodes."""
from common11 import *
import tempfile,resource
def inventory(tag,root=W,apps=None):
    dest=R/'versions'/tag; pack=dest/'HHI'
    dirs=['cfg','source','models','tests','cmake','thirdparty']
    paths=[x for d in dirs for x in (root/d).rglob('*')if x.is_file()and x.name not in ('E11Splice.h','E11Probe.h')]+list((root/'scripts').glob('ts_*test.cpp'))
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
    check=pack/'E11-SHA256SUMS';write(check,''.join(checks))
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
        if mode>=0:assert f'E11 decoder revision={tag} profile={mode}\n' in s,s[:700]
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


