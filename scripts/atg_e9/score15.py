"""Development-only sign screen. Holdout and additional titles are not read by this program."""
from collect15 import *
from scipy.special import expit
import lightgbm as lgb
train=['fit','transfer']
cohorts={'fit':train,'CE3':['main'],'B3':['classB'],'CE32dev':['history','dev32']}
def estimate():
    load()
    rec=rows(area/'verified.csv')
    current={k:count((p/'input.bin').read_bytes())for tag,k,n,p in inventory()if tag in tags}
    allrows=[];points=[]
    for o in [0,1,2]:
        files={}
        for v in rec:
            k=v['case'];x=np.memmap(area/k/f'design{o}.u8',dtype='uint8',mode='r').reshape(-1,96)
            assert len(x)==int(v['bits'])and (x[:,-1]<=1).all()
            files[k]=x
        data=np.concatenate([files[v['case']]for v in rec if v['scope']in train])
        for cap in ([30,45,51,95] if o==0 else [30,95]):
            params=dict(objective='binary',learning_rate=.105,num_leaves=16,min_data_in_leaf=220,max_depth=6,num_threads=2,
                        lambda_l2=18.,min_gain_to_split=1.6,verbosity=-1,seed=1501,force_col_wise=True,boost_from_average=False)
            visible=data[:,28]==0
            seed=lgb.Dataset(np.ascontiguousarray(data[visible,:cap],dtype=np.float32),label=data[visible,-1])
            model=lgb.train(params,seed,num_boost_round=48)
            model.save_model(str(area/f'p{o}_{cap}.model'))
            for name,t in cohorts.items():
                a=[]
                for v in rec:
                    if v['scope']not in t:continue
                    k=v['case'];x=files[k];iid=x[:,28]==0
                    y=x[:,-1].astype(np.float64)
                    prob=np.full(len(x),.5)
                    if iid.any():prob[iid]=model.predict(np.ascontiguousarray(x[iid,:cap],dtype=np.float32),num_threads=2)
                    # Nominal scores. A null prediction stays in bypass.
                    step=np.round(np.log2(prob/(1.-prob))*16).clip(-48,48)
                    q=expit(step*np.log(2)/16)
                    saved=1+np.log2(np.where(y,q,1-q))
                    a.append(dict(scope=name,case=k,order=o,width=cap,current=current[k],total=len(x),parent=int(iid.sum()),
                             changed=int(np.count_nonzero(step)),saved=saved.sum(),first=saved[x[:,3]==0].sum(),later=saved[x[:,3]!=0].sum(),
                             absolute=saved[x[:,19]>1].sum(),unit=saved[x[:,19]==1].sum(),improvement=100*saved.sum()/current[k]))
                points+=a
                z=dict(scope=name,order=o,width=cap)
                for key in ['current','total','parent','changed','saved','first','later','absolute','unit']:z[key]=sum(v[key] for v in a)
                z.update(pct=100*z['saved']/z['current'],positive=sum(v['saved']>0 for v in a),examples=len(a))
                allrows.append(z)
                print(o,cap,name,round(z['pct'],6),round(z['saved']),round(z['first']),z['positive'],z['examples'],flush=True)
            save(area/'phase_points.csv',points)
            save(area/'phase_totals.csv',allrows)
            subprocess.run(['sync','-f',area],check=True)
if __name__=='__main__':estimate()
