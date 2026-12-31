from metrics import *
from statistics import mean
from collections import defaultdict
Q=('y','u','v')
dest=R/'tables'
dest.mkdir(exist_ok=True)
def fetch(job,stage,final=False):
 p=work/stage/key(job)
 if not (p/'verify.json').exists():return None
 return verify(job,stage) if final else jsonfile(p/'verify.json')
def adelta(test,ref):return (test/ref-1)*100
def averageCurve(rows):
    rates={}
    for c in Q:
        a=[(r['anchor_psnr_'+c+'_db'],r['anchor_rate_kbps'])for r in rows]
        b=[(r['test_psnr_'+c+'_db'],r['test_rate_kbps'])for r in rows]
        rates['cubic_'+c]=bd_rate(a,b,'cubic')[0]
    rates['cubic_611']=sum(rates['cubic_'+k]for k in 'yyyyyyuv')/8
    return rates
def one(u,t,n,a,b):
 assert all(a[z]==b[z]for z in ('frames','raw','cfg','cfgseq','fps','case')if z in a)
 h=dict(case=a['case'],config=u+'_HIGH',sequence=t,cl='E'if t=='Johnny'else'C',qp=n,start=64,frames=a['frames'])
 assert a['frames']==b['frames']and a['md5ok']==b['md5ok']==h['frames']
 comp=dict(**h,status='measured',anchor_record_status='pass',test_record_status='pass',anchor_bits=a['bits'],test_bits=b['bits'],anchor_rate_kbps=a['kbps'],test_rate_kbps=b['kbps'],rate_pct=adelta(b['bits'],a['bits']))
 for c in Q:
    comp['anchor_psnr_'+c+'_db']=a[c];comp['test_psnr_'+c+'_db']=b[c];comp['delta_'+c+'_db']=b[c]-a[c]
 comp.update(anchor_s=a['cpu'],test_s=b['cpu'],increment_s=b['cpu']-a['cpu'],time_pct=adelta(b['cpu'],a['cpu']),baseCore=a['core'],testCore=b['core'],rawCPU_pct=adelta(b['process'],a['process']))
 fs=[read(work/v/a['case']/'frames.csv')for v in ('Current','DQ8')]
 assert [x['poc']for x in fs[0]]==[x['poc']for x in fs[1]]
 split=[]
 for label,m in [('I','I'),('inter','B'),('all','')]:
    g=[]
    for data in fs:g.append([v for v in data if not m or v['frame']==m])
    assert len(g[0])==len(g[1])>0
    for x,y in zip(*g):assert (x['poc'],x['qp'],x['nal'])==(y['poc'],y['qp'],y['nal'])
    A,B=[sum(int(z['bits'])for z in row)for row in g]
    if label=='all':assert A==a['bits']and B==b['bits']
    row=dict(**h,part=label,N=len(g[0]),deltaBits=B-A,base=A,test=B,rate_pct=adelta(B,A),same=sum(x['md5']==y['md5']for x,y in zip(*g)))
    for c in Q:
        x0,x1=[mean(float(z[c])for z in row0)for row0 in g]
        row['delta_'+c+'_db']=x1-x0
    split.append(row)
 comp.update(changedFrames=h['frames']-split[-1]['same'],anchorMd5ok=a['md5ok'],testMd5ok=b['md5ok'])
 counter=dict(**h,**{name:b[name] for name in ['blocks','dense','ends','edits','end_wins','edit_wins']})
 for name in ['dense','end_wins','edit_wins']:counter[name+'_pct']=100*counter[name]/counter['blocks']
 return comp,split,counter,[dict(case=h['case'],version=v,**z)for v,arr in zip(['Current','DQ8'],fs)for z in arr]
def record(f,data):
 if data:(dest/f).write_text(ledger.csv_text(data))
