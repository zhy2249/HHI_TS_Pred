"""Same two-frame workload, fixed CPU and exact fallback. Only for complexity and identity."""
from native101 import *
def one(t,cyc,pos):
    app='off' if t=='off' else 'Current' if t=='Current'else t.split('_')[0]
    mode=0 if t in ('off','Current','E2_zero')else 1
    d=R/'serial'/t/str(cyc);d.mkdir(exist_ok=True,parents=True)
    launch=REF if app=='Current'else (R/'off/HHI/bin/release'if app=='off'else R/'versions'/app)
    exe=launch/'EncoderApp';z=launch/'DecoderApp'
    assert sha(exe)==(json.loads((R/'identity.json').read_text())['reference']['EncoderApp']if app=='Current'else
                      json.loads((R/'off/proof.json').read_text())['apps']['EncoderApp']if app=='off'else sha(checkapp(app,'EncoderApp')))
    bit=d/'probe.bin';proof=d/'verified.json'
    if proof.exists():
        val=json.loads(proof.read_text())
        assert val['stream']==sha(bit) and val['app']==sha(exe)
        return val
    with tempfile.TemporaryDirectory(dir=d)as tmp:
        enc=P(tmp)/'out.yuv';dec=P(tmp)/'dec.yuv';raw=R/'segments/probe.yuv'
        assert sha(raw)==rows(R/'segments/test.csv')[0]['raw']
        cmd=[exe,'-c',W/'cfg/encoder_lowdelay_nx2High.cfg','-c',W/'cfg/per-sequence/RaceHorsesC.cfg','-i',raw,'-wdt','256','-hgt','256','-f','2','-q','37','--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
        s,cpu,rss=exec_checked(cmd,d,'encoder.log',dict(clean(),HHI_ATG_E101='0')if t=='E2_zero'else clean())
        if t!='Current':assert f'revision={"E2"if app=="off"else app} profile={mode}\n'in s
        out,dt,dr=exec_checked([z,'-b',bit,'-o',dec],d)
        assert len(re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',out))==2 and enc.read_bytes()==dec.read_bytes()
        if t!='Current':
            base=json.loads((R/'serial/Current/0/verified.json').read_text())
            assert sha(enc)==base['samples']
            if mode==0:assert sha(bit)==base['stream']
        if cyc==1:assert sha(bit)==json.loads((R/'serial'/t/'0/verified.json').read_text())['stream']
        if app not in ('Current','off')and cyc==0:
            ana=launch/'DecoderAnalyserApp'
            st,_,_=exec_checked([ana,'-b',bit,'-o',dec],d,'analyser.log')
            assert st.count('(OK)')==2 and enc.read_bytes()==dec.read_bytes()
        v=dict(candidate=t,round=cyc,order=pos,mode=mode,core=11,app=sha(exe),decoder=sha(z),cpu=cpu,decode_cpu=dt,enc_rss=rss,dec_rss=dr,stream=sha(bit),bits=count(bit.read_bytes()),samples=sha(enc),frames=2)
        write(proof,json.dumps(v));sync();print(t,cyc,round(cpu,3),v['bits'],flush=True)
        return v
def run():
    os.sched_setaffinity(0,{11})
    order=['Current','A1','C1','D1','E1','E2','F1','F2','G1','off','E2_zero']
    notes=[]
    for cyc in range(2):
        for j,t in enumerate(order if cyc==0 else reversed(order)):
            notes.append(one(t,cyc,j));dump(R/'serial/check.csv',notes)
    print('serial complete',len(notes));sync()
if __name__=='__main__':run()
