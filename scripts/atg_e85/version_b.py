"""Intra and inter allocation. Each item is a law, not an estimated sum of local savings."""
from rule_b import *
from pathlib import Path
def line(n,law):return n+' '+' '.join([law]*20 if type(law)==str else law)+'\n'
def emit(path,src):
    path.write_text(''.join(line(k,v) for k,v in src.items()))
hi=plan('H00 V70 V50 U10 V10 V30 V70 K00 U10 V70 V71 V30 B31 V31 H00 W50 B10 R10 K00 U10')
i2=plan('H00 V60 V30 U10 V10 V30 V50 K00 U10 V70 V71 V20 K00 B51 H00 W50 B10 R10 K00 U10')
mid=plan('U71 U50 W50 U10 U20 U30 W60 K00 U10 W60 W61 U20 K00 W31 U20 W40 B10 K00 K00 U10')
ix=plan('V72 V70 V50 U10 V10 V30 V70 K00 U10 V70 V71 V30 B31 V51 V40 W50 U10 R10 K00 U10')
# No age clocks or CU/plane counters on the inter path.
inter=plan('U71 U50 W50 W20 U20 K00 U30 K00 U10 U30 U51 I00 I00 B31 U20 U20 U10 K00 K00 U10')
short=plan(inter,g3='K00',g4='B20',g6='B10',g9='K00',g13='K01',g14='K00',g15='K00',g16='B10')
broad=plan(inter,g0='V72',g1='V50',g2='V50',g6='H00',g9='B50',g10='H00',g12='K00',g13='U31',g15='V30',g16='U20')
def launch(r):
 q=dict(**basis)
 options={'hi':hi,'i2':i2,'mid':mid,'ix':ix,'full_h':h}
 for i,v in options.items():
    for j,off in enumerate((inter,short,broad)):
        q[i+str(j)]=combine(v,off)
 for j,v in enumerate([plan(i2,g6='H00',g10='H00'),plan(i2,g6='W60',g13='V31',g12='B21'),
                       plan(ix,g6='W60',g13='B51',g12='K00'),plan(hi,g13='B51',g12='K00'),
                       plan(mid,g0='W61',g12='B01',g13='W51'),plan(mid,g13='B31',g12='K00'),plan(mid,g13='W51',g12='W11')]):
    q['hot'+str(j)]=combine(v,inter)
 emit(r/'cost4.spec',q)
if __name__=='__main__':launch(Path(sys.argv[1]))
