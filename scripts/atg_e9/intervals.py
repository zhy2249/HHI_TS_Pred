"""Separate mini-GOP length effects from absolute counts. Segments here are bit diagnostics, not independent RD curves."""
from combine import *
from streams import prefix
from collections import defaultdict
def summarize(tagset,label,models):
    per=[];totals=[]
    for tag,k,n,path in inventory():
        if tag not in tagset:continue
        title=k.split('_')[1]
        if n<=3:limits=[1,n]
        elif n<=8:limits=[1,n]
        else:limits=[1,8,16,n]
        files={'Current':path/'input.bin','E85-M':r/'rows'/k/'stream.bin'}
        for name in models:files[name]=r/name/k/'stream.bin'
        prev=0;last={k:0 for k in files}
        full={m:f.read_bytes()for m,f in files.items()}
        for end in limits:
            sizes={m:count(prefix(z,end)) for m,z in full.items()}
            bits={m:sizes[m]-last[m]for m in files}
            for m,v in bits.items():
                per.append(dict(scope=tag,case=k,title=title,qp=k.split('_q')[-1],method=m,start=prev,end=end-1,
                        bits=v,current=bits['Current'],M=bits['E85-M'],pct_current=100*(v/bits['Current']-1),pct_m=100*(v/bits['E85-M']-1)))
            prev=end;last=sizes
        assert all(count(full[m])==last[m]for m in files)
    for start,end in sorted({(v['start'],v['end'])for v in per}):
        for m in files:
            subset=[v for v in per if v['method']==m and v['start']==start]
            total=sum(x['bits']for x in subset);ref=sum(x['current']for x in subset);baseM=sum(x['M']for x in subset)
            totals.append(dict(method=m,n=len(subset),start=start,end=end,current=ref,M=baseM,bits=total,pct_current=100*(total/ref-1),pct_m=100*(total/baseM-1),avg_point=st.mean(x['pct_current']for x in subset),worse_than_current=sum(x['pct_current']>0 for x in subset),worse_than_m=sum(x['pct_m']>0 for x in subset)))
    save(r/'intervals'/(label+'.csv'),per);save(r/'intervals'/(label+'_combined.csv'),totals)
    for x in totals:
        if x['method']in ('s2_med','s2_high','E85-M'):print(label,x['method'],x['start'],x['end'],round(x['pct_current'],4),round(x['pct_m'],4),x['worse_than_m'])
if __name__=='__main__':
    for key,labels in [('CE32',['history','dev32','unseen32']),('short',['main','classB'])]:
        summarize(labels,key,['s1_med','s1_full','s2_med','s2_high','s2_lite'])

