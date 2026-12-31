from base import *
def replace(s,key,val):
 assert s.count(key)==1,(key,s.count(key))
 return s.replace(key,val)
def alter(lib,name,code,folder,g):
 f=folder/(name+'.cpp');synced(f,code);obj=f.with_suffix('.o')
 codec.compile_src(m1(g),f,lib,obj)
 return obj
def instrument(g):
 src=m1(g)/'source/Lib/DecoderLib';d=V/'instrument'/str(g)
 d.mkdir(exist_ok=True,parents=True)
 a=(src/'BinDecoder.cpp').read_text()
 a=replace(a,'  const unsigned majority=row>>8;', '  tq5_raw=raw; tq5_row=row;\n  const unsigned majority=row>>8;')
 a='thread_local int tq5_raw=-1,tq5_row=-1;\n'+a
 b=(src/'CABACReader.cpp').read_text()
 b='''#include <cstdio>
extern thread_local int tq5_raw,tq5_row;
namespace log5 {
thread_local int poc,x,y,w,h;thread_local bool on=false;
thread_local int sig,raw,sc;
}
'''+b
 key='  cctx.setScanPosLast(tu.lastPos[compID]);'
 start=b.index('void CABACReader::residual_coding_coef(');end=b.index('void CABACReader::residual_coding_sign(')
 b=b[:start]+replace(b[start:end],key,key+'''
  { const auto &bb=tu.blocks[compID];log5::on=(compID==COMP_Y&&bb.width>=4&&bb.width<=32&&bb.height>=4&&bb.height<=32);
    log5::poc=tu.cs->slice->m_poc;log5::x=bb.x;log5::y=bb.y;log5::w=bb.width;log5::h=bb.height; }
''')+b[end:]
 end=b.index('void CABACReader::residual_codingTS(');tail=b[end:];b=b[:end]
 key='    unsigned sigFlag = (!numNonZero && nextSigPos == inferSigPos);'
 b=replace(b,key,key+'\n    log5::sig=log5::raw=log5::sc=-1;')
 key='      sigFlag                 = m_binDecoder.decodeBin(sigCtxId);'
 b=replace(b,key,key+'\n      log5::sig=tq5_row; log5::raw=tq5_raw;log5::sc=int(sigCtxId);')
 key='        gtX            = m_binDecoder.decodeBin(ctxId);'
 b=replace(b,key,key+'''
        if(log5::on){
          static FILE* out=std::fopen("rows.bin","wb");if(!out)std::abort();
          int line[]={log5::poc,log5::x,log5::y,log5::w,log5::h,cctx.scanPosLast(),nextSigPos,
                     blkPos,state,log5::sc,log5::raw,log5::sig,int(ctxOff),k,int(ctxId),tq5_raw,tq5_row,int(gtX),
                     spectral10?int(spectral10[2]):-1,spectral10?int(spectral10[3]):-1};
          if(fwrite(line,sizeof(line),1,out)!=1)std::abort();
        }''')
 b+=tail
 objs=[alter('DecoderLib',n,s,d,g)for n,s in [('BinDecoder',a),('CABACReader',b)]]
 codec.link(m1(g),'DecoderApp',objs,d/'Rows')
 print('built',g,flush=True)
def capture(spec):
 k,g=spec;d=wdir(k,g);f=d/'stream.bin';a=load(d/'meta.json');prog=V/f'instrument/{g}/Rows'
 assert sha(f)==a['stream']
 with tempfile.TemporaryDirectory(dir=d)as wd:
    rec=P(wd)/'rec.yuv'
    log=codec.decoded(prog,f,d,case(k)['hashes'],'rows',rec)
    assert sha(rec)==a['rec']and f'group={g} identity=0x'+a['marker']in log
 n=(d/'rows.bin').stat().st_size//80;assert n>0 and (d/'rows.bin').stat().st_size==80*n
 save(d/'rows.json',dict(sha=sha(d/'rows.bin'),n=n,prog=sha(prog)))
 print(k,g,n,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:
    if 'build'in sys.argv:list(pool.map(instrument,[2,3]))
    for mode,keys in [('dev',dev),('test',test)]:
        if mode in sys.argv:list(pool.map(capture,[(k,g)for k in keys for g in (2,3)]))
