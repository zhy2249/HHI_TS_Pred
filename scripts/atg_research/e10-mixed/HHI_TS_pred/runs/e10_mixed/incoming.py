from shared import *
import ts_results_ledger as led
from ts_fixed_analyze import sheet_values
from ts_fixed_workbook_analysis import CLASSES
from collections import Counter,defaultdict
def scan():
 led.self_test()
 target=R/'external';target.mkdir(exist_ok=True)
 pts=[];curves=[];summary=[];qp=[];prior=None;files=[]
 for i,f in enumerate(sorted(attach.glob('JVET-hhi_10_v*.xlsm')),1):
    a,t=[sheet_values(f,z)for z in ('Reference','Test')];group=defaultdict(list)
    ref={}
    for cell,key in a.items():
        if not cell.startswith('A')or not isinstance(key,str)or '.ecm.'not in key:continue
        row=cell[1:];assert t[cell]==key
        if a.get('B'+row)==None and t.get('B'+row)==None:continue
        assert a.get('J'+row)=='pass'and t.get('J'+row)=='pass',(key,a.get('J'+row),t.get('J'+row))
        title,config=key.split('.Q')[0],key.split('.')[-1];q=int(key.split('.Q')[1].split('.')[0])
        pt=dict(source=f.name,group=i,config=config,cl=CLASSES.get(title,'?'),sequence=title,qp=q,key=key,ref_sheet='Reference',test_sheet='Test',row=int(row),status='measured')
        for x,r in ((a,'anchor'),(t,'test')):
            for s,l in zip(['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db','enc_s','dec_s','enc_mem','dec_mem','record_status'],'BCDEFGHIJ'):
                pt[r+'_'+s]=x[l+row]
        ref[key]=[a[z+row]for z in 'BCDEFG']
        pt['dr']=100*(pt['test_rate_kbps']/pt['anchor_rate_kbps']-1)
        pt['same']=all(a[z+row]==t[z+row]for z in 'CDE')
        group[(config,title)].append(pt);pts.append(pt)
    print(i,'same quality',sum(r['same']for rows0 in group.values()for r in rows0),'anchors equal',ref==prior if prior else True,'vs prev rate+psnr',sum(ref[z][:4]!=prior[z][:4] for z in ref) if prior else '-')
    prior=ref
    files.append(dict(group=i,source=f.name,sha256=sha(f),points=len(ref)))
    for (config,title),g in group.items():
        base=dict(source=f.name,group=i,config=config,cl=g[0]['cl'],sequence=title)
        c=led.sequence_result(g);assert c['status']=='complete',c
        for metric in ['enc','dec']:
            a0,b0=[sum(y[s+'_'+metric+'_s']for y in g)for s in ['anchor','test']]
            c[metric+'_pct']=100*b0/a0
        curves.append(dict(**base,**c))
        for q in qps:qp.append(dict(**base,**led.qp_result(g,q)))
    for config in ['lb','ra']:
        g=[q for q in curves if q['config']==config and q['group']==i]
        print(config,' '.join(r['sequence']+' %.3f'%r['bd_611_pct'] for r in g))
        for cl in ['all',*sorted(set(q['cl']for q in g))]:
            sg=[q for q in g if cl in ('all',q['cl'])]
            sp=[q for q in pts if q['group']==i and q['config']==config and cl in ('all',q['cl'])]
            r=dict(group=i,config=config,cl=cl,n=len(sg),**{k:st.mean(z[k]for z in sg) for k in (*led.BD,'dec_pct','enc_pct')})
            for metric in ['enc','dec']:r['sum_'+metric+'_pct']=100*sum(y['test_'+metric+'_s']for y in sp)/sum(y['anchor_'+metric+'_s']for y in sp)
            summary.append(r)
            print(cl,' '.join('%.4f'%r[k]for k in (*led.BD,'dec_pct','sum_dec_pct')), 'by qp',' '.join('%.3f'%st.mean(y['dr']for y in sp if y['qp']==q)for q in qps))
 for name,data in [('catalog',files),('points',pts),('curves',curves),('qp',qp),('summary',summary)]:save(target/(name+'.csv'),data)
if __name__=='__main__':scan()
