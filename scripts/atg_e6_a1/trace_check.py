#!/usr/bin/env python3
"""Read only the five old Current substreams specified in trace_plan.md.
No encoder build. No original samples. Integer arithmetic coding is simulated.
"""
import sys, math, struct, hashlib, json, functools, re
from pathlib import Path

TRAIN=("BasketballDrill_s192_q32",0)
HOLD=[(name,i) for name in ("BQMall_s256_q32","KristenAndSara_s256_q32") for i in (0,1)]
EP,STOP=65534,65535
NAMES=("value","is_sig","unexpected","xor")
RENORM=(6,5,4,4,3,3,3,3)+(2,)*8+(1,)*16
def digest(data):
    return hashlib.sha256(data).hexdigest()

def classes(root):
    raw=(root/"ctx.txt").read_bytes()
    result={}
    for line in raw.decode().splitlines():
        a,b,name=line.split()
        m=re.fullmatch(r"(SigFlag|GtxFlag)(?:NST|CtxSetSwitch)?\[(\d+)\]",name)
        if not m: continue
        # ctxMapping[1]=1 in ContextModelling.h, two channels per mapping.
        g=0 if m[1]=="SigFlag" else (1 if int(m[2])//2==1 else 2)
        for t in range(int(a),int(a)+int(b)):
            assert t not in result
            result[t]=g
    assert len(result)==3*(90+176)
    return result,digest(raw)

def source(root,key):
    name,i=key
    folder=root/"windows"/name
    buf=(folder/f"{i}.ev").read_bytes()
    ref=(folder/f"{i}.rbsp").read_bytes()
    events=list(struct.iter_unpack("<HHHBB",buf))
    assert events[-1][0]==STOP and events[-1][-1]==1
    assert all((c<1362 or c in {EP,STOP}) and x in (0,1) for c,_,_,_,x in events)
    return events,ref,dict(key=f"{name}/{i}",events=len(events),ev=digest(buf),rbsp=digest(ref))

def p(row):return (row+.5)/512
@functools.lru_cache(None)
def correct(row,offset):
    odds=2.0**(offset/16)
    return min(511,max(0,int(512*p(row)*odds/(p(row)*odds+1-p(row)))))
def nll(row,y):
    return -math.log2(p(row if y else 511-row))
def fit(records,k):
    sums=[0.]*k
    ns=[0]*k
    for group,row,y in records:
        sums[group]+=y-p(row)
        ns[group]+=1
    return [max(-16,min(16,round(64*x/(n*math.log(2))))) if n else 0
            for x,n in zip(sums,ns)]

class Memory:
    def __init__(self,policy):
        self.policy=policy
        self.h=0
        self.index=0
    def read(self):
        return self.h if self.policy and self.index and self.index%self.policy["period"]==0 else None
    def advance(self,g,row,y):
        if not self.policy:return
        name=self.policy["rule"]
        if self.index%self.policy["period"]==0:
            self.h=int(g==0) if name=="is_sig" else y^(row>>8) if name=="unexpected" else y
        elif name=="xor":
            self.h^=y
        self.index+=1

def learning(events,kind):
    dataset=[(kind[c],a>>6,x) for c,a,_,_,x in events if c in kind]
    bias=fit(dataset,3)
    pool=[]
    for period in [1,2,4,8]:
        for name in NAMES:
            policy=dict(period=period,rule=name)
            m=Memory(policy)
            data=[]
            for g,row,y in dataset:
                z=m.read()
                if z is not None:data.append((2*g+z,correct(row,bias[g]),y))
                m.advance(g,row,y)
            params=fit(data,6)
            saving=math.fsum(nll(r,y)-nll(correct(r,params[j]),y) for j,r,y in data)
            pool.append((saving,dict(**policy,params=params)))
    best=max([(0.,None)]+pool,key=lambda x:x[0])
    return bias,best[1],round(best[0],8)

def model(c,old,kind,bias,policy,m):
    if c not in kind:return old
    g=kind[c]
    q=correct(old,bias[g])
    z=m.read()
    return q if z is None else correct(q,policy["params"][2*g+z])

def encode(events,kind,bias,policy,ref=None):
    # Use an unbounded low register. Extract the whole code only once.
    v,low,k=510,0,0
    m=Memory(policy)
    nominal=interval=0.
    changes=targets=0
    bygroup=[0]*3
    price=[0.,0.,0.]
    for it,(c,a,vin,ell,y) in enumerate(events):
        if c==EP:
            low=(low<<1)+y*v
            interval+=1
            k+=1
            continue
        if ref is not None:assert v==vin,(it,v,vin)
        if c==STOP:
            assert it==len(events)-1 and y==1 and ell==2
            vstop=v
            interval+=math.log2(v/2)
            low=(low+v-2)<<7
            k+=7
            v=256
            continue
        old=a>>6
        assert old<512
        q=model(c,old,kind,bias,policy,m)
        y_mps=q>>8
        lps=1+((v*min(q,511-q))>>9)
        if ref is not None:assert lps==ell
        rest=v-lps
        changes+=int(old!=q)
        if y==y_mps:
            sub=rest
            inc=int(rest<256)
        else:
            low+=rest
            sub=lps
            inc=RENORM[lps>>3]
        interval+=math.log2(v/sub)
        if c in kind:
            g=kind[c]
            bygroup[g]+=1
            nominal+=nll(q,y)
            price[g]+=nll(q,y)
            targets+=1
            m.advance(g,old,y)
        low<<=inc
        v=sub<<inc
        k+=inc
        assert 64<=v<=511
    assert abs(interval-(k+math.log2(510/256)))<1e-5
    bits=k+2
    pad=(-bits)%8
    buf=((((low>>8)<<1)|1)<<pad).to_bytes((bits+pad)//8,'big')
    if ref is not None:assert buf==ref
    return buf,dict(targets=targets,group_counts=bygroup,changed=changes,model=round(nominal,7),
                    class_costs=[round(x,7) for x in price],interval=round(interval,7),
                    k=k,pre_stop_width=vstop,rbsp_bits=len(buf)*8,output_hash=digest(buf))

def inverse(events,kind,bias,policy,buf):
    # Separate byte-renormalizing inverse, infers every bit before comparison.
    v=510
    window=int.from_bytes(buf[:2],"big")
    need=-8
    i=2
    m=Memory(policy)
    for index,(c,a,_,_,truth) in enumerate(events):
        if c==EP:
            window*=2;need+=1
            if need>=0:
                window+=buf[i];i+=1;need=-8
            y=int(window>=(v<<7))
            window-=y*(v<<7)
        elif c==STOP:
            y=int(window>=((v-2)<<7))
            assert index==len(events)-1
        else:
            row=model(c,a>>6,kind,bias,policy,m)
            y=int(row>=256)
            small=(v*(511-row if y else row))//512+1
            v-=small
            if window<v*128:
                shift=int(v<256)
            else:
                window-=128*v
                y^=1
                v=small
                shift=min(6,9-small.bit_length())
            v*=1<<shift
            window*=1<<shift
            need+=shift
            if need>=0:
                window+=buf[i]<<need;i+=1;need-=8
            if c in kind:m.advance(kind[c],a>>6,y)
        assert y==truth,(index,c,y,truth)
    assert i==len(buf) and ((buf[-1]<<(8+need))&255)==128

def check(root):
    kind,sig=classes(root)
    train,_,_=source(root,TRAIN)
    bias,policy,fit_gain=learning(train,kind)
    results=dict(ctx_hash=sig,bias=bias,policy=policy,train_model_gain=fit_gain,streams=[])
    print("fixed model",bias,policy,"fit gain",fit_gain,flush=True)
    for key in [TRAIN]+HOLD:
        events,ref,info=source(root,key)
        for name,b,rule in [("base",[0]*3,None),("cal",bias,None),("mem",bias,policy)]:
            buf,record=encode(events,kind,b,rule,ref if name=="base" else None)
            inverse(events,kind,b,rule,buf)
            info[name]=record
        results["streams"].append(info)
        print(info["key"],info["base"]["group_counts"],[(name,info[name]["model"],info[name]["k"],
                  info[name]["rbsp_bits"]) for name in ("base","cal","mem")],flush=True)
    return results

if __name__=="__main__":
    if not __debug__: raise RuntimeError("Assertions must be enabled.")
    output=check(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(output,indent=2)+"\n",encoding="utf-8")

