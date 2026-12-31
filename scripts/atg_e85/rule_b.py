from policies import *
def combine(a,b):
    return [x+'/'+y if x!=y else x for x,y in zip(a,b)]
def uniform(key):
    tail='2' if key.startswith('V') else '1'
    return plan(key+'0',g0=key+tail,g10=key+'1',g12=key+'1',g13=key+'1')
# Preserve the most valuable stages while shortening the hot coefficient route.
deep=plan(h,g3='B30',g4='B30',g5='B60',g7='K00',g8='B20',g11='K00',g12='K00',g16='B10')
retire=plan(deep,g12='I00',g11='I00',g13='B31',g15='K00',g9='K00',g5='K00',g18='I00')
pr=plan(deep,g12='B31',g13='B61')
pred=plan(retire,g12='K00',g9='H00')
aset=dict(**basis,full_h=h,bal=balanced,lite=light)
for z in ['U','V','W']:
 for depth in [1,2,3,5,7]:
    for mode in [0,1]:
        key=z+str(depth)+str(mode);aset[key]=key
    aset['all'+z+str(depth)]=uniform(z+str(depth))
for a in [1,2,3,4,5,6,7,9]:
    aset['q'+str(a)]='B'+str(a)+'0'
    aset['q'+str(a)+'c']='B'+str(a)+'1'
    aset['r'+str(a)+'c']='R'+str(a)+'1'
aset.update(deep=deep,retire=retire,shift=combine(deep,retire),college=combine(pr,pred),middle=combine(pr,retire))
if __name__=='__main__':
    path=Path(sys.argv[1]);write0=lambda z:path.joinpath('cost3.spec').write_text(''.join(k+' '+' '.join([v]*20 if type(v)==str else v)+'\n'for k,v in z.items()))
    write0(aset)
