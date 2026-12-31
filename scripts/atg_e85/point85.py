"""Short native encoder and decoder check. Fails closed on incomplete, stale or mismatched outputs."""
from pathlib import Path
import sys,os,hashlib,json,re,time,subprocess,concurrent.futures as cf
from time85 import clean,sha
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'atg_e81'))
from ledger import summary
def point(r,base,pair,case,mode,profile,default=False):
    enc=pair/'EncoderApp';dec=pair/'DecoderApp'
    config,title,s,n,q=case.split('_')
    start,n,qp=int(s[1:]),int(n[1:]),int(q[1:])
    assert n in (2,3)
    cfg=base/'cfg'/f'encoder_{config}_nx2High.cfg'
    seq=base/'cfg/per-sequence'/f'{title}.cfg'
    raw=Path(os.getenv('YUV_DIR',str(Path.home()/'videos')))
    inp=next(raw.glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    out=r/case/f'v{mode}'
    out.mkdir(exist_ok=True,parents=True)
    cmd=[str(enc),'-c',str(cfg),'-c',str(seq),'-i',str(inp),'-fs',str(start),'-f',str(n),'-q',str(qp),'-b',str(out/'stream.bin'),
         '--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o',str(out/'rec.yuv')]
    env=clean()
    value=mode-6 if mode>=7 else mode-4 if mode>=5 else mode
    key='HHI_ATG_E85' if mode>=7 else 'HHI_ATG_E83' if mode>=5 else 'HHI_ATG_E81'
    if not default:env[key]=str(value)
    job=dict(case=case,title=title,qp=qp,frames=n,start=start,encoder=sha(enc),decoder=sha(dec),mode=mode,profile=profile,
             default=default,cmd=cmd,override={key:env.get(key)},cfg=sha(cfg),seq=sha(seq),input_bytes=inp.stat().st_size)
    stamp=out/'run.json'
    if stamp.exists():
        prior=json.loads(stamp.read_text())
        assert prior['job']==job and prior['stream']==sha(out/'stream.bin') and prior['rec']==sha(out/'rec.yuv')==sha(out/'verify.yuv')
        print('already checked',case,mode,flush=True);return
    if (out/'encode.log').exists():raise ValueError('unfinished point '+str(out))
    print(time.asctime(),'start',case,mode,flush=True)
    tick=time.monotonic()
    with (out/'encode.log').open('wb') as fp:
        subprocess.run(cmd,env=env,stdout=fp,stderr=subprocess.STDOUT,check=True)
    wall=time.monotonic()-tick
    text=(out/'encode.log').read_text(errors='replace')
    assert 'TS_FIXED_PREDICTOR=current' in text and 'SignPred:4' in text and text.count('[MD5:')==n
    assert f'ATG E8.1 encoder compiled=3 mode={mode}' in text
    if mode>=7:
        assert f'profile={value} revision={profile}' in text
    if title in ('FourPeople','RaceHorsesC'):summary(out/'encode.log',n,(out/'stream.bin').read_bytes(),60 if title=='FourPeople' else 30)
    with (out/'decode.log').open('wb') as fp:
        subprocess.run([str(dec),'-b',str(out/'stream.bin'),'-o',str(out/'verify.yuv')],env=clean(),stdout=fp,stderr=subprocess.STDOUT,check=True)
    check=(out/'decode.log').read_text(errors='replace')
    assert check.count('(OK)')==n and f'ATG E8.1 SPS mode={mode}' in check
    if mode>=7:assert f'ATG E8.5 SPS profile={value}' in check
    assert (out/'rec.yuv').read_bytes()==(out/'verify.yuv').read_bytes()
    assert sha(enc)==job['encoder'] and sha(dec)==job['decoder']
    stamp.write_text(json.dumps(dict(job=job,stream=sha(out/'stream.bin'),rec=sha(out/'rec.yuv'),wall=wall),indent=2)+'\n')
    print(time.asctime(),'verified',case,mode,flush=True)
if __name__=='__main__':
    dst,app,rev,spec,slots,*modes=sys.argv[1:]
    jobs=[]
    names=[s.split()[1] for s in Path(spec).read_text().splitlines()]
    for k in range(0,len(names)):
        for j,m in enumerate(modes):
            jobs.append((names[k],int(m.split(':')[0]),m.endswith(':default')))
    with cf.ThreadPoolExecutor(int(slots))as pool:
        list(pool.map(lambda a:point(Path(dst),Path('.'),Path(app),a[0],a[1],rev,a[2]),jobs))
