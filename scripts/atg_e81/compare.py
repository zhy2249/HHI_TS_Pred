import csv,sys,collections
from pathlib import Path
def compare(file,keys=('case','model')):
    out=collections.defaultdict(lambda:[0.,0.,0,0])
    for r in csv.DictReader(Path(file).open()):
        k=tuple(r[w] for w in keys)
        for i,col in enumerate(['nll','integer','bits','reg']):
            out[k][i]+=float(r.get(col,0))
    for k,v in out.items():
        u=out[k[:-1]+('e8',)]
        print(*k,*(round(a-b,2) for a,b in zip(v,u)),int(v[2]))
if __name__=='__main__':compare(sys.argv[1],tuple(sys.argv[2:]) or ('case','model'))
