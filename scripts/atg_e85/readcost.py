from pathlib import Path
import csv,sys,collections
def read(root):
    a=collections.defaultdict(collections.Counter)
    b=collections.defaultdict(collections.Counter)
    g={}
    counts=collections.Counter()
    for x in csv.DictReader((root/'groups.csv').open()):
        k=int(x['g']); g[k]=x['name'];a[k][x['model']]+=float(x['integer'])
        b[x['case'],k][x['model']]+=float(x['integer'])
        counts[k]+=int(x['n'])*(x['model']=='current')
    return a,b,g,counts
def display(root):
    a,b,names,counts=read(root)
    a0=list(next(iter(a.values())))
    shown=sys.argv[2:] or ['e41','e82','fStatic','K01','K02','K03','K04','K06','R10','R30','R60','B30','B60','T30','F01','F02']
    print('ID name    n   Fcost',*shown)
    assert set(shown)<=set(a0),set(shown)-set(a0)
    for k,x in a.items():
        print(k,names[k],counts[k],round(x['current']-x['f']),*[round(x['f']-x[m]) for m in shown])
    print('total',*[round(sum(x['f']-x[m] for x in a.values())) for m in shown])
if __name__=='__main__':display(Path(sys.argv[1]))
