"""Compile the dependency closure of each learned address plan. The table contents are unchanged."""
from native import *
src=R/'versions/U3/HHI';sandbox=R/'projected/HHI'
L=P('source/Lib/CommonLib')
def export():
    h=(src/L/'E10/Evidence.h').read_text()
    z={int(k):v for k,v in re.findall(r'z\[(\d+)\]=([^;]+);',h)if not v.startswith('=')}
    for j in range(4):
        t=16+4*j
        z[t]=f'uint16_t(p.history>>{16*j})'
        z[t+1]=f'z[{t}]>>1'
        z[t+2]=f'z[{t}]?1+families[z[{t+1}]-1]:0'
        z[t+3]=f'z[{t}]?1+2*(z[{t+1}]==a.c+1)+(z[{t}]&1):0'
    z[33]='8*(z[16]&1)+4*(z[20]&1)+2*(z[24]&1)+(z[28]&1)'
    for i in range(12):z[40+i]=f'n.size[{i+2}]'
    for i in range(14):z[54+i]=f'n.geo[{i+2}]'
    for i in range(16):z[80+i]=f'n.spectrum[{i}]'
    for j,path in enumerate(['p.global','p.local[g]','p.pole[g]']):
        for i,exp in enumerate(['f','m/8','s/64']):
            z[112+3*j+i]='clip(8192+'+('((r>=256)?1:-1)*'if j==2 else '')+path+'.'+exp+')'
    for i in range(144):z[176+i]=f'n.t[{i}]'
    assert len(z)==320 and all(x in z for x in range(320))
    def refs(t):return set(int(k)for k in re.findall(r'z\[(\d+)\]',t))
    if not sandbox.exists():shutil.copytree(src,sandbox)
    mode='E10/Mode.h'
    write(sandbox/L/mode,(src/L/mode).read_text().replace('"U3"','"U3p"'))
    text=(src/L/'E10/Interval.inc').read_text()
    tail=text[text.index('  switch(policy'):].split('  }\n  return odds')[0]
    cases=re.findall(r'  case (\d+):\n(.*?)    break;',tail,re.S)
    assert len(cases)==76
    data=text[:text.index('unsigned requestRow')]
    code=data+'''// Only compute operands read by a given address plan.
unsigned requestRow(unsigned m,const Point&a,const Region&n,const Memory&p) {
  const unsigned g=families[a.c];
  const auto *b=matrix+starts[m-1][g];
  int status=48;
  [[maybe_unused]] const int r=a.r, w=n.size[2],h=n.size[3],lw=n.size[10],lh=n.size[11],aw=n.size[12],ah=n.size[13];
  [[maybe_unused]] const int x=a.x,y=a.y,u=a.xEnd,v=a.yEnd,s=a.position,N=a.span,k=a.kind;
  [[maybe_unused]] const int mass=a.mass,occ=a.occupied;
  switch(policy[m-1][g]){
'''
    detail=[]
    for case,body in cases:
        upd=body.replace('x[','z[').replace('s=advance(s,','status=advance(status,')
        use=refs(upd);count=len(use)
        while True:
            prev=len(use)
            for i in list(use):use|=refs(z[i])
            if len(use)==prev:break
        assert all(all(j<i for j in refs(z[i]))for i in use)
        detail.append(dict(plan=case,raw=count,closure=len(use)))
        code+=f'  case {case}: {{\n'
        for i in sorted(use):code+=f'    const uint16_t z[{i}]=uint16_t({z[i]});\n'
        code+=upd+'    break;\n  }\n'
    code+='  }\n  return odds[512*status+a.r];\n}\n'
    code=re.sub(r'z\[(\d+)\]',r'q\1',code)
    write(sandbox/L/'E10/Interval.inc',code)
    engine=(src/L/'E10Engine.cpp').read_text();a=engine.index('  Input z;');b=engine.index('\n}',a)
    write(sandbox/L/'E10Engine.cpp',engine[:a]+'  return requestRow(mode,pt,region,memory);'+engine[b:])
    dump(R/'projected/plans.csv',detail);sync()
    print('plan closure',min(x['closure']for x in detail),max(x['closure']for x in detail),flush=True)
def go():
    export()
    subprocess.run(['taskset','-c','2,4,6,8,9','make','-j'],cwd=sandbox,env=dict(clean(),HHI_JOBS='4'),check=True)
    inventory_stage=R/'versions/U3p'
    # A clean inventory, independent of CMake output
    for f in (src/'E10-SHA256SUMS').read_text().splitlines():
        rel=f.split('  ',1)[1]
        src0=sandbox/rel
        target=inventory_stage/'HHI'/rel;target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(src0,target)
    chk=inventory_stage/'HHI/E10-SHA256SUMS'
    write(chk,''.join(f"{sha(p)}  {p.relative_to(chk.parent)}\n"for p in sorted(chk.parent.rglob('*'))if p.is_file() and p!=chk))
    z=dict(tag='U3p',pack=sha(chk),apps={})
    for app in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):
        shutil.copy2(sandbox/'bin/release'/app,inventory_stage/app)
        z['apps'][app]=sha(inventory_stage/app)
    write(inventory_stage/'identity.json',json.dumps(z,indent=2));sync()
    exe=checkapp('U3p')
    old=baseline();todo=[]
    for _,k,n,p in sources(PRIMARY):
        for profile,name in roster('U3').items():
            todo.append((k,n,p,profile,name))
    def validate_one(x):
        k,n,p,profile,name=x
        return decode('U3p',exe,profile,R/'U3/streams'/name/k/'stream.bin',R/'projected/tests'/name/k,k,n,p,old[k])
    with futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(validate_one,todo))
    dump(R/'projected/verified.csv',out)
    print('projected',len(out),sum(x['md5']for x in out),'frames verified',flush=True)
    from projected_clock import measure
    measure()
if __name__=='__main__':go()
