from sample import *
inl=orig/'CommonLib/E10Models.inl';source=inl.read_text()
fields=[(12,k)for k in range(1,5)]+[(27,1)]+[(28,k)for k in range(63,69)]+[(29,k)for k in range(1,6)]+[(30,1),(31,1)]
def info(mode):
    arr={}
    for nm in ['weights','joint','fullScore']:
        raw=re.search(r'constexpr (?:int8_t|uint8_t) '+nm+r'\[\]\[\d+\] = \{\n(.*?)\n\};',source,re.S)[1]
        data=[[int(x)for x in re.findall(r'-?\d+',k)]for k in raw.splitlines()]
        if nm=='joint':data=[[v&15 for v in a]+[v>>4 for v in a]for a in data]
        assert all(len(a)==64 for a in data)
        arr[nm]=data
    body=source.split('State::'+('temporal'if mode==1 else'additive')+'(')[1].split('#elif')[0]
    gs={}
    for g,s in re.findall(r'case (\d+):(.+?)(?=case |default:)',body,re.S):
        g=int(g);ls=[];bias=0
        for ln in s.splitlines():
            m=re.search(r'int d0 = (-?\d+)',ln)
            if m:bias=int(m[1]);continue
            if 'd0 += -92;'in ln:bias-=92;continue
            m=re.search(r'\+= (weights|fullScore)\[(\d+)\]\[(.+)\];',ln)
            if m:kind,t,expr=m.groups();step=1
            else:
                m=re.search(r'\+= weight<(\d+)>\((\d+), (.+)\);',ln)
                if not m:continue
                step,t,expr=m.groups();kind='joint'
            terms=expr.split(' | ');assert len(terms)==6 and all(re.search('<< *'+str(i),terms[i]) for i in range(1,6))
            ls.append(dict(kind=kind,index=int(t),step=int(step),bias=bias,line=ln,expr=expr,terms=terms,vals=arr[kind][int(t)]))
        gs[g]=ls
    assert sum(map(len,gs.values()))==(151 if mode==1 else 354)
    return gs,arr
def gen(m):
 gs,arr=info(m)
 lines=[str(m),str(len(fields))]+[str(0 if f==12 else f-24)+' '+str(k)for f,k in fields]
 for g in range(20):
    z=gs.get(g,[])
    lines.append(str(len(z)))
    for t in z:
        lines.append(' '.join(map(str,[int(t['kind']=='joint'),t['step'],t['bias'],*t['vals']])))
 put('m%d.base'%m,'\n'.join(lines)+'\n')
if __name__=='__main__':
 for m in [1,3]:gen(m)
