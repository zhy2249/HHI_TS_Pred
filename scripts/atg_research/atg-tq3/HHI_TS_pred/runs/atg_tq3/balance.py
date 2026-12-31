from inter import *
from streams import typ,nal
import ts_results_ledger as ledger
def nalbits(raw):return sum(8*(len(a)+len(b)) for a,b in nal(raw)if typ(b)==17)
def diff(k):
    p=root/k;b=R/'price'/k
    f=read(p/'frames.csv')
    a,b1=[p/'new.bin',b/'stream.bin'];sps=nalbits(a.read_bytes())-nalbits(b1.read_bytes())
    rows=[]
    def mapping(u):
        x=read(u/'ctus.csv')
        y={tuple(map(int,[v[t]for t in ['poc','ctu','side']])):v for v in x}
        assert len(x)==len(y)
        for v in x:
            assert abs(float(v['stored'])-float(v['basecost']))<1.e-4
            assert abs(float(v['basecost'])/32768-float(v['frac'])/32768-float(v['dist'])/float(v['plain']))<1.e-6
        return y
    cur=mapping(b);new=mapping(p)
    assert cur.keys()==new.keys()
    for frame in [0,1,2,'total']:
        pair=[(old,new[s])for s,old in cur.items()if frame=='total'or s[0]==frame]
        def field(row,t):return float(row[t])
        def delta(t):return sum(field(v,t)-field(u,t) for u,v in pair)
        exact=lambda tag:sum(int(z['bits'])for z in f if z['method']==tag and (frame=='total'or int(z['poc'])==frame))
        rate=exact('R2')-exact('Current')
        dR=delta('frac')/32768;dD=delta('dist')
        dDeq=sum((field(v,'dist')-field(u,'dist'))/field(u,'plain')for u,v in pair)
        fee=sum(field(v,'dist')*(1/field(v,'plain')-1/field(u,'plain'))for u,v in pair)
        s=delta('stored')/32768
        assert abs(s-dR-dDeq-fee)<1.e-5
        rows.append(dict(case=k,poc=frame,pairs=len(pair),dActual=rate,dEst=dR,dD=dD,dDeq=dDeq,dLambda=fee,changesLambda=sum(u['plain']!=v['plain']for u,v in pair),
            dBest=s,dDBoffset=delta('db')/32768,dOther=rate-dR,spsDelta=sps if frame in [0,'total']else 0,
            actualPlusD=rate+dDeq,norm=-100*(dDeq+rate)/exact('Current'),changedTU=sum(u['tus']!=v['tus']for u,v in pair),changedCU=sum(u['cus']!=v['cus']for u,v in pair)))
    print(k,rows[-1])
    return rows
def catalog():
    ledger.self_test()
    idx=[];summary=[];cases=read(R/'inter_native.csv')
    for title in ['RaceHorsesC','FourPeople']:
        s=[]
        for q in ledger.QPS:
            k=next(a for a in cat if cat[a]['scope']=='hold'and cat[a]['title']==title and int(cat[a]['qp'])==q)
            z=next((y for y in cases if y['case']==k),None)
            item=dict(experiment='TQ3-R2',sequence=title,configuration='LB_HIGH',start=cat[k]['start'],frames=3,qp=q,anchor_record_status='pass',status='measured'if z else'missing',
                 anchor_rate_kbps=z['reference_kbps']if z else '',test_rate_kbps=z['kbps']if z else '')
            for c in 'yuv':
                item['anchor_psnr_'+c+'_db']=z['ref_'+c]if z else ''
                item['test_psnr_'+c+'_db']=z[c]if z else ''
            item['source']='inter_native.csv#'+str(2+cases.index(z))if z else 'unmeasured'
            s.append(item);idx.append(item)
        y=ledger.sequence_result(s)
        assert y['status']=='incomplete'and y['measured_points']==2 and all(y[t]==''for t in ledger.BD)
        summary.append(dict(sequence=title,**y))
    for name,data in [('rd_points',idx),('sequence_status',summary)]:
        (R/(name+'.csv')).write_text(ledger.csv_text(data))
    headings=['Sequence','QP','Status','Current kbps','R2 kbps','Y','U','V']
    data=[[r['sequence'],str(r['qp']),r['status']]+[str(round(float(r[t]),6))if r[t]!=''else '—' for t in ['anchor_rate_kbps','test_rate_kbps','test_psnr_y_db','test_psnr_u_db','test_psnr_v_db']]for r in idx]
    t=ledger.markdown_table(headings,data)
    if not isinstance(t,str):t='\n'.join(t)
    (R/'RD.md').write_text('# TQ3-R2 · LB_HIGH · 3 frames\n\n'+t+'\n\n[Paired Y/U/V](rd_points.csv) · [BD-rate unavailable](sequence_status.csv)\n')
if __name__=='__main__':
 if 'all'in sys.argv:
    save(R/'balance.csv',sum([diff(k)for k in keys],[]));catalog()
    save(R/'frames.csv',sum([read(root/k/'frames.csv')for k in keys],[]))
 else:
    for k in keys:
        if (root/k/'frames.csv').exists():diff(k)
