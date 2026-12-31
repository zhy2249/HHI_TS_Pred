"""Prepare small review tables; never infer a video experiment from a nominal score."""
import csv,sys,itertools,struct,statistics,hashlib,json,math,os
from collections import defaultdict
from pathlib import Path
from freeze import names,lock
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def save(p,L):
    with p.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(L[0]),lineterminator="\n")
        w.writeheader();w.writerows(L)
def nice(x):return round(x,7)
def sha(b):return hashlib.sha256(b).hexdigest()
def getjson(f):return json.loads(f.read_text())

def compact(root):
    v=(root/'e8.tbl').read_text().splitlines()
    assert v.pop(0)=='3 59'
    trees=[[] for _ in range(20)]
    while v:
        g,n=map(int,v.pop(0).split())
        tree=[]
        for i,line in enumerate(v[:n]):
            f,b,l,h=map(int,line.split())
            if f==-1:
                assert l==h==-1 and -48<=b<=48
                x=(1<<31)+(b&255)
                assert ((x&255)^128)-128==b
            else:
                assert 0<=f<128 and 0<=b<65536 and l==i+1 and 0<=h<n<=63
                x=(f<<24)+(b<<8)+h
                assert (x>>24,(x>>8)&65535,x&255)==(f,b,h)
            tree.append(x)
        trees[g].append(tree);v=v[n:]
    ptr=[];words=[]
    for group in trees:
        assert len(group)<=3
        for L in group+[[]]*(3-len(group)):
            ptr.append(len(words));words.extend(L)
    ptr.append(len(words))
    assert max(ptr)<65536
    blob=struct.pack("<61H",*ptr)+struct.pack("<%dI"%len(words),*words)
    (root/'e8.pack').write_bytes(blob)
    return dict(bytes=len(blob),nodes=len(words),tables=sum(map(len,trees)),
         splits=sum(1 for w in words if w<2**31),sha=sha(blob))

