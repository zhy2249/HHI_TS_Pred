"""Construct equal-SPS profiles from disjoint event groups. No summing of RD gains."""
from pathlib import Path
import sys
def read(f):
    groups=[[] for _ in range(20)]
    with f.open() as z:
        flag,n=map(int,next(z).split())
        assert flag==0
        for _ in range(n):
            head=next(z);g,m=map(int,head.split())
            groups[g].append(head+''.join(next(z) for i in range(m)))
    return groups
def make(root,name,spec):
    trees=[]
    for src,groups in spec:
        z=read(root/(src+'.tbl'))
        for g in groups:trees+=z[g]
    (root/(name+'.tbl')).write_text(f'0 {len(trees)}\n'+''.join(trees))
def main(root):
    for source in ['contact','fusion','flow','wide','wave','shallow']:
        make(root,'s_'+source,[(source,[0,1,2,6,9,10,13,14,15,16])])
    for tag,low in [('plain','fusion'),('broad','wide')]:
        make(root,tag+'83',[(low,[0,1,2,6,9,14]),('wave',[10,13,15]),('fusion',[16])])
    make(root,'light', [('wide',[0,1,2,6,9,10,14,15,16])])
    make(root,'plus', [('wide',[0,1,2,6,9,10,14,15,16]),('wave',[13])])
    make(root,'plainwide',[('wide',[0,1,2,6,9,10,13,14,15,16])])
    make(root,'leaf',[('shallow',[0,1,2,6,9,10,14,15,16])])
    make(root,'small83' ,[('wide',[0,1,2,6,9,10,14]),('contact',[13])])
    make(root,'sparse83',[('wide',[0,1,2,6,9,10,14])])
if __name__=='__main__': main(Path(sys.argv[1]))
