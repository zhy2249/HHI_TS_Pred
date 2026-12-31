"""Pack and round-trip the complete fixed E10.3 engine configuration."""
from common11 import *
from dag103 import decode
from direct103 import instant,carrier
def compile_image(family,base,info,home):
    tag=info['tag'];design=info['design']
    if not countsByFrame:
        for x in rows((R if (R/'resource/bit_counts.csv').is_file()else R3)/'resource/bit_counts.csv'):
            countsByFrame[x['key'],int(x['frame']),int(x['g'])]=[int(x[j])for j in ['header','low','high']]
    assert len(family)==1362 and max(family)<20
    blocks=[];ids=[0];origin=[];small=[];levels=[];slots=[];book=[];preds=[]
    shape=rows(R/tag/'shape.csv')
    if (base/'rules').exists():
        mask=list(map(int,(base/'rules').read_text().split()));assert not any(mask[20:])
    else:mask=None
    strict=design in 'CE'or info.get('strict',False)
    labels=instant|{20,23,24,27,28,31,*range(309,315),329,330,331}
    for g in range(20):
        packet=list(decode(base/f'{g}.code'))
        list_of_keys[tag,g]=packet
        level=(mask[g]if mask else len(packet))
        assert len(packet)==int(shape[g]['packets'])and 0<=level<=len(packet)
        values=[]
        for l,s,tests,vec in packet:
            assert len(tests)==5 and len(vec)==32
            assert 0<=s<=4 and l<=0 and (-l>>s)<8 and l%2**s==0
            desc=(-l>>s)*8+s
            for f,t in tests:
                assert 0<=f<464 and 0<=t<4096
                desc=desc<<21|t<<9|f
            codes=[(v-l)>>s for v in vec]
            assert min(codes)>=0 and max(codes)<8
            word=sum(q<<(i*3)for i,q in enumerate(codes))
            unit=desc.to_bytes(14,'little')+word.to_bytes(12,'little')
            blocks.append(unit)
            decoded=int.from_bytes(unit[:14],'little')
            for f,t in reversed(tests):
                assert decoded&511==f and decoded>>9&4095==t
                decoded>>=21
            assert decoded&7==s and -((decoded>>3)<<s)==l
            assert all(l+(((word>>(i*3))&7)<<s)==v for i,v in enumerate(vec))
            terms=[f for i,(f,t)in enumerate(tests)if any(v!=vec[j^(1<<i)] for j,v in enumerate(vec))]
            src=set(terms)
            hot=bool(src&instant);dep=bool(src&carrier)
            if strict:assert not hot and not dep,(tag,g,src&instant,src&carrier)
            if design=='E':assert not(src&labels)
            values.append((len(terms),int(not dep),int(hot),int(bool(src&labels))))
        preds.append(values)
        slots.append(int(shape[g]['slot'])+1)
        levels.append(level);ids.append(len(blocks))
        origin.append(sum(p[0]for p in packet));small.append(sum(p[0]for p in packet[:level]))
        assert origin[-1]==int(shape[g]['bias'])
        book.append(dict(group=g,count=len(values),early=level,slot=slots[-1]-1,origin=origin[-1],cut_origin=small[-1],tests=sum(j[0]for j in values),before_row=sum(j[1]for j in values),touch_immediate=sum(j[2]for j in values),touch_label=sum(j[3]for j in values)))
    segments=[((i+1)<<5)|g for i,g in enumerate(family)if i+1==len(family)or family[i+1]!=g]
    assert len(segments)<=39
    check=bytearray()
    for e in segments:check+=bytes([e&31])*((e>>5)-len(check))
    assert check==family
    # 48-byte profile, 78 bytes of family bounds, 42 offsets, 40 lengths/slots, 80 origins.
    config=struct.pack('<H6B',info['sps'],ord(design),int(strict),len(segments),info['route'],5,3)
    config+=bytes([94,192,32,7 if design!='A'else 15,24,4,8,16,48,96,128,48,12,16,56,21,40,3])
    config+=struct.pack('<6H',7168,2688,16384,4096,1024,512)
    config=config.ljust(48,b'\0')
    head=config+struct.pack('<39H',*(segments+[0]*(39-len(segments))))+struct.pack('<21H',*ids)+bytes(levels+slots)+struct.pack('<40h',*(origin+small))
    assert len(head)==288
    (home/(tag+'.rom')).write_bytes(head+b''.join(blocks))
    slim=compact(home/(tag+'.crv'),head,list_of_keys,tag)
    dump(home/(tag+'_groups.csv'),book)
    counts=[0]*9
    for _,k,n,p in sources(PRIMARY):
        for x in rows(R/info['phase']/'priced'/k/'families.csv'):
            if x['method']!=info['model']:continue
            g=int(x['syntax']);rows0=preds[g];K=len(rows0);H=levels[g]
            calls=int(x['conditions']);assert calls%5==0
            counts[0]+=int(x['events']);counts[1]+=calls//5
            # Header events have 0 QP and no prediction in B--E. QP is fixed per active slice.
            if not K:assert calls==0;continue
            # A per-frame audit supplies actual (header, full, limited) activation counts.
            hist=countsByFrame[k,int(x['frame']),g]
            assert sum(hist)==int(x['events'])
            pop=[(K,hist[2]),(H,hist[1]),(K if design=='A'else 0,hist[0])]
            assert sum(j*cnt for j,cnt in pop)*5==calls,(tag,k,g,hist,K,H,calls)
            for j,cnt in pop:
                if not j:continue
                for i in range(4):counts[2+i]+=cnt*sum(e[i]for e in rows0[:j])
                counts[6]+=cnt
                if slots[g]:counts[7]+=cnt
                counts[8]+=cnt*len({f for _,_,key,_ in list_of_keys[tag,g][:j]for f,_ in key})
    n,v,ops,early,hot,labels,active,adjust,feat=counts
    seq=[p for g in range(20) for p in list_of_keys[tag,g]]
    used={f for l,s,k,v in seq for f,t in k}
    return dict(version=tag,kind='regular5',flat=288+26*len(blocks),compact=slim,fields=len(used),tests=5*len(blocks),unique=len({(f,t)for l,s,k,v in seq for f,t in k}),units=len(blocks),live_entries=32*len(blocks),values=int(info['cells']),regular=n,active=active,cmp_mean=ops/n,cmp_max=5*max(map(len,preds)),units_mean=v/n,units_max=max(map(len,preds)),height=1)
