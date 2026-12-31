from native104 import *
import zipfile
def go():
    z=R/'delivery/E104-L1-HHI.zip';place=R/'fromzip';sub=place/'HHI'
    for _ in range(300):
        if z.is_file():break
        time.sleep(2)
    with zipfile.ZipFile(z)as rd:
        assert rd.testzip()is None
        if not (sub/'E104-SHA256SUMS').is_file():
            rd.extractall(place)
        else:
            for name in rd.namelist():
                x=place/name
                if not x.is_file() or x.read_bytes()!=rd.read(name):rd.extract(name,place)
    sync()
    subprocess.run(['sha256sum','-c','--status','E104-SHA256SUMS'],cwd=sub,check=True)
    build=sub/'build'
    invalid=[p for p in build.rglob('*.o') if p.stat().st_size==0] if build.exists()else []
    if invalid:
        quarantined=place/('interrupted-'+str(time.time_ns()))
        quarantined.mkdir()
        write(quarantined/'zero.txt',''.join(str(p.relative_to(sub))+'\n'for p in invalid))
        for entry in ['build','bin','lib']:
            path=sub/entry
            if path.exists():path.rename(quarantined/entry)
        print('isolated interrupted build, zero byte objects',len(invalid),flush=True)
    subprocess.run(['nice','-n','15','taskset','-c','6,8,10','make','-j'],cwd=sub,env=clean(),check=True)
    note={}
    for q in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:
        exe=sub/'bin/release'/q;info=dict(built=sha(exe),frozen=sha(checkapp('L1',q)))
        note[q]=info
        if q!='EncoderApp':
            sc,k,n,p=at('lowdelay_RaceHorsesC_s224_f3_q37')
            x=decode('L1',exe,1,R/'Axis/streams/wide'/k/'stream.bin',place/q,k,n,p,baseline()[k])
            info['samples']=x['samples']
    write(place/'ready.json',json.dumps(note,indent=1));print('bundle verification done',flush=True);sync()
if __name__=='__main__':go()




