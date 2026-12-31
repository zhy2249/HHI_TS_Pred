"""Emit identical decisions with branch-likelihood hints from the original training statistics only."""
from pack import packed,here
from link import build
import gen,csv,sys
from pathlib import Path
groups='Split SplitType Skip MergeFlag MergeIdx InterTools IntraMode Motion RootCBF CBF Last Group Sig Level LFNST MTS Sign TS Filter Other'.split()
first=gen.trees(here.parent/'atg_e81/e8.tbl')
counts={}
for row in csv.DictReader((here/'fit.csv').open()):
    g=groups.index(row['group'])
    tree=gen.model[g][int(row['round'])+(len(first[g]) if row['model']=='tail' else 0)]
    i=int(row['node'])
    assert tree[i][1]==int(row['threshold'])
    counts[id(tree),i]=int(row['left'])/int(row['count'])
assert len(counts)==972
def code(tr,i,opt):
    f,v,l,h=tr[i]
    if f<0:return str(v)
    a,b=code(tr,l,opt),code(tr,h,opt)
    if a==b:return a
    cond=gen.expr(f,v,opt)
    prob=counts[id(tr),i]
    near=min(prob,1-prob)
    if 'Q' in opt and near>.18 and tr[l][0]<0 and tr[h][0]<0:
        return f'({b} + int({cond})*({int(a)-int(b)}))'
    if 'Z' in opt:
        cond='E82_PROB(('+cond+'),'+f'{prob:.5f}'+')'
    elif 'K' in opt and near<.15:
        cond='E82_LIKELY(('+cond+'),'+str(int(prob>.5))+')'
    return f'({cond} ? {a} : {b})'
def layout(opt,dst):
    gen.tree=code
    packed(opt,dst)
    z=(dst/'Atg82.h').read_text()
    prefix='''#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ >= 9)
#define E82_PROB(x,p) __builtin_expect_with_probability(bool(x),1,p)
#define E82_LIKELY(x,y) __builtin_expect(bool(x),y)
#else
#define E82_PROB(x,p) (x)
#define E82_LIKELY(x,y) (x)
#endif
'''
    z=z.replace('namespace Atg82',prefix+'namespace Atg82',1)+'\n#undef E82_PROB\n#undef E82_LIKELY\n'
    (dst/'Atg82.h').write_text(z)
if __name__=='__main__':
    r=Path(sys.argv[1]).resolve()
    for opt in sys.argv[2:]:
        dst=r/opt
        layout(opt,dst);build(r/'ref',dst)
        print(opt,flush=True)
