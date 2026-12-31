from common11 import *
import numpy as np,math
root=R/'layer';bag=R/'cues'
def gather():
    assert (R/'spectrum/main.seal').exists()
    if not(bag/'ready.json').exists():
        compile_cpp('cues11')
        subprocess.run([R/'cues11',R4/'quad',R],check=True)
        checks={}
        for g in (10,11,12,13,16):
            p=bag/f'{g}.u8'
            assert 482*p.stat().st_size==48*(R4/'quad/fit'/f'{g}.u16').stat().st_size
            checks[p.name]=sha(p)
        write(bag/'ready.json',json.dumps(checks));sync()
def fit():
    os.environ['MPLCONFIGDIR']=str(R/'mpl')
    import lightgbm as lgb
    from scipy.special import expit,logit
    z=R/'cues/model';z.mkdir(exist_ok=True)
    drops={100,101,104,106,107,108,109,110,111,204,207,228,239,*range(112,128),*range(321,328)}
    idx=[i for i in range(512)if i not in drops]
    cases=(R/'visit/dev/cohort.txt').read_text().splitlines()
    bits={u['case']:int(u['bits'])for u in rows(R/'cases.csv')}
    stats=[]
    for g in [10,12,13,16,11]:
        test=z/f'{g}.tests';dest=z/f'{g}.f32';model=z/f'{g}.lgb';proof=z/f'{g}.seal'
        if proof.exists():
            t=json.loads(proof.read_text())
            if all(sha(p)==t[p.name] for p in (test,dest,model)):
                stats+=t['risk'];continue
        a=np.memmap(R4/f'quad/fit/{g}.u16','<u2',mode='r').reshape(-1,241)
        b=np.memmap(R4/f'trail/{g}.u16','<u2',mode='r').reshape(-1,96)
        e=np.memmap(bag/f'{g}.u8','u1',mode='r').reshape(-1,48)
        c=np.memmap(root/f'{g}.u16','<u2',mode='r').reshape(-1,128)
        x=np.empty((len(a),len(idx)),dtype='f4')
        for j,f in enumerate(idx):x[:,j]=a[:,f]if f<240 else b[:,f-240]if f<336 else c[:,f-336] if f<464 else e[:,f-464]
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
        d0=np.fromfile(bag/f'dev{g}.extra','u1').reshape(-1,54)
        assert np.array_equal(d0[:,:6].view('<u2'),a0[:,[0,1,384]])
        xx=np.ascontiguousarray(np.c_[a0[:,:384],v0[:,5:],d0[:,6:]][:,idx],dtype='f4')
        p=(a0[:,1]+.5)/512;q=expit(logit(p)+u.predict(xx,raw_score=True,num_threads=2));y=a0[:,384]
        lifts=np.log2(np.where(y,q/p,(1-q)/(1-p)))*(5 if g in (12,13)else 2 if g in(10,7,16) else 1)
        risk=[dict(group=g,case=name,savings=100*float(lifts[a0[:,385]==j].sum())/bits[name])for j,name in enumerate(cases)]
        print('teacher',g,len(a),'estimated %',round(stat.mean(r['savings']for r in risk),6),'refinement',round(sum(gains[j]for j,h in enumerate(idx)if h>=464)/sum(gains),4),flush=True)
        write(proof,json.dumps(dict({p.name:sha(p)for p in [dest,test,model]},risk=risk)));sync();stats+=risk
        del u
    dump(bag/'nominal.csv',stats);sync()
if __name__=='__main__':gather();fit()


