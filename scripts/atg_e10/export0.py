from hub import *
A=R/'A0'
U=W/'source/Lib/CommonLib/E10'
def export():
    modes=[v.split()[0]for v in (A/'order.txt').read_text().splitlines()]
    assert len(modes)==18
    trees=[];spans=[];gates=[]
    for m in modes:
        for g in range(20):
            a=list(map(int,(A/m/(str(g)+'.trees')).read_text().split()))
            spans.append((len(trees),a[0]))
            i=1
            for k in range(a[0]):
                count=a[i];i+=1;trees.append(len(gates))
                for j in range(count):gates.append(a[i:i+5]);i+=5
            assert i==len(a)
    def series(v):return ',\n'.join('{'+','.join(map(str,x))+'}'for x in v)
    content='// Independently fitted control arms in profile order. No use of external weights.\nconstexpr Span forest[]={\n'+series(spans)+'};\nconstexpr unsigned roots[]={'+','.join(map(str,trees))+'};\nconstexpr Gate gates[]={\n'+series(gates)+'};\n'
    write(U/'A0Tables.inc',content)
    tab=(T/'AtgE4Table.inc').read_text()
    write(U/'Rows.inc',tab[tab.index('alignas(64) inline constexpr uint16_t odds'):])
    print('nodes',len(gates),'modes',modes,flush=True)
if __name__=='__main__':export()
