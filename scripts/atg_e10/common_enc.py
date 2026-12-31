from native import *
from fresh import checked_summary,official_summary
def bench():
    here=R/'common'
    sc,k,n,p=at('lowdelay_RaceHorsesC_s224_f3_q37')
    os.sched_setaffinity(0,{10})
    assert os.sched_getaffinity(0)=={10}
    seq=W/'cfg/per-sequence/RaceHorsesC.cfg';cfg=W/'cfg/encoder_lowdelay_nx2High.cfg'
    raw=P.home()/'videos/classC/RaceHorses_832x480_30.yuv'
    old=json.loads((R/'identity.json').read_text())
    ref=baseline()[k];assert sha(cfg)==old['cfg']
    assert sha(REF/'EncoderApp')==old['reference']['EncoderApp']
    output=[]
    for name,dir,tag,mode,model in [('Current',REF,'Current',-1,''),('U3',R/'versions/U3','U3',1,'deep'),('U2',R/'versions/U2','U2',2,'cap'),('off',R/'restore/HHI/bin/release','off',-1,'')]:
        dest=here/name;dest.mkdir(exist_ok=True,parents=True)
        bit=dest/'stream.bin';receipt=dest/'verified.json'
        match=R/tag/'streams'/model/k/'stream.bin'if mode>0 else p/'input.bin'
        if receipt.exists():
            v=json.loads(receipt.read_text());assert v['encoder']==sha(dir/'EncoderApp') and sha(bit)==v['input']==sha(match)
        else:
            with tempfile.TemporaryDirectory(dir=dest)as tmp:
                print('start',time.asctime(),name,flush=True)
                enc=P(tmp)/'enc.yuv'
                args=[dir/'EncoderApp','-c',cfg,'-c',seq,'-i',raw,'-fs','224','-f',str(n),'-q','37','--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',bit,'-o',enc]
                s,cpu,rss=exec_checked(args,dest,'encoder.log')
                if name=='off':assert 'E10 encoder compiled=0 revision=U3 profile=0'in s
                elif mode>0:assert f'revision={tag} profile={mode}\n'in s
                assert sha(enc)==ref and bit.read_bytes()==match.read_bytes(),(name,sha(enc),ref,sha(bit),sha(match))
                proc=official_summary if name=='Current' else checked_summary
                poc,psnr,t=proc(dest/'encoder.log',n,bit.read_bytes(),30)
                assert [x[-1]for x in poc]==json.loads((p/'ready.json').read_text())['md5']
                v=decode(tag,dir/'DecoderApp',mode,bit,dest,k,n,p,ref)
                v.update(tag=name,cpu_id=10,enc_cpu=cpu,enc_rss=rss,reported_enc=t,bits=count(bit.read_bytes()),file_bits=bit.stat().st_size*8,encoder=sha(dir/'EncoderApp'),expected=sha(match),enc_samples=sha(enc))
                write(receipt,json.dumps(v,indent=2));sync()
                print('verified',name,cpu,v['bits'],flush=True)
        output.append(v);dump(here/'verified.csv',output)
    for m in ['U2','U3']:
        # Check analyser linkage and a short actual stream; no high-volume statistics export.
        exe=checkapp(m,'DecoderAnalyserApp')
        a=decode(m,exe,1 if m=='U3'else 2,here/m/'stream.bin',here/(m+'_analyser'),k,n,p,ref)
        print(m,'analyser',a['md5'])
    sync()
if __name__=='__main__':bench()
