from foundation import *
import check_native,more,shutil
from ledger import summary
from price9 import data
from collections import Counter
def snapshot():
    allinputs=list(cases())+list(more.paths())
    check_native.cases=lambda:iter(allinputs)
    app=r/'versions/S1/DecoderApp'
    report=r/'s1_med/decoded.csv'
    datasets=['main','history','classB','dev32']
    if any(x[0]=='unseen32'for x in allinputs):datasets+=['unseen32']
    if any(x[0]=='market'for x in allinputs):datasets+=['market']
    check_native.batch('s1_med',app,3,datasets)
    cross=[]
    for a in rows(report):
        sc,k,n,p=next(s for s in allinputs if s[1]==a['case'])
        assert sha(r/'s1_med'/k/'stream.bin')==a['input']and a['checked']==a['frames']and a['cur_sha']==a['output']
        ref=next(z for z in rows(result/'replay.csv')if z['key']==k)
        assert sha(r/'rows'/k/'stream.bin')==ref['hash']
        if sc=='dev32' or sc=='unseen32':
            cmp=check_native.decode(m/'DecoderApp',r/'rows'/k/'stream.bin',r/'s1_med'/k/'mtest',k,n,p,-1,write=False)
            cross.append(cmp)
    if cross:save(r/'s1_med/m_cross.csv',cross)
if __name__=='__main__':snapshot()

