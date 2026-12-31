"""Repack frequently read words to shorten the software address dependency.
The file format for a normative implementation remains the compact descriptor."""
from engine104 import *
def lower(tag,phase,name,kind):
    prepare(tag,phase,name)
    _,_,banks=getinput(phase,name)
    packets=[(g,s,[(a-l) for a in v])for g,b in enumerate(banks)for l,s,key,v in b]
    # Spend at most 6000 B on active rows. Family widths are compile-time constants.
    cost=12*len(packets)+3
    direct=set()
    if kind=='byte':
        for g in (12,13,10,16,7,6,15,11,17,14):
            if cost+len(banks[g])*20<=6000:direct.add(g);cost+=len(banks[g])*20
    data=[];table={}
    for j,(g,s,v)in enumerate(packets):
        assert 0<=min(v) and max(v)<=112
        table[12*j]=(len(data),g in direct)
        if g in direct:data.extend(v)
        else:data.extend(sum((x>>s)<<(3*i)for i,x in enumerate(v)).to_bytes(12,'little'))
    data.extend([0,0,0]);assert len(data)==cost
    engine=common/'E104Engine.cpp'
    src=(W/engine).read_text()
    i=src.index('cells[]={')+len('cells[]={')
    j=src.index('};',i)
    src=src[:i]+'\n'+''.join('  '+','.join(map(str,data[k:k+24]))+',\n' for k in range(0,len(data),24))+src[j:]
    def call(m):
        s,base,x=m.groups();addr,byte=table[int(base)]
        if byte:return 'd+=cells['+str(addr)+'+('+x+')];'
        return 'd+=term<'+s+'>('+str(addr)+','+x+');'
    src,n=re.subn(r'd\+=term<(\d+)>\((\d+),(.*)\);',call,src)
    assert n>=len(packets)
    put(engine,src)
    v=R/tag/'version.json';meta=json.loads(v.read_text())
    meta.update(design='L',direct=sorted(direct),cells=cost)
    write(v,json.dumps(meta,indent=1));sync()
def create(args):
    for arg in args:
        tag,phase,name,kind=arg.split('/')
        if (R/tag/'decoded.csv').is_file():continue
        lower(tag,phase,name,kind)
        build(tag)
if __name__=='__main__':
    if os.getenv('WAIT_PILOT')=='1':
        for i in range(900):
            if (R/'timing/pilot/totals.csv').exists():break
            time.sleep(2)
        assert (R/'timing/pilot/totals.csv').is_file()
    create(sys.argv[1:])
