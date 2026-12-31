from pathlib import Path
import sys,csv,collections
def summary(d,stage):
    frames=list(csv.DictReader((d/stage/'frames.csv').open()))
    groups=list(csv.DictReader((d/stage/'groups.csv').open()))
    def table(l,field,columns,ref='selected'):
        print(field,*columns)
        names=list(dict.fromkeys(x['model'] for x in l))
        scope=list(dict.fromkeys(x[field] for x in l))
        for g in scope+['ALL']:
            z={m:[sum(float(x[k]) for x in l if (g==x[field] or g=='ALL') and x['model']==m) for k in columns] for m in names}
            print(g,round(z[ref][-1]),' '.join(m+'='+','.join(str(round(a-b,1)) for a,b in zip(z[ref],z[m])) for m in names if m!=ref))
    table(frames,'case',['nll','integer','bits'])
    table(groups,'group',['integer'])
if __name__=='__main__':summary(Path(sys.argv[1]),sys.argv[2])
