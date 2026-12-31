"""Clock-free policies. Price each branch across original QPs, including filters and controls."""
from version_b import *
# Lexicographic order follows Atg82::familyOf. i and p mean intra and non-intra slices.
i=plan('X71 X70 X50 X20 X20 Z50 X50 K00 U10 X70 X71 X30 K01 X31 X30 Z50 Z30 R10 K00 U10')
p=plan('Z71 X50 X30 X20 G10 K00 Z30 K00 U10 Z50 J51 I00 I00 G31 U20 J20 G10 K00 K00 U10')
fast_i=plan(i,g0='X51',g1='X50',g6='X30',g9='X50',g10='X51',g11='X20',g12='K00',g13='X21',g14='X10',g15='Z30',g16='G10')
fast_p=plan(p,g0='X51',g1='X30',g3='K00',g6='G10',g9='G30',g10='J31',g13='K01',g14='D00',g15='K00',g19='K00')
budget=plan(fast_i,g0='X71',g1='X70',g9='X70',g10='X71',g13='G51',g15='Z30',g16='G10')
mini=plan(fast_i,g0='X71',g1='X50',g5='K00',g6='G10',g9='X70',g10='X51',g12='D00',g13='G31',g16='G10')
economy=plan(fast_i,g0='X71',g1='X70',g6='J50',g9='X70',g10='X71',g13='X21',g14='X10',g15='Z30',g16='G10')
pro=plan(i,g6='X70',g12='X21',g13='X51')
secure=plan(p,g0='X71',g1='X70',g6='X30',g9='Z50',g10='J51',g12='D00',g13='U21',g15='J30',g16='U10')
def start(r):
 q=dict(**basis)
 for a,b in [('high',i),('fast',fast_i),('min',mini),('eco',economy),('budget',budget),('pro',pro)]:
    for j,ip in enumerate([p,fast_p,secure]):q[a+str(j)]=combine(b,ip)
 emit(r/'c5.spec',q)
if __name__=='__main__':start(Path(sys.argv[1]))
