from arch import *
def fallback():
 ref0=X/'pilot/LB/old0';d=V/'fallback';d.mkdir(exist_ok=True)
 cmd=load(ref0/'command.json');app=root(0,0)/'bin/release';cmd[0]=str(app/'EncoderApp')
 with (d/'job.log').open('wb') as f:subprocess.run(cmd,cwd=d,env=old.env(),stdout=f,stderr=f,check=True)
 assert sha(d/'v.bin')==sha(ref0/'v.bin')and sha(d/'enc.yuv')==sha(ref0/'enc.yuv')
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',(d/'job.log').read_text())
 for name,dec in [('zero',app/'DecoderApp'),('release',package/'bin/release/DecoderApp')]:
    codec.decoded(dec,d/'v.bin',d,md,name,d/f'{name}.yuv')
    assert sha(d/'enc.yuv')==sha(d/f'{name}.yuv')
    wrong=subprocess.run([dec,'-b',V/('certify/1/v.bin'if name=='zero'else 'certify/4/v.bin')],cwd=d,env=old.env(),capture_output=True)
    assert wrong.returncode!=0 and b'E10'in wrong.stdout+wrong.stderr
 save(d/'ok.json',dict(encoder=sha(cmd[0]),decoder=sha(app/'DecoderApp'),stream=sha(d/'v.bin'),rec=sha(d/'enc.yuv'),frames=len(md),wrong=2))
 print('verified fallback')
if __name__=='__main__':fallback();fingerprints()
