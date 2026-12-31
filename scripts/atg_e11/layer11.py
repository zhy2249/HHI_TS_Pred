from common11 import *
import numpy as np,math
root=R/'layer'
def gather():
    for sc in ['fit','main','history']:assert (R/'graph'/(sc+'.seal')).exists()
    for sc,k,n,p in sources():
        home=R/'graph/trace'/k
        proof=json.loads((home/'result.json').read_text())
        assert proof['src']==sha(p/'input.bin')
        for f in range(n):assert sha(home/(str(f)+'.states'))==proof['hashes'][f]
    if not(root/'inputs.json').exists():
        compile_cpp('layer11')
        subprocess.run([R/'layer11',R4/'quad',R],check=True)
        checks={}
        for i in range(20):
            wave=root/f'{i}.u16';n=wave.stat().st_size//256
            assert 482*n==(R4/'quad/fit'/f'{i}.u16').stat().st_size
            checks[wave.name]=sha(wave)
            for kind in ['fit','dev']:
                item=root/(kind+str(i)+'.extra')
                a=np.memmap(R/'visit'/kind/f'{i}.block','<u2',mode='r').reshape(-1,386)
                b=np.fromfile(item,'<u2').reshape(-1,85)
                assert np.array_equal(a[:,[0,1,384,336,352]],b[:,:5])
                checks[item.name]=sha(item)
        write(root/'inputs.json',json.dumps(checks,indent=1));sync()
def fit():
    os.environ['MPLCONFIGDIR']=str(R/'mpl')
    import lightgbm as lgb
    from scipy.special import expit,logit
    z=R/'teach';z.mkdir(exist_ok=True)
    drops={100,101,104,106,107,108,109,110,111,204,207,228,239,*range(112,128),*range(321,328)}
    idx=[i for i in range(464)if i not in drops]
    cases=(R/'visit/dev/cohort.txt').read_text().splitlines()
    bits={u['case']:int(u['bits'])for u in rows(R/'cases.csv')}
    stats=[]
    for g in [0,1,2,4,5,6,7,10,13,12,9,3,14,17,16,8,11,15,18,19]:
        test=z/f'{g}.tests';dest=z/f'{g}.f32';model=z/f'{g}.lgb';proof=z/f'{g}.seal'
        if proof.exists():
            t=json.loads(proof.read_text())
            if all(sha(p)==t[p.name] for p in (test,dest,model)):
                stats+=t['risk'];continue
        a=np.memmap(R4/f'quad/fit/{g}.u16','<u2',mode='r').reshape(-1,241)
        b=np.memmap(R4/f'trail/{g}.u16','<u2',mode='r').reshape(-1,96)
        c=np.memmap(root/f'{g}.u16','<u2',mode='r').reshape(-1,128)
        x=np.empty((len(a),len(idx)),dtype='f4')
        for j,f in enumerate(idx):x[:,j]=a[:,f]if f<240 else b[:,f-240]if f<336 else c[:,f-336]
        params=dict(objective='binary',num_threads=3,force_col_wise=True,deterministic=True,seed=1017,verbosity=-1,boost_from_average=False,
               num_leaves=26,max_depth=7,max_bin=96,learning_rate=.12,min_data_in_leaf=112,lambda_l2=14,min_gain_to_split=2.)
        init=logit((a[:,1]+.5)/512)
        u=lgb.train(params,lgb.Dataset(x,label=a[:,240].astype('i'),init_score=init),num_boost_round=80)
        v=expit(init+u.predict(x,raw_score=True,num_threads=3))
        assert np.all(np.isfinite(v));v.astype('f4').tofile(dest);u.save_model(str(model))
        del x
        gains=u.feature_importance('gain')
        selected={int(i)for i in np.argsort(-gains,kind='stable')[:88]if gains[i]>0}
        pool={}
        def read(node):
            if 'leaf_value'in node:return
            h=int(node['split_feature']);t=math.floor(node['threshold'])
            if h in selected and t<4096:pool[h,t]=pool.get((h,t),0)+float(node['split_gain'])
            read(node['left_child']);read(node['right_child'])
        for t in u.dump_model()['tree_info']:read(t['tree_structure'])
        cuts=[(idx[i],t)for i in sorted(selected)for _,t in sorted([(o,r)for (k,r),o in pool.items()if k==i],reverse=True)[:16]]
        write(test,''.join(f'{k} {l}\n'for k,l in cuts))
        a0=np.memmap(R/'visit/dev'/f'{g}.block','<u2',mode='r').reshape(-1,386)
        v0=np.fromfile(root/('dev'+str(g)+'.extra'),'<u2').reshape(-1,85)
        xx=np.ascontiguousarray(np.c_[a0[:,:384],v0[:,5:]][:,idx],dtype='f4')
        p=(a0[:,1]+.5)/512;q=expit(logit(p)+u.predict(xx,raw_score=True,num_threads=2));y=a0[:,384]
        lifts=np.log2(np.where(y,q/p,(1-q)/(1-p)))*(5 if g in (12,13)else 2 if g in(10,7,16) else 1)
        risk=[dict(group=g,case=name,savings=100*float(lifts[a0[:,385]==j].sum())/bits[name])for j,name in enumerate(cases)]
        print('teacher',g,len(a),'estimated %',round(stat.mean(r['savings']for r in risk),6),'graph',round(sum(gains[j]for j,h in enumerate(idx)if h>=384)/sum(gains),4),flush=True)
        write(proof,json.dumps(dict({p.name:sha(p)for p in [dest,test,model]},risk=risk)));sync();stats+=risk
        del u
    dump(root/'nominal.csv',stats);sync()
if __name__=='__main__':gather();fit()
