from dev import *
def crop():
 import numpy as np
 f=R/'pilot/Race128.yuv';a=bytearray()
 with open(P.home()/'videos/classC/RaceHorses_832x480_30.yuv','rb')as fi:
    for _ in range(74):
        for sub in (1,2,2):
            b=fi.read(832*480//(sub*sub));a.extend(np.frombuffer(b,dtype='uint8').reshape(480//sub,832//sub)[176//sub:304//sub,352//sub:480//sub].tobytes())
 f.parent.mkdir(exist_ok=True)
 if f.exists():assert f.read_bytes()==a
 else:
    with f.open('wb')as fp:fp.write(a);fp.flush();os.fsync(fp.fileno())
 return f
def app(name):
 if name=='stock':return baseline
 if name=='ref':return P.home()/'HHI/HHI_TS_pred/build/retrained-cabac-20261211-verified/reference-bin'
 if name=='release':return R/'package/HHI/bin/release'
 return R/name/'bin/release'
def identity(name,ra):
 arm='mix3'if name=='release'else name
 if arm in ['stock','ref'] or arm.endswith('0'):return ''
 if arm.startswith('prod'):arm='mix'+arm[-1]
 if arm.endswith('2'):arm='old2'
 return '%04X'%ids[arm][ra]
def checkdec(name,stream,ref,n,log,out,mark='',analyser=False):
 exe=app(name)/('DecoderAnalyserApp' if analyser else 'DecoderApp')
 cmd=[exe,'-b',stream,'-o',out,'--OutputBitDepth=10','--SEIDecodedPictureHash=1','--UpscaledOutput=2']
 with open(log,'wb')as f:
    c=subprocess.run(cmd,env=env(),cwd=out.parent,stdout=f,stderr=f)
 txt=log.read_text(errors='replace')
 assert c.returncode==0 and txt.count('(OK)')==n,(name,c.returncode,txt[-400:])
 assert not mark or 'identity=0x'+mark in txt,(name,txt[:270])
 assert sha(out)==ref,(name,stream)
 return sha(exe)
def freshencode(name,label):
 exe=app(name)/'EncoderApp';t=R/'pilot'/label/name;t.mkdir(exist_ok=True,parents=True)
 if (t/'ok.json').exists():
    receipt=load(t/'ok.json')
    assert receipt['encoder']==sha(exe)and receipt['stream']==sha(t/'v.bin')
    return
 arm='mix3'if name=='release'else name;ra=label in ('RA','fullRA')
 cfg='RA' if ra else 'LB'
 if label in ('RA','LB'):
    n=41 if ra else 9
    v=crop()
    opts=['-c',W/'cfg'/('encoder_randomaccess_nx2High.cfg'if ra else'encoder_lowdelay_nx2High.cfg'),'-c',W/'cfg/per-sequence/RaceHorsesC.cfg','-i',v,'-wdt',128,'-hgt',128,'-f',n,'-q',37]
 else:
    kk=next(k for k,x in cases.items()if x['role']=='test'and x['cfg']==cfg and x['title']=='BQMall'and x['q']==37)
    x=cases[kk];v=P.home()/'videos/classC/BQMall_832x480_60.yuv';n=x['n']
    opts=['-c',W/'cfg'/('encoder_randomaccess_nx2High.cfg'if ra else'encoder_lowdelay_nx2High.cfg')]
    if ra:opts+=['-c',W/'cfg/per-class/classC_randomaccess.cfg','--IntraPeriod=64']
    opts+=['-c',W/'cfg/per-sequence/BQMall.cfg','-i',v,'-fs',x['start'],'-f',n,'-q',37,'--TemporalSubsampleRatio=1']
 cmd=list(map(str,[exe,*opts,'--SEIDecodedPictureHash=1','--PrintHexPSNR=1','--OutputBitDepth=10','-b','v.bin','-o','enc.yuv']))
 put(t/'command.json',cmd)
 with open(t/'encode.log','wb')as f:subprocess.run(cmd,env=env(),cwd=t,check=True,stdout=f,stderr=f)
 g=0 if name=='stock'else int(arm[-1]);mark=identity(name,ra)
 hdr=(t/'encode.log').read_text();assert hdr.count('[MD5:')==n and 'Total Time:'in hdr
 assert ('E10 Light group='+str(g)in hdr)if g else 'E10 Light group=' not in hdr
 h=sha(t/'enc.yuv')
 dec=checkdec(name,t/'v.bin',h,n,t/'decode.log',t/'rec.yuv',mark)
 a=dict(name=name,label=label,n=n,encoder=sha(exe),decoder=dec,stream=sha(t/'v.bin'),sample=h,bytes=(t/'v.bin').stat().st_size,identity=mark,ok=n)
 if label=='RA':
    ns=nal((t/'v.bin').read_bytes());indexes=[i for i,z in enumerate(ns)if typ(z[1])==17]
    assert len(indexes)==2 and sum(typ(u)==26 for _,u in ns)==1
    cra=t/'cra.bin';cra.write_bytes(b''.join(p+u for p,u in ns[indexes[1]:]))
    expected=hashlib.sha256((t/'enc.yuv').read_bytes()[32*128*128*3:]).hexdigest()
    checkdec(name,cra,expected,9,t/'seek.log',t/'cra.yuv',mark)
    a.update(seek=9)
 for nm in ['v.bin','enc.yuv','rec.yuv','decode.log','encode.log']:
    with open(t/nm,'rb')as fh:os.fsync(fh.fileno())
 put(t/'ok.json',a)
 print('OK',name,label,a['bytes'],a['stream'][:14],time.ctime(),flush=True)
if __name__=='__main__':
 crop()
 jobs=[(v,k)for k in sys.argv[2].split(',')for v in sys.argv[1].split(',')]
 with cf.ThreadPoolExecutor(int(sys.argv[3]))as pool:list(pool.map(lambda a:freshencode(*a),jobs))
