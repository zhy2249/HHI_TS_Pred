"""Diagnostic integration of actual integer payloads; not a native run."""
from foundation import *
from remux import signal,rewrite
import statistics as sts
digits={'FourPeople':60,'Johnny':60,'RaceHorsesC':30,'BasketballDrill':50,'Cactus':50,'BasketballDrive':50,'BQTerrace':60,'BQMall':60,'BasketballPass':50}
def data(tag,k,n,p):
    log=p/'encode.log'
    if tag=='classB':log=b8/'native'/k/'v0/encode.log'
    if not log.exists():return None
    title=k.split('_')[1]
    if title not in digits:return None
    qp=int(k.split('_q')[-1]);fps=digits[title]
    content=log.read_text()
    frames=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',content,re.M)
    assert len(frames)==n and [z[-1] for z in frames]==json.loads((p/'ready.json').read_text())['md5']
    info=re.search(r'^\s*'+str(n)+r'\s+a\s+([0-9.]+)\s+(?:[0-9.]+\s+){4}(\w+)\s+(\w+)\s+(\w+)',content,re.M)
    d=lambda s:struct.unpack('>d',bytes.fromhex(s.zfill(16)))[0]
    ps=[d(v)for v in info.groups()[1:]]
    assert max(abs(sts.mean(d(u[3+j])for u in frames)-ps[j])for j in range(3))<1.e-9
    bits=count((p/'input.bin').read_bytes())
    assert sum(int(v[2])for v in frames)==bits and abs(float(info[1])-bits*fps/n/1000)<.000051
    return title,qp,fps,ps
def rates9(candidates,where,tags,keep=False,control=None):
    # Tuple (method name, subdirectory, marker)
    self_test()
    pts=[];curves=[];subs=[];means=[];extra=[]
    ck={v['key']:v for v in rows(result/'replay.csv')}
    for sc in tags:
        a={};subjects=[]
        for tag,k,n,p in cases():
            if tag!=sc:continue
            src=(p/'input.bin').read_bytes();trial={'Current':src}
            for key,loc,mark in [('E85-M','rows',0xe855)]+candidates:
                store=r/loc/k
                stream=signal(rewrite(src,p,store,n)[0],mark)
                trial[key]=stream
                if keep:(store/'stream.bin').write_bytes(stream)
            assert bytedigest(trial['E85-M'])==ck[k]['hash']
            info=data(sc,k,n,p);a0=count(src);m=count(trial['E85-M'])
            for key,z in trial.items():
                bits=count(z)
                rec=dict(scope=sc,case=k,frames=n,name=key,bits=bits,file_bits=len(z)*8,current_bits=a0,m_bits=m,pct_cur=100*(bits/a0-1),pct_m=100*(bits/m-1),sha256=bytedigest(z))
                extra.append(rec)
                if info is None:continue
                title,q,fps,ps=info
                if title not in subjects:subjects.append(title)
                v=dict(**rec,title=title,start=int(k.split('_')[2][1:]),qp=q,psnr_y_db=ps[0],psnr_u_db=ps[1],psnr_v_db=ps[2],rate_kbps=bits*fps/n/1000,
                       current_rate_kbps=a0*fps/n/1000,current_psnr_y_db=ps[0],current_psnr_u_db=ps[1],current_psnr_v_db=ps[2],source='archive' if key=='Current' else 'integer-replay')
                assert (title,key,q)not in a
                a[title,key,q]=v;pts.append(v)
        for q,name in enumerate(['E85-M']+[v[0]for v in candidates]):
            for anchor in ['Current','E85-M']+([control]if control and control!=name else []):
                if anchor==name or (anchor==control and name=='E85-M'):continue
                good=[]
                for title in subjects:
                    if not all((title,m,k)in a for m in (anchor,name)for k in (22,27,32,37)):continue
                    v=curve(a,title,anchor,name)
                    curves.append(v);good.append(v)
                    for k in (22,27,32,37):subs.append(dict(**curve(a,title,anchor,name,k),replaced=k))
                if good:
                    mn=dict(scope=sc,reference=anchor,method=name,**{k:sts.mean(v[k]for v in good)for k in BD},points=4*len(good))
                    means.append(mn)
                    print(sc,name,anchor,*[round(v['bd_611_pct'],5)for v in good],'mean',round(mn['bd_611_pct'],5))
    for fname,z in [('points',pts),('curves',curves),('qp',subs),('means',means),('bits',extra)]:
        if z:save(where/(fname+'.csv'),z)
if __name__=='__main__':
    dest,tags,mark,*lst=sys.argv[1:]
    rates9([(key,key,int(mark,0)+i) for i,key in enumerate(lst)],r/dest,tags.split(','),True)

