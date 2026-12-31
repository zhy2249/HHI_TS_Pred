from common103 import *
from deploy_compact import expanded
from collections import Counter,defaultdict
def decode(p):
    s=p.read_text().splitlines();typ,n,w,b=map(int,s[0].split())
    assert len(s)==1+n*2
    for i in range(n):
        x=list(map(int,s[1+2*i].split()));vec=list(map(int,s[2+2*i].split()));assert len(x)==2*w+2 and len(vec)==1<<w
        yield x[0],x[1],list(zip(x[2::2],x[3::2])),vec
Z,refs=expanded()
def atoms(i,g,levels=False):
    expr=Z[i]
    if i in (16,20,24,28):
        j=(i-16)//4+1
        return {f'prev[{j}]'}
    if i in (17,21,25,29):
        return {f'prev[{(i-17)//4+1}]'}
    if i in (18,22,26,30):
        return {f'prev[{(i-18)//4+1}]'}
    side={'w':'n.size[2]','h':'n.size[3]','lw':'n.size[10]','lh':'n.size[11]','aw':'n.size[12]','ah':'n.size[13]','s':'a.position','x':'a.x','y':'a.y','u':'a.xEnd','v':'a.yEnd','k':'a.kind','r':'a.r','N':'a.span','mass':'a.mass','occ':'a.occupied'}
    found=set()
    for r in refs(expr):found |=atoms(r,g)
    expr=re.sub(r'z\[\d+\]','',expr)
    for t in re.findall(r'\b(?:(?:a|n|p|trail)\.\w+(?:\[\w+\])?|[a-zA-Z]\w*)',expr):
        if t.startswith(('a.','p.','n.','trail.')):found.add(t.replace('[g]',f'[{g}]'))
        elif t in side:found.add(side[t])
        elif t=='g':found.add('a.c')
        else:assert t in ('clip','uint16_t','int','unsigned','bits','std','min','max','abs','__builtin_popcount','uint32_t','int64_t','uint8_t'),(t,expr)
    assert found,(i,expr)
    if '[g]'in expr:found.add('a.c')
    return found
def interface(a):
    if a.startswith(('p.','trail.','prev[')):return 'history'
    if a in ['a.c','a.r','a.weight','a.rate','a.zero','a.one','a.first','a.second','a.fast','a.slow']:return 'context'
    if a.startswith('n.spectrum'):return 'frequency'
    if a.startswith('n.geo') or a in ('n.size[10]','n.size[11]','n.size[12]','n.size[13]'):return 'geometry'
    if a.startswith('n.'):return 'node'
    return 'syntax'
def mo(f,m,n):
    return {143:m,144:n,160:m-n,161:m-2*n+128,162:m-3*n+128,166:64*n//(m+1),210:m-4*n+64}[f]
def collect(base,folder):
    folder.mkdir(exist_ok=True,parents=True)
    detail=[];gate=[];sinks=defaultdict(list);groups=[]
    for g in range(20):
        pack=list(decode(base/f'{g}.code'))
        for j,(l,s,key,vec) in enumerate(pack):
            for i,(f,h) in enumerate(key):
                uses=sorted(atoms(f,g))
                active=any(v!=vec[u^(1<<i)] for u,v in enumerate(vec))
                entry=dict(group=g,packet=j,order=i,field=f,threshold=h,active=int(active),signals=' '.join(uses),formula=Z[f])
                detail.append(entry)
                if active:
                    for t in uses:sinks[t].append(entry)
            gate.append(dict(group=g,packet=j,outputs=len(vec),unique_values=len(set(vec)),zero=vec.count(0),unique_fields=len(set(f for f,h in key))))
        rows0=[x for x in detail if x['active'] and x['group']==g]
        names={t for t in sinks if any(x['group']==g for x in sinks[t])}
        groups.append(dict(group=g,packets=len(pack),tests=len(rows0),signals=len(names),fields=len(set(x['field']for x in rows0)),predicates=len(set((x['field'],x['threshold'])for x in rows0))))
    dump(folder/'comparisons.csv',detail);dump(folder/'tables.csv',gate);dump(folder/'split.csv',groups)
    wires=[]
    for t in sorted(sinks):
        a=sinks[t];wires.append(dict(signal=t,kind=interface(t),tests=len(a),fields=len(set(y['field']for y in a)),groups=len(set(y['group']for y in a)),used_by=' '.join(map(str,sorted(set(y['field']for y in a))))))
    dump(folder/'signals.csv',wires)
    used=[x for x in detail if x['active']]
    levels=sorted(set((z['field'],z['threshold'])for z in used if z['field'] in (143,144,160,161,162,166,210)))
    codebook={}
    mo_rows=[]
    for o in range(6):
        for m in range(o,9*o+1):
            bits=sum((mo(f,m,o)<=h)<<i for i,(f,h)in enumerate(levels))
            idx=codebook.setdefault(bits,len(codebook))
            mo_rows.append(dict(m=m,o=o,bits=bits,rank=idx))
    dump(folder/'mass.csv',mo_rows)
    count=dict(packets=len(gate),slots=len(detail),fields=len(set(x['field']for x in detail)),active=len(used),active_fields=len(set(x['field']for x in used)),unique=len(set((x['field'],x['threshold'])for x in used)),local=sum(x['predicates']for x in groups),signals=len(wires),kinds=Counter(x['kind']for x in wires),shared=sum(x['groups']>1 for x in wires),mo=levels,classes=len(codebook))
    print(base.name,str(count)[:347],len(codebook))
    write(folder/'summary.json',json.dumps(count,indent=1));sync()
if __name__=='__main__':
    collect(R2/'Scale/slow',R/'map/W1')
    collect(R2/'Epoch/micro',R/'map/U2')
