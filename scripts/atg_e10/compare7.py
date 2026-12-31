from native import *
def measure():
    os.sched_setaffinity(0,{4})
    app=checkapp('U3');papp=checkapp('U3p')
    groups=list(sources(PRIMARY))
    data=[];base=R/'compare7'
    cases=[('Current',-1),('U3',1),('U3p',1)]
    for cycle in range(2):
        for sc,k,n,folder in groups:
            shift=(sum(k.encode())+cycle//2)%3
            order=cases[shift:]+cases[:shift]
            if cycle%2:order.reverse()
            for slot,(tag,id0) in enumerate(order):
                bit=folder/'input.bin' if id0==-1 else R/'U3/streams'/roster('U3')[id0]/k/'stream.bin'
                exe={'Current':REF/'DecoderApp','U3':app,'U3p':papp}[tag]
                dest=base/'timed'/k/str(cycle)/f'{tag}_{id0}'
                data.append(dict(method=tag,cycle=cycle,slot=slot,core=4,**decode(tag,exe,id0,bit,dest,k,n,folder,rawout=False)))
            dump(base/'time.csv',data);print('same bitstreams',cycle,k,len(data),flush=True)
    vals=[]
    for tag,id0 in cases:
        v=sum(x['cpu']for x in data if (x['method'],x['profile'])==(tag,id0))
        vals.append(dict(name=tag,profile=id0,cpu=v,points=28,rounds=2,ratio=100*v/vals[0]['cpu']if vals else 100.))
    dump(base/'summary.csv',vals);print(vals,flush=True);sync()
if __name__=='__main__':measure()
