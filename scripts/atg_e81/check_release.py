"""Closed-loop release validation. Uses only the two-frame smoke case and explicit modes."""
import sys,os,json,subprocess,resource
from pathlib import Path
from point import run
from streams import sha
from validate import decode,signal,models,codes
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def test(root,off,on):
    dest=root/'final-smoke'
    dest.mkdir(parents=True,exist_ok=True)
    ref=root/'native/lowdelay_BasketballPass_s96_f2_q37/v0'
    current=(ref/'stream.bin').read_bytes()
    yuv=(ref/'rec.yuv').read_bytes()
    def reject(name,cmd,key,mode=None):
        env={k:v for k,v in os.environ.items() if not k.startswith(('TS_','HHI_ATG_'))}
        if mode is not None:env['HHI_ATG_E81']=mode
        ret=subprocess.run([str(p) for p in cmd],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (dest/(name+'.log')).write_bytes(ret.stdout)
        msg=ret.stdout.decode(errors='replace')
        assert ret.returncode and key in msg,(name,ret.returncode,msg[-400:])
        print('reject',name,ret.returncode,flush=True)
    reject('unavailable',[off/'EncoderApp','--help'],'Invalid HHI_ATG_E81','3')
    reject('invalid',[on/'EncoderApp','--help'],'Invalid HHI_ATG_E81','5')
    reject('malformed',[on/'EncoderApp','--help'],'Invalid HHI_ATG_E81','2x')
    wrong=dest/'unknown.bin';wrong.write_bytes(signal(current,0xe813))
    reject('unknown',[on/'DecoderApp','-b',wrong],'unknown ATG path model')
    reject('disabled',[off/'DecoderApp','-b',wrong],'experimental SPS flag 7 requires E8.1 support')
    rows=[]
    for binary,mode,default in [(off,0,True),(on,0,False),(on,1,False),(on,2,False),(on,3,True),(on,4,False)]:
        name='off' if binary==off else 'enabled'
        sub=dest/name
        run(sub,binary/'EncoderApp','BasketballPass',96,2,37,mode,default=default)
        loc=sub/ref.parent.name/f'v{mode}'
        blob=(loc/'stream.bin').read_bytes()
        marked=root/'debug'/ref.parent.name/models[mode]/'trial.bin' if mode<4 else root/'mix-smoke'/ref.parent.name/'trial.bin'
        assert blob==(current if mode==0 else marked.read_bytes())
        dec=on/'DecoderApp'
        md5=decode(dec,loc/'stream.bin',mode,2,loc/'decode.log',loc/'decoded.yuv')
        assert (loc/'rec.yuv').read_bytes()==yuv==(loc/'decoded.yuv').read_bytes()
        if mode==0:
           chk=subprocess.run([str(off/'DecoderApp'),'-b',str(loc/'stream.bin')],capture_output=True,check=True)
           assert chk.stdout.count(b'(OK)')==2
        rows.append(dict(name=name,mode=mode,bytes=len(blob),bitstream=sha(blob),rec=sha(yuv),md5=md5))
        (dest/'identity.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('OFF/0/1/2/3/4 match',flush=True)
if __name__=='__main__':test(*map(Path,sys.argv[1:4]))
