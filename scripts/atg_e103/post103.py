"""Seal the release without overwriting the immutable test snapshots."""
from core103 import *
import fcntl,zipfile
import inspect103,final103
def entries(k):
    b=R/'versions'/k
    f=b/'HHI/E103-SHA256SUMS'
    assert json.loads((b/'identity.json').read_text())['pack']==sha(f)
    return {x[66:]:x[:64] for x in f.read_text().splitlines()}
def cleantext(b):
    text=b.decode()
    text=text.replace('// Each controller commits once at phase 15. Its publication excludes that outcome.','// Each controller publishes at phase 7 (eighth active visit), excluding that outcome.')
    if 'uint16_t ids[20]' in text:
        text=text.replace('// Time, last identity and a marked row fit in a single write per syntax family.','// Each family stores only the time stamp and the last identity.')
    result=text.encode()
    assert b.splitlines().__len__()==result.splitlines().__len__()
    for x,y in zip(b.splitlines(),result.splitlines()):
        assert x==y or (x.startswith(b'//') and y.startswith(b'//') and not x.endswith(b'\\') and not y.endswith(b'\\'))
    return result
def bundle(k):
    p=R/'versions'/k
    root=p/'HHI';check=entries(k)
    state='source/Lib/CommonLib/E103/State.h'
    old=(root/state).read_bytes();new=cleantext(old)
    srcdigest=sha(root/'E103-SHA256SUMS')
    assert all(sha(root/f)==v for f,v in check.items())
    check[state]=hashlib.sha256(new).hexdigest()
    payload=''.join(f'{h}  {s}\n'for s,h in check.items()).encode()
    stamp=hashlib.sha256(payload).hexdigest()
    for name in ['HHI','source']:
        path=R/'delivery'/f'E103-{k}-{name}.zip'
        chosen=[f for f in check if name=='HHI'or f.startswith('source/')]
        arcname=lambda f:('HHI/'if name=='HHI'else '')+f
        make=True
        if path.exists():
            with zipfile.ZipFile(path)as q:
                if q.read(arcname(state))==new:make=False
        if make:
            with zipfile.ZipFile(path.with_suffix('.zip.part'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as q:
                for s in chosen:
                    if s==state:q.writestr(arcname(s),new)
                    else:q.write(root/s,arcname(s))
                if name=='HHI':q.writestr('HHI/E103-SHA256SUMS',payload)
            path.with_suffix('.zip.part').replace(path)
        with zipfile.ZipFile(path)as q:
            assert len(q.namelist())==len(chosen)+int(name=='HHI')
            assert all(hashlib.sha256(q.read(arcname(f))).hexdigest()==check[f]for f in chosen)
            if name=='HHI':assert q.read('HHI/E103-SHA256SUMS')==payload
    print('bundled',k,stamp[:16],flush=True)
    return dict(name=k,frozen=srcdigest,release=stamp,files=len(check),note_only=int(old!=new),HHI=sha(R/'delivery'/f'E103-{k}-HHI.zip'),source=sha(R/'delivery'/f'E103-{k}-source.zip'))
def restore():
    hdr='source/Lib/CommonLib/E103/State.h'
    refs={k:entries(k)for k in ['C1','E2','F1']}
    new=cleantext((R/'versions/C1/HHI'/hdr).read_bytes())
    for s,h in refs['C1'].items():
        v=hashlib.sha256(new).hexdigest()if s==hdr else h
        p=W/s
        if sha(p)==v:continue
        assert s.startswith('source/Lib/CommonLib/E103') and sha(p)in {u.get(s)for u in refs.values()},s
        if s==hdr:write(p,new.decode())
        else:shutil.copyfile(R/'versions/C1/HHI'/s,p)
    for x in set(refs['F1'])-set(refs['C1']):
        assert x=='source/Lib/CommonLib/E103/chord.h'
        if (W/x).exists():
            assert sha(W/x)==refs['F1'][x]
            (W/x).rename(R/'F1/live-chord.h')
    with (R/'restore.log').open('wb')as fp:subprocess.run(['make','-j'],cwd=W,env=clean(),stdout=fp,stderr=fp,check=True)
    app={}
    for n in ['DecoderApp','EncoderApp','DecoderAnalyserApp']:
        app[n]=sha(W/'bin/release'/n)
        assert app[n]==sha(checkapp('C1',n)),n
    with zipfile.ZipFile(R/'delivery/E103-C1-HHI.zip')as z:
        for line in z.read('HHI/E103-SHA256SUMS').decode().splitlines():
            assert line[:64]==sha(W/line[66:])
    write(fin/'restored.json',json.dumps(app,indent=1));sync()
def post():
    with (R/'exclusive-benchmark.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        assert len(rows(R/'timing/equivalent/clock.csv'))==224
        assert len(rows(R/'F1/decoded.csv'))==48
        sw,hw=inspect103.resource('F1',R/'rom')
        assert sha(R/'rom/F1.rom')==sha(R/'rom/D1.rom')
        dump(fin/'F1_sw.csv',[sw]);dump(fin/'F1_hw.csv',[hw])
        dump(fin/'releases.csv',[bundle(k)for k in [*ship,'F1']])
        restore()
        final103.final()
        print('sealed, C1 build restored and final tables checked',flush=True)
if __name__=='__main__':
    for step in range(600):
        if (R/'timing/equivalent/totals.csv').exists():break
        if step%12==0:print(time.asctime(),'waiting until F1 paired time is complete',flush=True)
        time.sleep(10)
    post()
