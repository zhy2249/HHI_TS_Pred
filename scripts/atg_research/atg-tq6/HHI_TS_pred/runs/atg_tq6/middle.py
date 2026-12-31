from rd6 import *
def interim(t):
 rows=[]
 cs=[k for k in cases if t in k];a= [r for r in cs if all((dest(m,r)/'ok.json').exists()for m in (1,2))]
 if len(a)!=4:print(t,len(a),'complete');return
 for k in cs:
    rows.extend(collect(k,n,False)[0]for n in ('Current','F5','F3','S1','S2'))
 for ref,app in comparisons[:8]:
    prices=[]
    for k in cs:
        A,B=(next(r for r in rows if r['key']==k and r['method']==n)for n in (ref,app))
        prices.append(dict(qp=A['qp'],status='measured',test_record_status='pass',anchor_record_status='pass',test_rate_kbps=B['rate_kbps'],anchor_rate_kbps=A['rate_kbps'],**{n+'_psnr_'+c.lower()+'_db':r[c] for n,r in [('anchor',A),('test',B)]for c in 'YUV'}))
    r=ledger.sequence_result(prices)
    print(t,app,'vs',ref,*[round(r[q],5)for q in ledger.BD])
if __name__=='__main__':interim('Race');interim('Four')
