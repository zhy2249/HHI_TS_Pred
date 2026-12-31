from native import *
from streams import typ,nal
from program import parse
import ts_results_ledger as ledger
labels=['P1','U1']
cases=[(l,k)for l in labels for k in keys if (l=='P1'or k.endswith('37'))]+[('P1',v['name'])for v in jsonfile(R/'locked.json')]
def paths(label,k):
 if k in keys:return (P3/'price'/k,R/('native'if label=='P1'else'unative')/k)
 return tuple(R/'check'/k/p for p in ['Current',label])
def data(label,k):
 old,p=paths(label,k)
 current=old/('stream.bin'if k in keys else 'trial.bin')
 stream=p/('new.bin'if k in keys else 'trial.bin')
 y,d=['encoded.yuv','decoded.yuv'] if k in keys else ['rec.yuv','out.yuv']
 title=k.split('_s')[0].replace('lowdelay_','')
 qp=int(k[-2:])
 row=jsonfile(p/'result.json')
 frames=read(p/'frames.csv') if k in keys else read(old/'frames.csv')+read(p/'frames.csv')
 c0,c1=[[v for v in frames if v['method']==kind]for kind in ['Current',label]]
 assert len(c0)==len(c1)==3 and sha(p/y)==sha(p/d)
 if k in keys:assert sha(stream)==row['new_sha'] and sha(current)==row['current_sha']
 else:assert sha(stream)==row['stream'] and sha(current)==jsonfile(old/'result.json')['stream']
 groups=[]
 x,y=[f.read_bytes()for f in (current,stream)]
 B,C=count(x),count(y)
 sps=lambda d:sum(8*(len(a)+len(b))for a,b in nal(d)if typ(b)==17)
 assert B==sum(int(r['bits'])for r in c0)and C==sum(int(r['bits'])for r in c1)
 fps=int(re.search(r'FrameRate\s*:\s*(\d+)',(W/'cfg/per-sequence'/(title+'.cfg')).read_text())[1])
 h=read(old/'prices.csv')
 ct0=[q for q in h if q['poc']=='0']
 assert len(set(q['ctu']for q in ct0))==len(ct0)
 mode={int(v[1]):int(v[2])for v in csv.reader((p/'mode.csv').read_text().splitlines())if v[0]=='0'}
 assert len(mode)==len(ct0)
 if label=='P1':
    for a in ct0:
        v=mode[int(a['ctu'])]
        assert v==2 or (v==1)==(float(a['dq'])<2**((int(a['qp'])-3.)/3.-4.))
    n=sum(v==1 for v in mode.values());side=len(mode)
 else:
    w=7 if title=='RaceHorsesC'else 10
    s=(p/'tq4-u1.plan').read_text().strip()
    dec=parse(s,w,len(mode)//w).ravel().tolist()
    assert dec==[mode[j]for j in range(len(mode))]
    n=sum(v!=0 for v in mode.values());side=len(s)
 def seconds(folder,filename='enc.log'):
    t=(folder/filename).read_text(errors='replace')
    return float(re.search(r'Total Time:\s*([\d.]+) sec',t)[1])
 class0='dev' if k in keys else 'new'
 base=dict(method=label,cohort=class0,case=k,title=title,start=int(re.search(r'_s(\d+)_',k)[1]),qp=qp)
 result=dict(**base,frames=3,cur=B,new=C,currFile=len(x),testFile=len(y),baseKbps=B*fps/3000,testKbps=C*fps/3000,ratePct=100*(C-B)/B,sps=sps(y)-sps(x),ep=side,active=n,ctus=len(mode),
  enc0=seconds(old),enc1=seconds(p),dec=seconds(p,'dec.log'),reference=sha(current),test=sha(stream),rec=sha(p/d),changes=sum(r['md5']!=u['md5'] for r,u in zip(c0,c1)))
 for j in 'yuv':
    a,b=[stat.mean(float(t[j])for t in sec)for sec in (c0,c1)]
    result['cur'+j]=a;result['new'+j]=b;result['delta'+j]=b-a
 def mapped(co):
    a=read(co/'ctus.csv')
    for t in a:assert abs(float(t['stored'])/32768-float(t['dist'])/float(t['plain'])-int(t['frac'])/32768)<1.e-6
    u={(int(v['poc']),int(v['ctu']),int(v['side'])):v for v in a};assert len(u)==len(a)
    return u
 comp=[]
 a,b=mapped(old),mapped(p);assert a.keys()==b.keys()
 for pic in [0,1,2,'sum']:
    pairs=[(v,b[j])for j,v in a.items()if j[0]==pic or pic=='sum']
    diff=lambda t:sum(float(new[t])-float(prev[t])for prev,new in pairs)
    tag=lambda rows:sum(int(t['bits'])for t in rows if pic=='sum'or int(t['poc'])==pic)
    dr=diff('frac')/32768;dd=diff('dist')
    dd1=sum((int(n['dist'])-int(v['dist']))/float(v['plain'])for v,n in pairs)
    drift=sum(int(n['dist'])*(1/float(n['plain'])-1/float(v['plain']))for v,n in pairs)
    dcost=diff('stored')/32768
    assert abs(dcost-dr-dd1-drift)<1.e-6
    comp.append(dict(**base,poc=pic,N=len(pairs),dRate=tag(c1)-tag(c0),dEst=dr,dD=dd,dDeq=dd1,drift=drift,dCost=dcost,dbf=diff('db')/32768,mixed=tag(c1)-tag(c0)+dd1,diffCU=sum(u['cus']!=v['cus']for u,v in pairs),diffTU=sum(u['tus']!=v['tus']for u,v in pairs)))
 print(label,k,round(result['ratePct'],5),*[round(result['delta'+t],5)for t in 'yuv'],n,len(mode),result['sps'],side,round(comp[-1]['mixed'],2),flush=True)
 return result,comp,[dict(experiment=label,**v)for v in frames]
def tabulate(rows):
 ledger.self_test();out=[];table=[]
 for label,title in sorted(set((z['method'],z['title']) for z in rows)):
    a=[]
    for q in ledger.QPS:
        v=next((x for x in rows if x['method']==label and x['title']==title and x['qp']==q),None)
        entry=dict(experiment='TQ4-'+label,sequence=title,configuration='LB_HIGH',qp=q,status='measured'if v else'missing',anchor_record_status='pass',
          anchor_rate_kbps=v['baseKbps']if v else '',test_rate_kbps=v['testKbps']if v else '',source='native.csv#'+str(2+rows.index(v))if v else 'unmeasured')
        for t in 'yuv':
            entry['anchor_psnr_'+t+'_db']=v['cur'+t]if v else''
            entry['test_psnr_'+t+'_db']=v['new'+t]if v else''
        a.append(entry)
    out.extend(a)
    b=ledger.sequence_result(a);assert b['status']=='incomplete'and b['bd_611_pct']==''
    table.append(dict(method=label,sequence=title,**b))
 for f,a in [('points',out),('curves',table)]: (R/(f+'.csv')).write_text(ledger.csv_text(a))
 t=ledger.markdown_table(['方法','片名','QP','Current kbps','测试 kbps','ΔY','ΔU','ΔV'],[[u['method'],u['title'],str(u['qp'])]+[str(round(u[x],6))for x in ['baseKbps','testKbps','deltay','deltau','deltav']]for u in rows])
 if not isinstance(t,str):t='\n'.join(t)
 (R/'RD.md').write_text('# TQ4 原生三帧测点\n\n'+t+'\n\n[完整参考和分量](points.csv) · [曲线状态](curves.csv)\n')
if __name__=='__main__':
 tables=[];amount=[];frames=[]
 for l,k in cases:
    if (paths(l,k)[1]/'result.json').exists():
       v,b,a=data(l,k);tables.append(v);amount+=b;frames+=a
 if 'final'in sys.argv:
    assert len(tables)==8
    save(R/'TQ4-native.csv',tables);save(R/'balance.csv',amount);save(R/'frames.csv',frames);tabulate(tables)
