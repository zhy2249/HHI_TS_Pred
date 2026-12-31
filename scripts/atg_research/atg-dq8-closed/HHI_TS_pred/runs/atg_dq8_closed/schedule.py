from restart import *
from create import HH
from smoke import test
from zipfile import ZipFile
import traceback
clean=R/'clean/DQ8-R1/HHI'
def checkpilot(folder,base=False):
    p=R/'pilot'/folder
    assert sha(p/'rec.yuv')==sha(p/'dec.yuv')
    enc=(p/'enc.log').read_text(errors='replace')
    assert ('DQ8_SEARCH'in enc)!=(base)and enc.count('[MD5:')==(3 if folder!='ReleaseRA'else 4)
    assert ('DQ8-R1'in enc)!=(base)
    return sha(p/'stream.bin')
def freeze():
    until=time.monotonic()+1800
    while not all(('Built target '+x) in (R/'clean-build.log').read_text(errors='replace') for x in ('EncoderApp','DecoderApp','DecoderAnalyserApp')):
        if 'error:'in(R/'clean-build.log').read_text(errors='replace')or time.monotonic()>until:raise RuntimeError("Build not ready")
        time.sleep(15)
    with ZipFile(W.parent/'DQ8-R1-source.zip')as z:
        for f in z.namelist():assert z.read(f)==(clean/f).read_bytes()
    assert checkpilot('BaseLB',True)==checkpilot('DisabledLB',True)
    app=clean/'bin/release/EncoderApp'
    if not (R/'pilot/ReleaseLB/enc.log').exists():test(app,'ReleaseLB','LB',3)
    assert checkpilot('ReleaseLB')==checkpilot('Fast1LB')!=checkpilot('BaseLB',True)
    if not (R/'pilot/ReleaseRA/enc.log').exists():test(app,'ReleaseRA','RA',4)
    checkpilot('ReleaseRA')
    metadata=dict(revision='DQ8-R1',original='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',originalEncoder=sha(orig/'EncoderApp'),originalDecoder=sha(orig/'DecoderApp'),test=sha(app),decoder=sha(clean/'bin/release/DecoderApp'),source=sha(W.parent/'DQ8-R1-source.zip'),jobs=[key(v)for v in jobs])
    sig=R/'frozen.json'
    if sig.exists():assert jsonfile(sig)==metadata
    else:sig.write_text(json.dumps(metadata,indent=1))
    print('frozen',metadata['test'],time.asctime(),flush=True)
    return app
def lane2(i,app):
    nums=[i]+([i+4]if i>=8 else [])
    while not all((work/'Current'/key(jobs[j])/'done.json').exists()for j in nums):
        if (R/'STOP').exists():return
        time.sleep(20)
    for j in nums:
        if (R/'STOP').exists():return
        try:jobrun(jobs[j],'DQ8',app,cores[i])
        except Exception:
            traceback.print_exc()
            raise
if __name__=='__main__':
    binary=freeze()
    with ThreadPoolExecutor(12)as p:
        tasks=[p.submit(lane2,i,binary)for i in range(12)]
        for z in as_completed(tasks):z.result()