def make(r):
    lock(r)
    z=r/'small';z.mkdir(exist_ok=True)
    exp=r/'evaluation'
    native=getjson(exp/'native.json')
    a=rows(exp/'frames.csv')+rows(r/'strength/frames.csv')
    groups=rows(exp/'groups.csv')
    roles=['fit','dev','test','move','combined']
    op=[];counts={}
    for role in roles:
        filt=lambda x:x['role']==role or (role=='combined' and x['role'] in ('test','move'))
        totals={}
        for n in names:
            interest=[x for x in a if filt(x) and x['model']==n]
            assert interest
            total={k:sum(float(x[k]) for x in interest) for k in ('reg','changed','nll','integer','ep','terminal','shifts','pad','bits')}
            total['first']=sum(int(x['bits']) for x in interest if x['i']=='0')
            total['tail']=total['bits']-total['first']
            assert 2*len(interest)+total['pad']+total['shifts']==total['bits']
            assert abs(total['integer']+total['ep']+total['terminal']-total['shifts']-len(interest)*math.log2(510/256))<1e-4
            totals[n]=total
        counts[role]=dict(units=len(interest),**totals['current'])
        for n in names:
            b=totals['current'];m=totals[n];q=totals['e41']
            op.append(dict(role=role,model=n,changed=int(m['changed']),model_save=nice(b['nll']-m['nll']),
               regular_interval_save=nice(b['integer']-m['integer']),termination=nice(b['terminal']-m['terminal']),
               shifts=int(b['shifts']-m['shifts']),pad=int(b['pad']-m['pad']),rbsp=int(b['bits']-m['bits']),
               first=int(b['first']-m['first']),tail=int(b['tail']-m['tail']),
               incremental_nll=nice(q['nll']-m['nll']),incremental=int(q['bits']-m['bits']),
               first_inc_pct=nice((q['first']-m['first'])*100/q['first']),
               tail_inc_pct=nice((q['tail']-m['tail'])*100/q['tail'])))
    save(z/'prices.csv',op)
    mod=[]
    for role in ['test','move','combined']:
        gtot=defaultdict(lambda:defaultdict(lambda:defaultdict(float)))
        for x in groups:
            if role!='combined' and role!=x['role']:continue
            for k in ['n','nll','integer','changed']:gtot[x['group']][x['model']][k]+=float(x[k])
        for name,values in gtot.items():
            e=values['e41'];j=values['e8'];b=values['current']
            mod.append(dict(role=role,group=name,n=int(e['n']),nll_41=nice(b['nll']-e['nll']),
                nll_8=nice(b['nll']-j['nll']),nll_inc=nice(e['nll']-j['nll']),
                range_41=nice(b['integer']-e['integer']),range_inc=nice(e['integer']-j['integer'])))
    save(z/'target.csv',mod)
    pts=[]
    for b,c in zip(native[::2],native[1::2]):
        assert b['case']==c['case'] and b['model']=='e41' and c['model']=='e8'
        assert b['md5']==c['md5'] and len(b['md5'])==8 and b['archive_checked']
        assert b['signal']==c['signal']==24
        title=b['case'].split('_')[0]; vals=[u-v for u,v in zip(c["per_vcl"],b["per_vcl"])]
        m=b['current'];s=b['net_saving'];z8=c['net_saving'];g=z8-s
        assert g==sum(vals)
        pts.append(dict(role=b['role'],case=b['case'],title=title,cls=('E' if title in ['FourPeople','Johnny','KristenAndSara'] else 'C'),
             qp=int(b['case'].split('_q')[1]),bits=m,e41_bits=m-s,e8_bits=m-z8,
             rbsp41=b['saved_rbsp'],rbsp8=c['saved_rbsp'],epb41=b['epb_saving'],epb8=c['epb_saving'],
             signal=b['signal'],net41=s,net8=z8,incremental=g,
             pct41=nice(100*s/m),pct8=nice(100*z8/m),inc_pct=nice(100*g/(m-s)),
             first=vals[0],others=sum(vals[1:]),positive=sum(i>0 for i in vals),negative=sum(i<0 for i in vals),
             same=sum(i==0 for i in vals),verified_md5=len(b['md5'])))
    save(z/'points.csv',pts)
    pools=[]
    def pooled(group,subset):
        def total(k):return sum(x[k] for x in subset)
        seqs=sorted(set(x['title'] for x in subset))
        ratio=lambda x,k:x[k]/(x['e41_bits'] if k=='incremental' else x['bits'])*100
        seq_mean=lambda v,k:statistics.mean(ratio(x,k) for x in v)
        equal=lambda v,k:statistics.mean(seq_mean([x for x in v if x['title']==s],k) for s in sorted(set(x['title'] for x in v)))
        effect=[seq_mean([x for x in subset if x['title']==s],'incremental') for s in seqs]
        loo=[equal([x for x in subset if x['title']!=s],'incremental') for s in seqs] if len(seqs)>1 else effect
        pools.append(dict(group=group,points=len(subset),titles=len(seqs),bits=total('bits'),e41=total('net41'),
            e8=total('net8'),inc=total('incremental'),pooled41=nice(100*total('net41')/total('bits')),
            pooled8=nice(100*total('net8')/total('bits')),pooledInc=nice(100*total('incremental')/total('e41_bits')),
            equal41=nice(equal(subset,'net41')),equal8=nice(equal(subset,'net8')),equalInc=nice(equal(subset,'incremental')),
            minTitle=nice(min(effect)),maxTitle=nice(max(effect)),minDelete=nice(min(loo)),maxDelete=nice(max(loo)),
            firstInc=total('first'),othersInc=total('others'),better=total('positive'),worse=total('negative'),equal=total('same')))
    for tag in ('test','move','combined','C','E','27','37'):
        pooled(tag,[x for x in pts if tag in ['combined',x['role'],x['cls'],str(x['qp'])]])
    save(z/'totals.csv',pools)
    sums=[]
    w=rows(r/'diagnostics/witness.csv')
    for role in ['fit','dev','test','move']:
        subset=[t for t in w if t['role']==role]
        sums.append(dict(role=role,**{k:nice(sum(float(t[k]) for t in subset)) for k in w[0] if k not in ('role','case')}))
    save(z/'gates.csv',sums)
    for tag in ('contrasts','matched','within_case','witness'):save(z/f"{tag}.csv",rows(r/f'diagnostics/{tag}.csv'))
    for tag in ('original','recover','per_case'):save(z/f"e4_{tag}.csv",rows(r/f'audit/{tag}.csv'))
    fields=(r/'fields.tsv').read_text()
    assert '36\tS\tcbf' in fields
    summaries=dict(banks=fields.splitlines(),cohorts=counts,projection=getjson(r/'diagnostics/projection.json'),
        frontier=getjson(r/'diagnostics/frontier.json'),storage=compact(r),identity=getjson(r/'lock.json'))
    (z/'report.json').write_text(json.dumps(summaries,indent=2)+'\n')
    identity=[dict(role=x['identity']['role'],case=x['identity']['case'],stream=x['identity']['stream'],prefix=x['identity']['input'],
        records=hashlib.sha256(json.dumps(x['hashes'],sort_keys=True).encode()).hexdigest(),md5=sha(repr(x['md5']).encode())) for x in getjson(r/'confirm.json')]
    for a in identity:
        for name in ('e41','e8'):
            h=[o['trial_hash'] for o in native if o['case']==a['case'] and o['model']==name]
            a[name]=h[0] if h else '-'
    save(z/'identities.csv',identity)
    print((z/'totals.csv').read_text(),summaries['storage'])
if __name__=='__main__':
    if not __debug__:raise ValueError("assertions required")
    make(Path(sys.argv[1]))
