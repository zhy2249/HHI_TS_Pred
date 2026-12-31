from base import *
def analyze(n):
 obs=get(n);b=get('bvi');res=[];ind=[]
 for mode,ls in by(obs,lambda x:x['method']).items():
  for f in [*sorted(set(int(r['group'])for r in ls)),-1]:
   row=dict(name=mode,group=f)
   for c in ['LB','RA']:
    data=[x for x in ls if (int(x['group'])==f or f<0)and b[int(x['case_id'])]['cfg']==c]
    total=lambda k:sum(float(x[k])for x in data)
    den=total('pop');orig=total('base')-total('old');gain=total('base')-total('new')
    row.update({c+'_n':round(den),c+'_base':orig,c+'_gain':gain,c+'_ret':100*gain/orig if orig else 0,c+'_diff':1e6*(gain-orig)/den,c+'_kl':1.e6*total('kl')/den})
   row.update(score=.35*(row['LB_ret']+row['RA_ret'])+.3*min(row['LB_ret'],row['RA_ret']))
   (ind if f>=0 else res).append(row)
 save(n+'_summary',res);save(n+'_families',ind)
 for r in sorted(res,key=lambda v:-v['score']):print(r['name'],*(round(r[k],2)for k in ['LB_ret','RA_ret','LB_kl','RA_kl']))
if __name__=='__main__':analyze(sys.argv[1])

