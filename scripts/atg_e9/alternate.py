from combine import *
import land2,land,more,shutil
from ledger import summary
def process():
    base=[]
    for sc,k,n,p in cases():
        if sc not in ('ra','smoke','bq'):continue
        fps=60 if sc!='smoke' else 50
        log=p/'encode.log' if sc=='bq' else r8/'small'/k/'v7/encode.log'
        inputpath=p/'input.bin' if sc=='bq' else log.parent/'stream.bin'
        poc,ps,sec=summary(log,n,inputpath.read_bytes(),fps)
        assert [v[-1]for v in poc]==json.loads((p/'ready.json').read_text())['md5']
        land2.run((sc,k,n,p))
        subprocess.run([r/'temporal9',r,sc,'s2'],check=True,env=dict(clean(),OMP_NUM_THREADS='1'))
        cur=(p/'input.bin').read_bytes()
        bitstreams={'Current':cur,'M':signal(rewrite(cur,p,r/'rows'/k,n)[0],0xe855)}
        for label,v in [('high',5),('med',6),('lite',7)]:
            path=r/('s2_'+label)/k
            raw=signal(rewrite(cur,p,path,n)[0],0xe910+v)
            bitstreams[label]=raw
        rec=None
        for ix,(method,raw)in enumerate(bitstreams.items()):
            dest=r/'alt'/k/method
            dest.mkdir(parents=True,exist_ok=True)
            stream=dest/'stream.bin';stream.write_bytes(raw)
            ver=[0,0,5,6,7][ix]
            exe=r/'versions/S2/DecoderApp' if ix>1 else m/'DecoderApp'if ix==1 else src/'DecoderApp'
            z=check_native.decode(exe,stream,dest,k,n,p,ver if ix>1 else -1)
            if rec is None:rec=z['output']
            assert z['output']==rec
            if sc=='smoke'and method=='high':assert raw==(r/'smoke2'/k/'S2-high/stream.bin').read_bytes()
            if sc=='ra' and ix>1:check_native.decode(r/'versions/S2/DecoderAnalyserApp',stream,dest/'analysis',k,n,p,ver,False)
            bits=count(raw)
            base.append(dict(scope=sc,case=k,method=method,frames=n,qp=37,bits=bits,cur=count(cur),rate_kbps=bits*fps/n/1000,current_rate_kbps=count(cur)*fps/n/1000,
                 psnr_y_db=ps[0],psnr_u_db=ps[1],psnr_v_db=ps[2],pct_current=100*(bits/count(cur)-1),pct_m=100*(bits/count(bitstreams['M'])-1),
                 sha256=sha(stream),rec=rec,checked=z['checked'],decoder=z['decoder']))
            print(k,method,bits,flush=True)
    save(r/'alt/alternates.csv',base)
if __name__=='__main__':process()

