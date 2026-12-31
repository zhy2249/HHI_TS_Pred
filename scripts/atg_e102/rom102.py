"""Serialize every descriptor, including all unused predicate slots in a retained cell."""
from common102 import *
from deploy_compact import readrule,expanded
import collections
def compile_image(family,base,info,home):
    tag=info['tag'];gate=info.get('gate',0);phase=info['phase'];model=info['model'];kind=info['kind']
    shape=rows(R/tag/'shape.csv');prefix=list(map(int,(R/tag/'prefix.txt').read_text().split()))if (R/tag/'prefix.txt').exists()else[0]*20
    assert len(family)==1362 and len(prefix)==20
    z,refs=expanded()
    def ancestry(f):
        s={f}
        for g in refs(z[f]):s.update(ancestry(g))
        return s
    raw={k for k,x in z.items()if re.search(r'\b(r|a\.r)\b',x)}
    # An address reading any explicit outcome, including a possibly immediately preceding visit.
    outcome={19,23,27,31,33,196,197,200,201,230,234,235,301,304,308,309,310,311,312,313,314,315,316,317,318,319,320,328,329,330,331,333,*range(260,280)}
    indices=[0];origins=[];packs=[];stats=[];preds=[]
    for g,v in enumerate(shape):
        k,w,b,blocks=readrule(base/f'{g}.code')
        if gate in (1,7)and g==12:blocks=[]
        assert k==kind and w==6 and b==4
        origin=0;counter=[]
        for l,s,key,vec in blocks:
            if not any(vec):continue
            assert 0<=-l<=255 and 0<=s<=4 and 0<=(-l)>>s<=15
            prefixbytes=bytes([-l,s])+b''.join(((t<<9)+f).to_bytes(3,'little') for f,t in key)
            perm=[(t-l)>>s for t in vec]
            data=bytes(perm[i]+16*perm[i+32]for i in range(32));unit=prefixbytes+data
            assert len(unit)==52
            axis=[int.from_bytes(unit[j:j+3],'little')for j in range(2,20,3)]
            assert [(x&511,x>>9)for x in axis]==key
            assert all(-unit[0]+(((unit[20+j%32]>>(4*(j//32)))&15)<<unit[1])==v0 for j,v0 in enumerate(vec))
            used=[f for i,(f,t)in enumerate(key)if any(vec[j]!=vec[j^(1<<i)]for j in range(64))]
            anc=set().union(*(ancestry(f) for f in used))
            reads=bool(outcome&anc or set(used)&{16,20,24,28})
            early=not bool(anc&raw)
            if tag in ('U1','K0','K1'):assert early
            if info['blind']:assert not reads
            origin+=l;counter.append((len(used),int(early),int(reads)))
            packs.append(unit)
        assert int(v['packets'])==len(counter) and int(v['bias'])==origin
        origins.append(origin);indices.append(len(packs));preds.append(counter)
        stats.append(dict(syntax=g,count=len(counter),limit=prefix[g],slot=v['slot'],bias=origin,active_tests=sum(i[0]for i in counter),before_row=sum(i[1]for i in counter),direct_label=sum(i[2]for i in counter)))
    dump(home/(tag+'_groups.csv'),stats)
    # Configuration is independent of the executable. All other constants are fixed ISA operations.
    header=struct.pack('<H6B',info['sps'],kind,int(info['blind']),info['route'],gate,int(any(prefix)),1)
    rules=bytes(prefix)+bytes(1+int(r['slot'])for r in shape)+bytes([128,7,21,18,12,6,16,48,96,24,10,8,4,15,94,48])
    start=header+family+struct.pack('<21H20h',*indices,*origins)+rules
    assert len(start)==1508
    blob=start+b''.join(packs)
    assert list(struct.unpack_from('<21H',blob,1370))==indices
    (home/(tag+'.rom')).write_bytes(blob)
    # Equivalent tight representation: ordinal field=9, threshold=13, step/log=3, small origin=4.
    familybits=sum(g<<(5*i)for i,g in enumerate(family))
    assert all(((familybits>>(5*i))&31)==v for i,v in enumerate(family))
    zipped=header+familybits.to_bytes(852,'little')+start[1370:]
    for pack in packs:
        s=pack[1];x=(pack[0]>>s)*8+s
        assert ((x>>3)<<s)==pack[0]
        for j in range(2,20,3):
            w0=int.from_bytes(pack[j:j+3],'little');assert w0<2**22
            x=(x<<22)|w0
        desc=x.to_bytes(18,'little');q=int.from_bytes(desc,'little')
        for j in range(17,1,-3):
            assert (q&((1<<22)-1))==int.from_bytes(pack[j:j+3],'little')
            q>>=22
        assert (q&7)==s and ((q>>3)<<s)==pack[0]
        zipped+=desc+pack[20:]
    (home/(tag+'.tight')).write_bytes(zipped)
    totals=[0]*6;calls=collections.Counter()
    for _,key,n,_ in sources(PRIMARY):
        for v in rows(R/phase/'priced'/key/'families.csv'):
            if v['method']!=model:continue
            g=int(v['syntax']);p=preds[g];n1=int(v['events']);tests=int(v['conditions']);assert tests%6==0;np=tests//6
            totals[0]+=n1;totals[1]+=np
            if len(p)==0:assert not np;continue
            lo=prefix[g]
            if lo==len(p):lo=0
            full,remainder=divmod(np-lo*n1,len(p)-lo)
            assert not remainder and 0<=full<=n1,(key,g,lo,len(p),np,n1)
            for m,a in [(len(p),full),(lo,n1-full)]:
                if not m:continue
                totals[2]+=a*sum(t[0]for t in p[:m]);totals[3]+=a*sum(t[1]for t in p[:m])
                totals[4]+=a*sum(t[2]for t in p[:m]);totals[5]+=a
                calls[g]+=a
    n,v,c,h,l,a=totals
    return dict(version=tag,packets=len(packs),flat=len(blob),tight=len(zipped),flat_coeff=32*len(packs),extra=1508,regular=n,active=a,active_ratio=a/n,reads=v,reads_mean=v/n,max_reads=max(map(len,preds)),comparison_mean=c/n,comparison_upper=6*v/n,comparison_max=6*max(map(len,preds)),pre_row=h/v,may_read_label=l/v,calibrated=sum(calls[g]for g in range(20)if int(shape[g]['slot'])>=0),rom_digest=sha(home/(tag+'.rom')),tight_digest=sha(home/(tag+'.tight')))

