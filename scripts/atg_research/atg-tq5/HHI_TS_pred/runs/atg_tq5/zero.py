from extract import *
def prepare_rows(g):
 work=V/'zeros'/str(g);work.mkdir(exist_ok=True,parents=True)
 prev=V/'instrument'/str(g);s=(prev/'CABACReader.cpp').read_text()
 a='      log5::sig=tq5_row; log5::raw=tq5_raw;log5::sc=int(sigCtxId);'
 s=replace(s,a,a+'''
      if(log5::on){
        static FILE* out=std::fopen("sig.bin","wb");
        int a[]={log5::poc,log5::x,log5::y,log5::w,log5::h,cctx.scanPosLast(),nextSigPos,blkPos,state,
                 int(sigCtxId),tq5_raw,tq5_row,int(sigFlag),spectral10?int(spectral10[2]):-1,spectral10?int(spectral10[3]):-1};
        if(!out||std::fwrite(a,sizeof(a),1,out)!=1)std::abort();
      }''')
 q=alter('DecoderLib','CABACReader',s,work,g)
 codec.link(m1(g),'DecoderApp',[prev/'BinDecoder.o',q],work/'S')
def gather(spec):
 k,g=spec;d=wdir(k,g);m=load(d/'meta.json')
 with tempfile.TemporaryDirectory(dir=d)as td:
    path=P(td)
    codec.decoded(V/f'zeros/{g}/S',d/'stream.bin',path,case(k)['hashes'],'sig',path/'rec.yuv')
    assert sha(path/'rec.yuv')==m['rec']and sha(path/'rows.bin')==sha(d/'rows.bin')
    synced(d/'sig.bin',(path/'sig.bin').read_bytes())
 print('ok',k,g,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
    if 'build'in sys.argv:list(pool.map(prepare_rows,(2,3)))
    keys=dev if 'dev'in sys.argv else test
    list(pool.map(gather,[(k,g)for k in keys for g in (2,3)]))
