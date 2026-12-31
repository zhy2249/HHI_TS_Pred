from regression import *
def validate(i,binfolder):
 log=R/f'cli{i}.log'
 run(R,[sys.executable,H/'source/App/CabacModelTraining/check.py','--bin',binfolder,'--group',str(i),'--lb',X/'pilot/LB/old0/v.bin','--ra',X/'pilot/RA/old0/v.bin'],log)
 assert log.read_text().splitlines()[-1]=='PASS'
 target=R/'samples_check'/f'g{i}';target.mkdir(exist_ok=True,parents=True)
 for k,src in source.items():
    f=target/(k+'.cmt')
    if not f.exists():run(R,[binfolder/'CabacModelCollect','-b',src,'-o',f],target/(k+'.log'))
    assert sha(f)==sha(R/'examples'/f'g{i}'/f.name)
 for app in ['DecoderApp','EncoderApp','CabacModelTraining']:
    nm=subprocess.check_output(['nm','-C',binfolder/app],text=True)
    if app!='CabacModelTraining':assert 'cabacmodel::'not in nm
 ex=target/'result.inl'
 if not ex.exists():run(R,[binfolder/'CabacModelTraining','fit','--group',str(i),'--manifest',R/f'examples/g{i}/manifest.tsv','--out',ex],target/'fit.log')
 assert sha(ex)==sha(R/f'fitted/g{i}.inl')
 dst=target/'base.inl'
 if not dst.exists():run(R,[binfolder/'CabacModelTraining','export','--out',dst],target/'export.log')
 assert sha(dst)==sha(R/'plain.inl')
 for cfg in ['RA','LB']:
    for app in ['DecoderApp']+(['DecoderAnalyserApp']if i==3 else []):
        p=target/f'{cfg}.{app}.yuv'
        run(R,[binfolder/app,'-b',X/f'pilot/{cfg}/prod{i}/v.bin','-o',p,'--OutputBitDepth=10','--SEIDecodedPictureHash=1'],p.with_suffix('.log'))
        assert sha(p)==sha(X/f'pilot/{cfg}/prod{i}/enc.yuv')
 print('recertified',i,flush=True)
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):
    if i==3:validate(3,R/'clean/HHI/bin/release')
    else:
        build(i,2,(['CabacModelCollect']if i else[])+['EncoderApp','DecoderApp','CabacModelTraining'])
        if i:validate(i,tree(i)/'bin/release')
