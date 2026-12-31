from native101 import *
k='lowdelay_RaceHorsesC_s224_f3_q37'
def one(arg):
    cpu,tag=arg
    os.sched_setaffinity(0,{cpu})
    v=encode('E2'if tag=='Current'else tag,0 if tag=='Current'else 1,k,tag,REF/'EncoderApp'if tag=='Current'else None,default=True)
    print(tag,cpu,v['bits'],v['enc_cpu'],flush=True)
    return dict(tag=tag,core=cpu,**v)
with futures.ThreadPoolExecutor(3)as pool:pts=list(pool.map(one,[(2,'Current'),(7,'E2'),(10,'G1')]))
dump(R/'physical.csv',pts);sync()