def report(final=False):
 ledger.self_test()
 curves=[];points=[];raw=[];frames=[];parts=[];counts=[];qpbd=[];summary=[];byq=[]
 paired=[];run=[]
 for u in ('LB','RA'):
    for t in titles:
        g=[]
        for n in QPS:
            job=(u,t,n)
            ls=[fetch(job,k,final) for k in ('Current','DQ8')]
            raw.extend([r for r in ls if r])
            if not all(ls):
                if final:raise ValueError('missing '+key(job))
                continue
            a,b=ls
            row,detail,ct,fr=one(u,t,n,a,b)
            g.append(row);points.append(row);parts.extend(detail);counts.append(ct);frames.extend(fr)
            print(u,t,n,'dR=%.4f%% dY=%.4f dU=%.4f dV=%.4f t=+%.2f%%'%(row['rate_pct'],row['delta_y_db'],row['delta_u_db'],row['delta_v_db'],row['time_pct']))
            for side in ('Current','DQ8'):
                p=work/side/key(job)
                a0=jsonfile(p/'done.json')
                run.append(dict(case=key(job),side=side,**{k:a0[k]for k in ['start','end','realEnd','cpu','user','sys','peak','log','ckUser','ckSys','segments','checkpoints','app_time']},history=a0.get('history_match','')))
        if len(g)!=4:continue
        calc=ledger.sequence_result(g)
        assert calc['status']=='complete',calc
        A,B=[sum(z[r]for z in g)for r in ['anchor_s','test_s']]
        head=dict(config=u+'_HIGH',sequence=t,cl=g[0]['cl'],frames=g[0]['frames'])
        curves.append(dict(**head,**calc,**averageCurve(g),base_s=A,test_s=B,delta_s=B-A,time_pct=adelta(B,A),mean_point_time_pct=mean(x['time_pct']for x in g)))
        print('=>',u,t,[round(calc[key],5)for key in ledger.BD],round(adelta(B,A),3))
        for n in QPS:
            c=ledger.qp_result(g,n)
            assert c['status']=='calculated',c
            qpbd.append(dict(**head,**c))
    same=[v for v in curves if v['config']==u+'_HIGH']
    if len(same)==2:
        A,B=[sum(z[r]for z in same)for r in ['base_s','test_s']]
        summary.append(dict(config=u+'_HIGH',sequences=2,frames=same[0]['frames'],**{k:mean(x[k]for x in same)for k in list(ledger.BD)+['cubic_611']},
               base_s=A,test_s=B,delta_s=B-A,time_pct=adelta(B,A),time_mean_title_pct=mean(x['time_pct']for x in same),time_mean_point_pct=mean(x['mean_point_time_pct']for x in same)))
        print(summary[-1])
        for qp in QPS:
            c=[x for x in qpbd if x['config']==u+'_HIGH'and x['qp']==qp]
            g=[x for x in points if x['config']==u+'_HIGH'and x['qp']==qp]
            A,B=[sum(z[r]for z in g)for r in ['anchor_s','test_s']]
            byq.append(dict(config=u+'_HIGH',qp=qp,**{k:mean(x[k]for x in c)for k in list(ledger.BD)},base_s=A,test_s=B,time_pct=adelta(B,A)))
 for k,v in [('timing',run),('inputs',raw),('points',points),('frames',frames),('contributions',parts),('activity',counts),('curves',curves),('qpbd',qpbd),('averages',summary),('byqp',byq)]:
    record(k+'.csv',v)
 if final:
    assert len(curves)==4 and len(points)==16 and len(raw)==32 and len(frames)==1040
    doc=ledger.markdown_table(['配置','片名','QP','Current kbps','DQ8 kbps','ΔY','ΔU','ΔV','编码时间变化'],[[v['config'],v['sequence'],str(v['qp'])]+['%.5f'%v[m]for m in ['anchor_rate_kbps','test_rate_kbps','delta_y_db','delta_u_db','delta_v_db']]+['%+.2f%%'%v['time_pct']]for v in points])
    if not isinstance(doc,str):doc='\n'.join(doc)
    (dest/'RD.md').write_text('# 逐点闭环数据\n\n'+doc+'\n\n[完整分量](points.csv) · [曲线](curves.csv) · [逐 QP 替换](qpbd.csv)\n')
if __name__=='__main__':report('final'in sys.argv)
