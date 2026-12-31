from data import *
def describe(k):
    z=read(R/'separable'/(k+'.csv'))
    rows=[{a:int(b)for a,b in x.items()}for x in z]
    gain=lambda a,b:sum((x[a]-x[b])/x['price']for x in rows)
    gross=gain('post','exact')
    result=dict(case=k,role=cat[k]['scope'],n=len(z),ref_bits=int(cat[k]['bits']),
      old_loss=gross,cur_nom=gain('old','exact'),post_diff=gain('old','post'),
      n_strict=sum(x['win']for x in rows),n_var=sum(x['changed']>0 for x in rows),
      one_no_rollback=gain('post','one'),one_safe=gain('post','heur1'),three=gain('post','heur2'),from_old=gain('post','heur3'),
      rec_1=sum(x['win']and x['heur1']==x['exact']for x in rows),
      rec_3=sum(x['win']and x['heur2']==x['exact']for x in rows),
      rec_measured=sum(x['win']and x['heur3']==x['exact']for x in rows),
      avg_c=statistics.mean(x['alloc']for x in rows),avg_dp=statistics.mean(x['DP']for x in rows),
      work=sum(x['offers']for x in rows),survivors=sum(x['kept']for x in rows),peak=max(x['peak']for x in rows),avg_probes=statistics.mean(x['probes']for x in rows))
    return result
def main():
    a=[describe(z['case']) for z in read(R/'cases.csv')]
    save(R/'exact.csv',a)
    for tag in ['main','hold','both']:
        z=[k for k in a if k['role']==tag or tag=='both']
        x={k:sum(j[k] for j in z)for k in list(z[0])[2:]}
        print(tag,x['n'],x['n_strict'],x['n_var'],'bits',round(x['old_loss'],3),'equiv',round(100*x['old_loss']/x['ref_bits'],5),'other',round(100*x['cur_nom']/x['ref_bits'],5))
        print('vs',{k:round(x[k]/x['old_loss'],4) for k in ['one_no_rollback','one_safe','three','from_old']}, x['rec_1'],x['rec_3'],x['rec_measured'])
        print('DP',x['work'],x['survivors'],max(j['peak']for j in z))
if __name__=='__main__':main()
