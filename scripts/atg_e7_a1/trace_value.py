#!/usr/bin/env python3
"""E7-A1: finite offline likelihood test. Does not call any codec.
Uses the E6-A1 Current trace format and inverse arithmetic check.
"""
import sys, math, struct, hashlib, json, functools, re
from pathlib import Path
from itertools import product
TRAIN=("PartyScene_s96_q32",0)
HOLD=[("RaceHorsesC_s128_q32",0),("FourPeople_s352_q32",0)]
EP,STOP=65534,65535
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
def encode(events,kind,bias,policy,ref=None):
    # Use an unbounded low register. Extract the whole code only once.
    v,low,k=510,0,0
    high=tail=0
    m=Memory(policy)
    nominal=interval=0.
    changes=targets=0
    bygroup=[0]*3
    price=[0.,0.,0.]
    for it,(c,a,vin,ell,y) in enumerate(events):
        if c==EP:
            m.other()
            low=(low<<1)+y*v
            tail+=1
            interval+=1
            k+=1
            continue
        if ref is not None:assert v==vin,(it,v,vin)
        if c==STOP:
            assert it==len(events)-1 and y==1 and ell==2
            vstop=v
            interval+=math.log2(v/2)
            low=(((high<<tail)+low+v-2)<<7)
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
        else: m.other()
        low<<=inc
        tail+=inc
        if tail>=256:
            high=(high<<tail)+low
            tail=low=0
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
            m.other()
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
            else:m.other()
        assert y==truth,(index,c,y,truth)
    assert i==len(buf) and ((buf[-1]<<(8+need))&255)==128


PAIRS=((0,1),(0,2),(1,2))
OFFSETS=sorted(range(-16,17),key=lambda a:(abs(a),a))
def apply(op,s,x):
    return (s,x,1-x,s^x,1^(s^x),s&x,s|x)[op]
def policy_table(ops):
    return [[apply(op,s,y) for y in range(2)] for s in range(2) for op in ops]

class Memory:
    def __init__(self,pol):
        self.pol=pol
        self.h=0
        self.path=False
        self.ops=policy_table(pol['ops']) if pol['mode']=='machine' else None
    def cell(self,g):
        if self.pol["mode"]=="entry":
            if g==1:return 1+int(self.path)
            return 0 if g==0 else 3
        return g*self.pol["states"]+self.h
    def other(self):
        self.path=False
    def advance(self,g,old,y):
        if self.ops is not None:
            self.h=self.ops[3*self.h+g][y]
        elif self.pol["mode"]=="pair":
            pair=self.pol['pair']
            if g==pair[0]: self.h=(self.h&2)+y
            elif g==pair[1]:self.h=(self.h&1)+2*y
        self.path=(g==0 and y==1)
def model(c,old,kind,bias,policy,m):
    if c not in kind:return old
    return correct(old,bias[m.cell(kind[c])])

def train_data(events,kind):
    path=False; data=[]
    for c,a,_,_,y in events:
        g=kind.get(c,-1)
        if g>=0:
            data.append((g,a>>6,y,path))
            if len(data)==32768:break
        path=(g==0 and y==1)
    return data
def quantized_prices():
    return [[int(32768*nll(correct(row,a),y)+.5) for a in OFFSETS]
            for row in range(512) for y in (0,1)]
def fit(data,prices,policy):
    m=Memory(policy)
    cnt=[{} for _ in range(4 if policy['mode']=='entry' else 3*policy['states'])]
    for g,r,y,flag in data:
        m.path=flag
        z=cnt[m.cell(g)]
        key=2*r+y
        z[key]=z.get(key,0)+1
        m.advance(g,r,y)
    bias=[];total=0
    for z in cnt:
        sums=[0]*len(OFFSETS)
        for key,n in z.items():
            for i,v in enumerate(prices[key]):sums[i]+=v*n
        value=min(sums)
        bias.append(OFFSETS[sums.index(value)])
        total+=value
    return dict(**policy,bias=bias,loss32768=total)
def choose(data):
    prices=quantized_prices()
    baseline=dict(mode='base',states=1,bias=[0,0,0],
        loss32768=sum(prices[2*r+y][0] for _,r,y,_ in data))
    cal=fit(data,prices,dict(mode="base",states=1))
    entry=fit(data,prices,dict(mode='entry',states=2))
    snapshot=[fit(data,prices,dict(mode="pair",states=4,pair=p)) for p in PAIRS]
    seen={}
    best_pair=[]
    for i,j in PAIRS:
        pool=[]
        for x,y in product(range(7),repeat=2):
            ops=[0]*3; ops[i]=x;ops[j]=y
            key=tuple(ops)
            if key not in seen:
                seen[key]=fit(data,prices,dict(mode='machine',states=2,ops=ops))
            pool.append(seen[key])
        best_pair.append(min(pool,key=lambda k:k['loss32768']))
    assert len(seen)==127
    def best(xs):return min(xs,key=lambda k:k['loss32768'])
    sel=best(snapshot)
    locked=dict(current=baseline,calibration=cal,
                entry=entry,snapshot=sel,
                single=best(v for k,v in seen.items() if sum(x!=0 for x in k)<=1),
                affine=best(v for k,v in seen.items() if max(k)<=4),
                separated=best_pair[PAIRS.index(sel['pair'])],
                joint=best(best_pair))
    assert locked['joint']['loss32768']<=locked['separated']['loss32768']
    assert locked['joint']['loss32768']<=locked['affine']['loss32768']
    return dict(locked=locked,snapshot=snapshot,compressed=best_pair,
          candidates=len(seen),fitting_count=len(data))

def check(root,dest):
    kind,sig=classes(root)
    events,_,info=source(root,TRAIN)
    learned=choose(train_data(events,kind))
    del events
    fitted=dict(ctx_hash=sig,train=info,fit=learned)
    # Save the entire fit before accessing either held-out trace.
    blob=json.dumps(fitted,sort_keys=True,indent=2).encode()
    dest.with_suffix('.lock.json').write_bytes(blob)
    print("frozen",digest(blob),flush=True)
    for name,q in learned['locked'].items():print(name,q,flush=True)
    result=dict(**fitted,locked_hash=digest(blob),streams=[])
    for key in HOLD:
        events,ref,info=source(root,key)
        # The landmark concerns adjacency in the FULL, not filtered, sequence.
        count=[0,0]
        for i,(c,a,_,_,x) in enumerate(events):
            if kind.get(c)==0 and x==1:
                assert i+1<len(events) and kind.get(events[i+1][0])==1
            if kind.get(c)==1:
                count[int(i>0 and kind.get(events[i-1][0])==0 and events[i-1][-1]==1)]+=1
        info['entry_counts']=count
        cache={}
        print(info['key'],count,flush=True)
        for name,q in learned['locked'].items():
            fingerprint=json.dumps(q,sort_keys=True)
            if fingerprint not in cache:
                buf,stats=encode(events,kind,q['bias'],q,ref if name=='current' else None)
                inverse(events,kind,q['bias'],q,buf)
                cache[fingerprint]=stats
            info[name]=cache[fingerprint]
            a=info["current"];b=info[name]
            print(name,round(a['model']-b['model'],4),a['k']-b['k'],a['rbsp_bits']-b['rbsp_bits'],flush=True)
        result['streams'].append(info)
    return result

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Assertions must be active")
    out=Path(sys.argv[2])
    result=check(Path(sys.argv[1]),out)
    out.write_text(json.dumps(result,indent=2)+"\n")