countsByFrame={};list_of_keys={}

def compact(path,head,banks,tag):
    # Tables are fixed at 96 bits per packet. Predicates use common field
    # numbers and bounded threshold alphabets. Include all boundary offsets.
    seq=[p for g in range(20) for p in banks[tag,g]]
    width={}
    for a,b,k,v in seq:
        for f,t in k:width[f]=max(width.get(f,0),t.bit_length())
    keys=sorted(width);bits=[]
    def put(x,n):
        assert x>=0 and x<1<<n,(x,n)
        bits.extend((x>>i)&1 for i in range(n))
    put(len(keys),8)
    for f in keys:put(f,9);put(width[f],4)
    offsets=[]
    payload=[]
    for g in range(20):
        offsets.append(len(bits))
        for l,s,k,v in banks[tag,g]:
            put(-l>>s,3);put(s,3)
            for f,t in k:put(keys.index(f),8);put(t,width[f])
            payload.extend(sum(((x-l)>>s)<<(i*3) for i,x in enumerate(v)).to_bytes(12,'little'))
    offsets.append(len(bits))
    enc=bytearray((len(bits)+7)//8)
    for j,b in enumerate(bits):enc[j//8]|=b<<(j%8)
    # Independently addressable family spans; no entropy coding or cross-family dependencies.
    raw=head+struct.pack('<21H',*offsets)+bytes(enc)+bytes(payload)
    path.write_bytes(raw)
    raw=path.read_bytes()
    pos=330*8
    def get(n):
        nonlocal pos
        v=sum(((raw[j//8]>>(j%8))&1)<<(j-pos)for j in range(pos,pos+n))
        pos+=n;return v
    pairs=[(get(9),get(4))for _ in range(get(8))]
    idx=struct.unpack_from('<21H',raw,126)
    spans=struct.unpack_from('<21H',raw,288)
    base=330+(spans[-1]+7)//8
    for g in range(20):
        pos=(330*8)+spans[g]
        got=[]
        for j in range(idx[g],idx[g+1]):
            z=get(3);s=get(3)
            key=[]
            for _ in range(5):
                f,w=pairs[get(8)];key.append((f,get(w)))
            value=int.from_bytes(raw[base+12*j:base+12*(j+1)],'little')
            got.append((-(z<<s),s,key,[(((value>>(3*i))&7)-z)<<s for i in range(32)]))
        assert pos==330*8+spans[g+1] and got==banks[tag,g]
    assert base+12*idx[-1]==len(raw)
    return len(raw)
def tree(info):
    tag=info['tag'];ph=info['phase'];model=info['model'];base=R/ph/model
    summaries=[]
    used=set();cuts=set();height=0
    for g in range(20):
        text=iter((base/f'{g}.code').read_text().splitlines())
        cnt=int(next(text));nodes=0;deep=0
        for j in range(cnt):
            n=int(next(text))
            verts=[list(map(int,next(text).split()))for _ in range(n-1)]
            assert len(next(text).split())==n;nodes+=n-1
            def path(q):
                if q<0:return 0
                f,t,l,r=verts[q];used.add(f);cuts.add((f,t))
                return 1+max(path(l),path(r))
            h=path(0);height=max(height,h);deep+=h
        summaries.append(dict(group=g,units=cnt,tests=nodes,deep=deep))
    n=units=tests=active=0
    for sc,k,sz,p in sources(PRIMARY):
        for x in rows(R/ph/'priced'/k/'families.csv'):
            if x['method']!=model:continue
            g=int(x['syntax']);header,lo,hi=countsByFrame[k,int(x['frame']),g]
            assert int(x['events'])==header+lo+hi
            n+=int(x['events']);v=lo+hi
            active+=v;units+=v*summaries[g]['units'];tests+=int(x['conditions'])
            assert int(x['conditions'])<=v*summaries[g]['deep']
    nodes=sum(x['tests']for x in summaries);trees=sum(x['units']for x in summaries)
    assert nodes==info['nodes'] and trees==info['trees']
    if ph=='Tree':
        flat=info['bytes']+1362+2+4
        # Same preorder format as Front, no removal of nodes or precision.
        compact=1532+nodes*6+trees*3
        # Signed leaf values at scale 1024, two bytes per leaf, inline duplication possible in the compiler.
        values=2*(trees+nodes)
    else:
        flat=compact=info['bytes'];values=2*(trees+nodes)
    return dict(version=tag,kind=ph,flat=flat,compact=compact,fields=len(used),tests=nodes,unique=len(cuts),units=trees,live_entries=trees+nodes,values=values,regular=n,active=active,cmp_mean=tests/n,cmp_max=max(x['deep']for x in summaries),units_mean=units/n,units_max=max(x['units']for x in summaries),height=height)
def sizes(tags):
    data=[]
    for name in ['Current']+tags:
        exe=(REF if name=='Current'else R/'versions'/name)/'DecoderApp'
        z=subprocess.check_output(['size','-A',exe],text=True)
        sizes={a.split()[0]:int(a.split()[1])for a in z.splitlines()if a.startswith('.')}
        r=dict(tag=name,sha=sha(exe),binary=exe.stat().st_size,text=sizes['.text'],rodata=sizes['.rodata'],data=sizes['.data'],bss=sizes['.bss'])
        data.append(r)
    dump(R/'resource/sizes.csv',data)
def main(tags):
    root=R/'resource';root.mkdir(exist_ok=True)
    data=[]
    for tag in tags:
        info=json.loads((R/tag/'version.json').read_text())
        if info['phase']in ('Orbit','Budget'):
            q=compile_image((R3/'resource/E2.family').read_bytes(),R/info['phase']/info['model'],info,root)
        elif info['phase']=='Phys':
            q=dict(version='H1',kind='analytic',flat=1146+78+48,compact=1146+78+48,fields='',tests='',unique='',units='',live_entries=573,values=1146,regular=32291633,active='',cmp_mean='',cmp_max='',units_mean='',units_max='',height='')
        else:q=tree(info)
        print(tag,q['compact'],q['regular'],q['cmp_mean'],flush=True);data.append(q)
    dump(root/'costs.csv',data);sizes(tags);sync()
if __name__=='__main__':main(sys.argv[1:])


