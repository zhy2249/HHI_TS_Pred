from native101 import *
import zipfile
def go():
    z=R/'delivery/E101-E2-HHI.zip';place=R/'fromzip';sub=place/'HHI'
    for _ in range(300):
        if z.is_file():break
        time.sleep(2)
    with zipfile.ZipFile(z)as rd:
        assert rd.testzip()is None
        rd.extractall(place)
    subprocess.run(['sha256sum','-c','--status','E101-SHA256SUMS'],cwd=sub,check=True)
    subprocess.run(['nice','-n','15','taskset','-c','6,8,10','make','-j'],cwd=sub,env=dict(clean(),HHI_JOBS='3'),check=True)
    note={}
    for q in ['EncoderApp','DecoderApp','DecoderAnalyserApp']:
        exe=sub/'bin/release'/q;info=dict(built=sha(exe),frozen=sha(checkapp('E2',q)))
        note[q]=info
        if q!='EncoderApp':
            sc,k,n,p=at('lowdelay_RaceHorsesC_s224_f3_q37')
            x=decode('E2',exe,1,R/'E/streams/carry'/k/'stream.bin',place/q,k,n,p,baseline()[k])
            info['samples']=x['samples']
    write(place/'ready.json',json.dumps(note,indent=1));print('bundle verification done',flush=True);sync()
if __name__=='__main__':go()
