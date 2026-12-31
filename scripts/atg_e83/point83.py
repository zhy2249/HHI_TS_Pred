"""A single scheduled, short native measurement. Records identities point by point."""
import hashlib,os,subprocess,re,sys,json,time
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(out,exe,title,start,n,q,mode,config="lowdelay",legacy=False,default=False):
    cfg=Path('cfg')/f'encoder_{config}_nx2High.cfg'
    seq=Path('cfg/per-sequence')/(title+'.cfg')
    raw=Path(os.getenv("YUV_DIR",str(Path.home()/"videos")))
    inp=next(raw.glob('class*/'+re.search(r'InputFile\s*:\s*(\S+)',seq.read_text())[1]))
    out=out/f'{config}_{title}_s{start}_f{n}_q{q}'/('v'+str(mode))
    out.mkdir(parents=True,exist_ok=True)
    cmd=[str(exe),'-c',str(cfg),'-c',str(seq),'-i',str(inp),'-fs',str(start),'-f',str(n),'-q',str(q),'-b',str(out/'stream.bin'),
         '--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-o',str(out/'rec.yuv')]
    env={k:v for k,v in os.environ.items() if not k.startswith(('E8_','GEOM_','TS_','HHI_ATG_'))}
    key="HHI_ATG_E83" if mode>=5 else "HHI_ATG_E81"
    if not default:env[key]=str(mode-4 if mode>=5 else mode)
    tag=dict(sha=sha(exe),legacy=legacy,title=title,start=start,n=n,qp=q,mode=mode,config=config,cfg=sha(cfg),seq=sha(seq),cmd=cmd,setting={key:env.get(key)})
    record=out/'run.json'
    if record.exists():
        data=json.loads(record.read_text())
        if data['job']==tag and data['stream']==sha(out/'stream.bin') and data['rec']==sha(out/'rec.yuv'):return
        raise ValueError('identity changed '+str(record))
    log=out/'encode.log'
    print(time.asctime(),'start',out,flush=True)
    begin=time.monotonic()
    with log.open('wb') as fp:
        subprocess.run(cmd,env=env,stdout=fp,stderr=subprocess.STDOUT,check=True)
    text=log.read_text()
    assert 'TS_FIXED_PREDICTOR=current' in text and text.count('[MD5:')==n,text[-750:]
    if mode>=5:assert f'ATG E8.3 encoder compiled=1 profile={mode-4}' in text
    record.write_text(json.dumps(dict(job=tag,stream=sha(out/'stream.bin'),rec=sha(out/'rec.yuv'),wall=time.monotonic()-begin),indent=2)+'\n')
    print(time.asctime(),'finish',out,flush=True)
if __name__=='__main__':
    a,b,title,s,f,q,m,*opt=sys.argv[1:]
    run(Path(a),Path(b),title,int(s),int(f),int(q),int(m),next((x for x in opt if x not in ('legacy','default')),'lowdelay'),'legacy' in opt,'default' in opt)
