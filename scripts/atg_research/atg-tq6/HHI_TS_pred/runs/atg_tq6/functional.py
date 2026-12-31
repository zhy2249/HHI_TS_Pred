from verify6 import *
from gen import root6
def exe(n,app='DecoderApp',g=0):return root6(n,g)/'bin/release'/app
def build_sanity(n):
 d=F/f'probe{n}';d.mkdir(exist_ok=True);p=root6(n)
 # isolated probe: emit a private copy of each candidate output, without changing the normative reference image.
 f=p/'source/Lib/CommonLib/AdaptiveLoopFilterEcm.cpp'
 s=f.read_text();i=s.index('void AdaptiveLoopFilterEcm::tq5Reconstruct');z=s.index('  PelBuf out = base;',i)
 s=s[:z]+'''  std::vector<Pel> temp(size_t(base.width)*base.height);
  PelBuf out(temp.data(),base.width,base.height);
  out.copyFrom(base);
'''+s[z+len('  PelBuf out = base;'):]
 p0=s.index('  pic.tq5Bits.clear();',z);a=s.rindex('#if TQ5_MARKS',z,p0)
 s=s[:a]+'''  static FILE* fp=std::fopen("answer.bin","wb");
  if(!fp||fwrite(temp.data(),sizeof(Pel),temp.size(),fp)!=temp.size())std::abort();
'''+s[a:]
 f=d/'AdaptiveLoopFilterEcm.cpp';synced(f,s)
 codec.compile_src(p,f,'CommonLib',d/'probe.o')
 codec.link(p,'DecoderApp',[d/'probe.o'],d/'Check')
def test_sanity(pair):
 n,k=pair
 wd=F/f'probe{n}'/k;wd.mkdir(exist_ok=True,parents=True)
 m=case(k);src=m['stream'].read_bytes()
 f=wd/'tagged.bin';synced(f,old.signal(src,0xD660+n))
 r=wd/'base.yuv'
 dec=F/f'probe{n}/Check'
 text=codec.decoded(dec,f,wd,m['hashes'],'reference',r)
 assert sha(r)==meta(k)['rec']and f'TQ6 S{n} E10=0 identity=0xD66{n}'in text
 want=F/f'shadow/{k}/Y{min(n,2)if n!=3 else 1}.i16'
 a=np.fromfile(wd/'answer.bin','<i2');b=np.fromfile(want,'<i2')
 counts=int(np.count_nonzero(a!=b));print(n,k,len(a),'neq',counts,flush=True)
 assert counts==0
 return dict(profile=n,clip=k,mismatches=counts,pixels=len(a),md5=3,tool=sha(dec),candidate=sha(wd/'answer.bin'),reference=sha(r))
if __name__=='__main__':
 labels=list(map(int,sys.argv[1:]))
 with cf.ThreadPoolExecutor(2)as pool:
    list(pool.map(build_sanity,labels))
    for n in labels:
        out=list(pool.map(test_sanity,[(n,k)for k in dev+test]))
        write(F/f'check{n}.csv',out)
