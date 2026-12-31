"""Pre-registered families of solutions, evaluated on development events."""
from pathlib import Path
import sys
def plan(s,**changes):
    v=s.split() if isinstance(s,str) else list(s)
    if len(v)==1:v*=20
    for k,z in changes.items():v[int(k[1:])]=z
    assert len(v)==20 and all(len(i)==3 for i in v)
    return v
def write(f,src):
    f.write_text(''.join(k+' '+' '.join(plan(v))+'\n' for k,v in src.items()))
basis={'current':'C00','e41':'E00','e82':'A00','f':'H00'}
h=plan('H00',g12='B31',g13='B51',g16='B30',g15='B30',g17='R10',g18='K00',g19='B30')
balanced=plan(h,g3='B30',g4='B30',g5='B60',g7='K00',g8='B20',g11='K00',g14='B40',g12='K01')
light=plan(balanced,g6='B30',g12='K00',g13='B31',g16='B10',g5='K00',g14='K00')
ultra=plan('K00',g0='H00',g1='H00',g2='H00',g9='H00',g10='H00',g12='I00',g13='K01')
allplans=dict(**basis,full_h=h,bal=balanced,lite=light,ultra=ultra)
for k,z in enumerate([plan(h,g12='K00'),plan(h,g12='K01'),plan(h,g12='B61',g13='B61'),plan(h,g12='I01'),plan(h,g12='K00',g13='K01'),plan(h,g12='H00',g13='H00'),plan(balanced,g12='I01'),plan(light,g12='I01',g13='B51'),plan(light,g10='B91'),plan(light,g0='B92',g1='B60',g9='B90',g10='B91')]):
    allplans['step'+str(k)]=z
for i in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19]:
    allplans['only'+str(i)]=plan('H00',**{'g'+str(i):'K00'})
for r in ('K00','D00','Y00','B11','B21','B31','B41','B51','B61','B71','B91','R61','B10','B20','B40','B50','B70','B80','T50'):
    allplans[r]=r
if __name__=='__main__':
    r=Path(sys.argv[1])
    write(r/'cost2.spec',allplans)
    write(r/'refs.spec',dict(current='C00',**{'+e41':'E00','+e82':'A00','+f':'H00'}))
