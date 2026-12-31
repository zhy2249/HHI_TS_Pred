from common import *
lib=wt/'atg-e9-lab/HHI_TS_pred/scripts'
sys.path[:0]=[str(W/'scripts'),str(lib/'atg_e85'),str(lib/'atg_e81')]
from rates import curve,BD,self_test
from streams import count,prefix,rewrite
from validate import signal
base={x['case']:x for x in read(E/'reference.csv')}
def matrix(sc,prefix_name,roster):
    table={};hdr=[]
    for k,c in cat.items():
        if c['scope'] not in sc:continue
        p,info=area(k);raw=(p/'input.bin').read_bytes()
        x=base[k];n=int(c['frames'])
        assert count(raw)==int(c['bits'])==int(x['bits']) and x['sha256']==c['sha256']
        orig=dict(case=k,cohort=c['scope'],title=c['title'],category=c['category'],start=c['start'],frames=n,scope=prefix_name,name='Current',qp=c['qp'],bits=count(raw),file_bits=8*len(raw),sha256=sha(p/'input.bin'),**{j:x[j]for j in ['psnr_y_db','psnr_u_db','psnr_v_db','rate_kbps']})
        table[c['title'],'Current',int(c['qp'])]=orig
        for tag,folder,mask,marker in roster:
            v=R/folder/k/str(mask)
            bare,d=rewrite(raw,p,v,n);blob=signal(bare,marker);(v/'stream.bin').write_bytes(blob)
            now=count(blob);fi=count(prefix(blob,1));first=count(prefix(raw,1))
            rec=dict(orig,name=tag,bits=now,file_bits=8*len(blob),sha256=sha(v/'stream.bin'),rate_kbps=now*float(orig['rate_kbps'])/int(orig['bits']))
            table[c['title'],tag,int(c['qp'])]=rec
            hdr.append(dict(case=k,method=tag,signal=now-count(bare),first=fi-first,later=now-fi-(count(raw)-first),overall=now-count(raw),percent=100*(now/count(raw)-1)))
    t=sorted(set(i[0]for i in table));a=[];q=[];avg=[]
    for tag,*_ in roster:
        for name in t:
            row=curve(table,name,'Current',tag)
            assert row['gap']<1e-8
            a.append(dict(row,category=table[name,tag,22]['category']))
            for qp in (22,27,32,37):q.append(dict(curve(table,name,'Current',tag,qp),point=qp))
        for category in ('C','E','CE'):
            b=[i for i in a if i['method']==tag and (i['category']==category or category=='CE')]
            if not b:continue
            avg.append(dict(scope=prefix_name,method=tag,category=category,n=len(b),wins=sum(i['bd_611_pct']<0 for i in b),**{j:stat.mean(i[j] for i in b)for j in BD}))
            print(prefix_name,tag,category,len(b),round(avg[-1]['bd_611_pct'],5))
    for name,val in [('points',list(table.values())),('curve',a),('mean',avg),('qp',q),('fees',hdr)]:save(R/'result'/prefix_name/(name+'.csv'),val)
def basic(folder='int'):
    return [(str(t),folder,t,0xD200+t) for t in (120,124,7,127)]
if __name__=='__main__':
    self_test();matrix(['main'],'dev',basic())
