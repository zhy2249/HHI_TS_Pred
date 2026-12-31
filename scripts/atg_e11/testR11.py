from quant11 import *
from closed11 import start
def execute():
    for _ in range(320):
        if (R/'versions/R1/identity.json').is_file():break
        if subprocess.run(['systemctl','--user','is-active','--quiet','atg-e11-r1-'+P('/proc/sys/kernel/random/boot_id').read_text()[:8]]).returncode:break
        time.sleep(2)
    if not (R/'versions/R1/identity.json').is_file():build('R1')
    # The new model changes reconstruction. Check before distributing real jobs.
    home=R/'smoke/R1';home.mkdir(exist_ok=True,parents=True)
    app=checkapp('R1','EncoderApp')
    from native11 import exec_checked
    pattern=R4/'segments/probe.yuv'
    for flag in (0,1):
        enc=home/f'{flag}.yuv';bit=home/f'{flag}.bin'
        args=[app,'-c',W/'cfg/encoder_lowdelay_nx2High.cfg','-c',W/'cfg/per-sequence/RaceHorsesC.cfg','-i',pattern,'-wdt',256,'-hgt',256,'-f',2,'-q',37,'--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
        s,_,_=exec_checked(args,home,f'{flag}-encode.log',dict(clean(),HHI_ATG_E11_POLICY=str(flag)))
        assert f'revision=R1 policy={flag}' in s
        for e in ('DecoderApp','DecoderAnalyserApp'):
            out=home/'dec.yuv';z,_,_=exec_checked([checkapp('R1',e),'-b',bit,'-o',out],home,f'{flag}-{e}.log')
            assert z.count('(OK)')==2 and sha(enc)==sha(out)and f'revision=R1 profile={flag}' in z
        if not flag:assert sha(bit)==rows(M4/'Final/serial.csv')[0]['stream']
        print('verified',flag,sha(bit),flush=True)
    assert sha(home/'0.bin')!=sha(home/'1.bin')
    sync();start('R1')
if __name__=='__main__':execute()
