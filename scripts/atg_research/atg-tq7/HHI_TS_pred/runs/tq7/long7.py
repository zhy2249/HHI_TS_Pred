from bank7 import *
def report():
 rows=csvread(f/'transfer.csv');assert [r['k']for r in rows]==eval7
 out=[];tbl=[];infos=[]
 for q in rows:
    k=q['k'];a=rawinfo(k)
    raw=groups[k]['file'].read_bytes()
    ext=sum(old.typ(b)==17 for a0,b in old.nal(raw))
    assert ext and sha(groups[k]['file'])==a['stream']and a['bits']==int(q['bits'])and a['reference']==q['rec'] and int(q['bad'])==0
    out.append(dict(**q,headers=ext,net=float(q['eq'])-2400*ext/int(q['bits'])))
    infos.append(a)
 write('hold_obs.csv',infos);write('net_long.csv',out)
 for name,t in zip(['FourPeople LB','RaceHorsesC LB','LB equal','RA single'],[out[:4],out[4:8],out[:8],out[8:]]):
    w=np.array([int(x['bits'])for x in t]);r=np.array([float(x['net'])for x in t]);row=dict(scope=name,n=len(t),bits=w.sum(),**{g:float(np.mean([float(x[g])for x in t]))for g in ['eq','net','first','inter','postFixed','frac']},pooled=float(np.average(r,weights=w)),units=sum(int(x['units'])for x in t),samples=sum(int(x['pixels'])for x in t))
    tbl.append(row);print(name,round(row['net'],6),round(row['pooled'],6),row['samples'],row['units'])
 write('summary_long.csv',tbl)
if __name__=='__main__':report()
