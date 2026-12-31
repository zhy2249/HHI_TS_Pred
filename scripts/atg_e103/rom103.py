"""Pack and round-trip the complete fixed E10.3 engine configuration."""
from common103 import *
from dag103 import decode,collect,atoms
from direct103 import instant,carrier
def compile_image(family,base,info,home):
    tag=info['tag'];design=info['design']
    if not countsByFrame:
        for x in rows(R/'resource/bit_counts.csv'):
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
                assert 0<=f<336 and 0<=t<4096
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
    if not (R/'map'/tag/'summary.json').exists():collect(base,R/'map'/tag)
    sig=json.loads((R/'map'/tag/'summary.json').read_text())
    return dict(version=tag,packets=len(blocks),fields=sig['fields'],signals=sig['signals'],tests=sig['slots'],unique=sig['unique'],local=sig['local'],flat=288+26*len(blocks),byte_aligned=288+29*len(blocks),flat_coeff=12*len(blocks)+(1 if design=='A'else 3),runs=len(segments),regular=n,reads=v,active=active,adjust=adjust,reads_mean=v/n,reads_max=max(map(len,preds)),cmp_mean=ops/n,cmp_max=5*max(map(len,preds)),features_mean=feat/n,before_row=early/v,prior_true_upper=hot/v,any_label_upper=labels/v,digest=sha(home/(tag+'.rom')))
countsByFrame={};list_of_keys={}
