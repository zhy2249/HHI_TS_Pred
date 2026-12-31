from measured import *
from field import summary
import itertools,shutil
d=W/'docs/experiments/results/atg_tq3'
def main():
 out=[];counters=[];rows=[]
 for k in keys:
    z=np.loadtxt(R/'paths'/k/'costs.csv',delimiter=',',skiprows=1);n=int(z[:,0].max())
    a=np.full((n,4,7),np.inf)
    np.minimum.at(a,(z[:,0].astype(int)-1,z[:,10].astype(int)),z[:,16:]/z[:,15:16]+z[:,14:15])
    base=a[:,:,0].min(1);bits=int(cat[k]['bits'])
    pct=lambda r:100*float((base-a[:,np.arange(4),r].min(1)).sum())/bits
    best,r=max((pct(r),r)for r in itertools.product(range(5),repeat=4))
    out.append(dict(case=k,n=n,unified=pct([1]*4),alternating=pct([1,2,1,2]),best=best,mapping='s'+''.join(map(str,r)),unrestricted=100*(base-a.min((1,2))).sum()/bits))
    e,v=summary(k)
    for j in range(30):rows.append(dict(case=k,input=['predictor','full','residual'][j//10],function=['linear','cauchy','smooth','square'][((j%10)+2)//3],scale=0 if j%10==0 else [0.5,1,2][(j%10-1)%3],zero=v[j,0],unit=v[j,1],large=v[j,2],sum=v[j,:].sum()))
    def secs(p):return float(re.search(r'Total Time:\s*([\d.]+) sec',p.read_text())[1])
    counters.append(dict(case=k,Current=secs(R/'price'/k/'enc.log'),R2=secs(R/'inter'/k/'enc.log'),cfg=sha(W/'cfg/encoder_lowdelay_nx2High.cfg'),seqcfg=sha(W/'cfg/per-sequence'/(cat[k]['title']+'.cfg')),raw=jsonfile(E/'local'/k/'record.json')['raw']))
 save(R/'mapping.csv',out);save(R/'proxy.csv',rows);save(R/'inputs.csv',counters)
 for q in 'phase legacy directions mapping price_audit bounds proxy margins selection impact switch rerank inter_native frames rd_points sequence_status timepoints runtime source dec_check rebuild rejected cross balance inputs'.split():
    shutil.copy2(R/(q+'.csv'),d)
 shutil.copy2(R/'RD.md',d)
 f=R/'render.py'
 t=f.read_text().replace('size:12.0pt','size:12.55pt').replace('leading:0.79em','leading:0.83em').replace('size:9.65pt','size:10pt').replace('inset:4pt','inset:5pt').replace('spacing:0pt','spacing:3.5pt').replace(' 9 parallel',' 9 parallel')
 if 'norm(z)'not in t:
    t=t.replace("return re.sub(r'^<",'''r.stdout=r.stdout.replace("parallel z parallel","norm(z)").replace("parallel v parallel","norm(v)").replace("parallel epsilon.alt parallel","norm(epsilon.alt)").replace("parallel Pi_U e parallel","norm(Pi_U e)")
    return re.sub(r'^<''')
 f.write_text(t)
if __name__=='__main__':main()
