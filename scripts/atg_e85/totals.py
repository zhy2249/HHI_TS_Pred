import csv,sys,collections
from pathlib import Path
def scores(root):
    x=collections.defaultdict(collections.Counter);sizes=collections.Counter()
    for r in csv.DictReader((root/'frames.csv').open()):
        x[r['model']][r['case']]+=int(r['bytes'])*8
    return x
def view(root,keys):
    x=scores(root);names=list(x['current'])
    print('model gain_vs_F gain_vs_82 sum_gain_pct_F by_dev_case')
    for k in keys or x:
        a=[x['f'][n]-x[k][n] for n in names];b=[x['e82'][n]-x[k][n] for n in names]
        print(k,sum(a),sum(b),round(sum(p/x['f'][n]*100 for p,n in zip(a,names))/len(a),4),*a)
if __name__=='__main__':view(Path(sys.argv[1]),sys.argv[2:])
