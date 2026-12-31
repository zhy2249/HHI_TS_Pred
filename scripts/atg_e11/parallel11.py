from closed11 import *
if __name__=='__main__':
    tag=sys.argv[1]
    for _ in range(300):
        if (R/'versions'/tag/'identity.json').exists():break
        time.sleep(2)
    assert (R/'versions'/tag/'identity.json').exists()
    group={'Q2':[0,4,6],'R1':[2,8,10],'D1':[0,2,6,10]}[tag]
    active=[(tag,mode,z) for mode in ([1,2]if tag=='Q2'else [1])for z in selected('main','all'if mode==1 else'37')if not read_valid(experiments/(tag if mode==1 else tag+'2')/z['case']/'verified.json')]
    print('pending',tag,[t[2]['case']for t in active],flush=True)
    def one(i):return [item((*x,group[i]))for x in active[i::len(group)]]
    with futures.ThreadPoolExecutor(len(group))as p:list(p.map(one,range(len(group))))
    start(tag,'main','all','1,2:37' if tag=='Q2'else '1')



