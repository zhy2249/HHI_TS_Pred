from exact7 import *
def repair(k):
 d=cd(k)
 if (d/'final.json').exists():
    t=load(d/'final.json')
    assert t['sha']==sha(d/'delta.i16') and t['bad']==0 and t['rec']==rawinfo(k)['reference']
    return t
 for measure,tag in [('band.bin','band.json'),('rdo.bin','rdo.json'),('post.i16','fields.json')]:
    if (d/measure).exists() and (d/measure).stat().st_size==0 and (d/tag).exists():
        z=f/'break_zeros'/k;z.mkdir(parents=True,exist_ok=True)
        (d/tag).replace(z/tag)
 return lengthy(k)
if __name__=='__main__':
 with cf.ProcessPoolExecutor(3)as pool:rows=list(pool.map(repair,eval7))
 write('transfer.csv',rows)
