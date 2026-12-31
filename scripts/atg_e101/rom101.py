"""E10.1 exact packed ROM. Pack the reachable threshold alphabet, not a trained subset."""
import itertools,math,struct,hashlib,sys,csv,collections
from pathlib import Path as P
def read(f):
    a=f.read_text().splitlines()
    model,n=map(int,a[0].split());assert len(a)==2*n+1
    tests=[]
    for p,q in zip(a[1::2],a[2::2]):
        x=list(map(int,p.split()));w=list(map(int,q.split()))
        assert len(w)==2**(len(x)//2)
        tests.append((tuple(zip(x[::2],x[1::2])),w))
    return tests
def levels(tests):
    f=collections.defaultdict(set)
    for j,t in tests:
        assert 0<=j<512 and 0<=t<65535
        f[j].add(t)
    return sorted((j,[0]+[x+1 for x in sorted(v)])for j,v in f.items())
def cells(tests):
    pairs=levels(tests)
    for vs in itertools.product(*(lv for j,lv in pairs)):
        x={j:v for (j,lv),v in zip(pairs,vs)}
        yield x,sum((x[j]<=t)<<b for b,(j,t)in enumerate(tests))
def capsule(tests,w):
    vs=[w[i]for x,i in cells(tests)]
    low=min(vs);width=(max(vs)-low).bit_length();assert 0<=width<=7
    cut=sorted(tests)
    # 3 bits for output width, followed by (9-bit field, 2-bit selector, 4/8/12/16-bit cutoff).
    word=width;at=3
    for i,t in cut:
        b=max(1,(t.bit_length()+3)//4)
        word|=(i+((b-1)<<9)+(t<<11))<<at;at+=11+4*b
    h=word.to_bytes((at+7)//8,'little')
    data=sum((q-low)<<(j*width)for j,q in enumerate(vs))
    return low,h,data.to_bytes((width*len(vs)+7)//8,'little'),len(vs),width
def decode_block(data,arity):
    v=int.from_bytes(data,'little')
    width=v&7;v>>=3;at=3;cut=[]
    for j in range(arity):
        i=v&511;nbits=((v>>9&3)+1)*4
        t=v>>11&((1<<nbits)-1);cut.append((i,t))
        v>>=11+nbits;at+=11+nbits
    assert cut==sorted(cut)
    raw=int.from_bytes(data[(at+7)//8:],'little')
    caps=levels(cut)
    length=math.prod(len(a)for i,a in caps)
    assert len(data)==(at+7)//8+(width*length+7)//8
    return cut,caps,[(raw>>(i*width))&((1<<width)-1)for i in range(length)]
def query(block,x):
    cut,radix,ws=block;idx=0
    for j,v in radix:
        idx=idx*len(v)+sum(x[j]>=k for k in v[1:])
    return ws[idx]
def compile_image(family,source,tag,code,arity,path):
    assert len(family)==1362 and set(family)==set(range(20))
    groups=[read(source/(str(g)+'.code'))for g in range(20)]
    n=sum(map(len,groups));full=n*(4*arity+2**arity)+1362+42+8
    vals=[];begins=[0];base=[];offset=[0];payload=b'';num=widths=headers=0
    for group in groups:
        m=0
        for t,w in group:
            assert len(t)==arity
            low,head,data,cells_n,bits=capsule(t,w)
            widths+=cells_n*bits;num+=cells_n;headers+=len(head)
            payload+=head+data;offset.append(len(payload));m+=low
        begins.append(len(offset)-1);base.append(m)
    step=2 if len(payload)<65536 else 3
    img=(struct.pack('<2sHBBH',b'N1',code,arity,step,n)+bytes(family)+struct.pack('<21H20h',*begins,*base)
        +b''.join(v.to_bytes(step,'little')for v in offset)+payload)
    path.write_bytes(img)
    res=check_image(source,path,family)
    assert res==num
    return dict(version=tag,identifier=hex(code),arity=arity,packets=n,logical_tests=n*arity,flat_coeff=n*2**arity,plain_bytes=full,active_codes=num,packed_payload_bits=widths,descriptor_bytes=headers,offset_bytes=step*(n+1),packed_bytes=len(img),checked=num,sha256=hashlib.sha256(img).hexdigest())
def check_image(source,path,family=None):
    img=path.read_bytes()
    sig,id0,arity,step,n=struct.unpack_from('<2sHBBH',img);assert sig==b'N1'
    if family is not None:assert img[8:1370]==family
    starts=struct.unpack_from('<21H',img,1370)
    origin=struct.unpack_from('<20h',img,1412);at=1452
    offset=[int.from_bytes(img[at+i*step:at+i*step+step],'little')for i in range(n+1)]
    body=img[at+step*(n+1):];assert offset[0]==0 and offset[-1]==len(body)
    assert starts[0]==0 and starts[-1]==n
    num=0
    for g in range(20):
        src=read(source/(str(g)+'.code'));assert len(src)==starts[g+1]-starts[g]
        bias=origin[g]
        for j,(t,w)in enumerate(src,starts[g]):
            b=decode_block(body[offset[j]:offset[j+1]],arity)
            assert sorted(t)==b[0]
            diff=set()
            for x,q in cells(t):
                diff.add(w[q]-query(b,x));num+=1
            assert len(diff)==1
            bias-=diff.pop()
        assert bias==0
    return num
if __name__=='__main__':
    root=P(__file__).resolve().parent
    folder=root/'rom'
    with (folder/'summary.csv').open()as f:rows=list(csv.DictReader(f))
    for v in rows:
        image=folder/(v['version']+'.rom')
        assert hashlib.sha256(image.read_bytes()).hexdigest()==v['sha256']
        assert check_image(root/'weights'/v['version'],image)==int(v['checked'])
    print('consistent threshold codes verified',sum(int(x['checked'])for x in rows))

