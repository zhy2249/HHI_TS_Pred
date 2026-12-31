from closed11 import *
def run():
    while not (R/'versions/H2/identity.json').exists()or not(R/'native/H1_direct.csv').exists():time.sleep(3)
    # Native, first check both syntax routes before allowing the rest of the cohort.
    roster=selected();cores=[0,2,4,6,8,10,1,3]
    def work(pack):
        tasks=[(mode,z) for z in pack for mode in [1,3]if not read_valid(R/'native'/('H2'if mode==1 else'Q3')/z['case']/'verified.json')]
        def lane(i):
            for mode,z in tasks[i::len(cores)]:item(('H2',mode,z,cores[i]))
        with futures.ThreadPoolExecutor(len(cores))as pool:list(pool.map(lane,range(len(cores))))
        for z in pack:
            v,w=[read_valid(R/'native'/tag/z['case']/'verified.json')for tag in ['H2','Q3']]
            assert v['samples']==w['samples'],z['case']
    work([x for x in roster if int(x['qp'])==37])
    work([x for x in roster if int(x['qp'])!=37])
    start('H2','main','all','1,3')
if __name__=='__main__':run()
