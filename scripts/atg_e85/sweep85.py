from version_b import *
r=Path(sys.argv[1])
q=dict(**basis)
for k in 'ZXJ':
    for i in (1,2,3,5,7):
        q[k+str(i)]=uniform(k+str(i))
for k in ['G10','G20','G30','G50','G31','G51','K01','I01','K00','D00','C00','Y00']:
    q[k]=k
q['ix']=combine(ix,inter)
q['sm']=combine(mid,inter)
emit(r/'step5.spec',q)
