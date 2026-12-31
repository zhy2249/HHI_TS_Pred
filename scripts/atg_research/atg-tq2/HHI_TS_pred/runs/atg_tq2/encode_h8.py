from common import *
import concurrent.futures,time
def point(k):
    out=R/'directH'/k;out.mkdir(parents=True,exist_ok=True)
    p,a=area(k);z=cat[k];identity=jsonfile(E/'native/Q1'/k/'launch.json')
    conf=W/'cfg/encoder_lowdelay_nx2High.cfg';seq=W/'cfg/per-sequence'/(z['title']+'.cfg')
    opts=source(k)
    assert sha(conf)==identity['cfg'] and sha(seq)==identity['sequence']
    assert jsonfile(E/'local'/k/'record.json')['raw']==identity['raw']
    dest=out/'stream.bin';rec=out/'rec.yuv';dec=out/'dec.yuv'
    args=list(map(str,[R/'H8/HHI/bin/release/EncoderApp','-c',conf,'-c',seq,'-i',opts['TQ_RAW'],'-fs',z['start'],'-f',z['frames'],'-q',z['qp'],'--TemporalSubsampleRatio=1','--PrintHexPSNR=1','--SEIDecodedPictureHash=1','-b',dest,'-o',rec]))
    expected=R/'h8'/k/'15/stream.bin'
    proof=dict(case=k,args=args,enc=sha(R/'H8/HHI/bin/release/EncoderApp'),dec=sha(R/'H8/HHI/bin/release/DecoderApp'),original=sha(p/'input.bin'),raw=identity['raw'],config=sha(conf),sequence=sha(seq),expect=sha(expected))
    if not (out/'receipt.json').exists():
        (out/'run.json').write_text(json.dumps(proof,indent=2))
        with (out/'encode.log').open('wb') as f:
            res=subprocess.run(args,cwd=R,stdout=f,stderr=subprocess.STDOUT)
        proof['enc_exit']=res.returncode
        text=(out/'encode.log').read_text(errors='replace')
        assert res.returncode==0 and 'TQ2-H8 encoder SPS D398' in text and 'Total Time:' in text
        proof['enc_sec']=float(re.search(r'Total Time:\s*([\d.]+) sec',text)[1])
        proof.update(actual=sha(dest),match=sha(expected)==sha(dest),reconstruction=sha(rec),bytes=dest.stat().st_size)
        print(k,'actual',proof['match'],proof['bytes'],flush=True)
        with (out/'decoder.log').open('wb')as f:
            run=subprocess.run([R/'H8/HHI/bin/release/DecoderApp','-b',dest,'-o',dec,'--OutputBitDepth=10'],cwd=R,stdout=f,stderr=subprocess.STDOUT)
        proof.update(dec_exit=run.returncode)
        if dec.exists():proof['decoded']=sha(dec)
        ss=(out/'decoder.log').read_text(errors='replace')
        proof['md5']=re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',ss)
        (out/'receipt.json').write_text(json.dumps(proof,indent=2))
    else:proof=jsonfile(out/'receipt.json')
    assert proof['match']and proof['md5']==a['md5']and proof['reconstruction']==proof['decoded'] and not proof['dec_exit']
    print('verified',k,proof['enc_sec'],flush=True)
if __name__=='__main__':
    keys=[k for k,u in cat.items()if u['scope']=='main'and u['qp']=='37'];assert len(keys)==2
    with concurrent.futures.ThreadPoolExecutor(2)as pool:list(pool.map(point,keys))
