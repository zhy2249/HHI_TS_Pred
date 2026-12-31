"""Natural cue ablation. Keep the CP3 fields and texture observations, exclude parser labels and private motion details."""
from ground import *
def selected(g):
    stable=list(range(12))+list(range(13,74))+list(range(75,106))
    if g==10:stable+=list(range(106,112))
    stable.extend([148,152,153,154,155])
    # Centre, spread, directional and reference-pair agreement: no post-split access.
    stable+=list(range(235,260))
    stable+=list(range(478,482))
    return sorted(stable)
def fit_small(g,dst):
    name=names[g];model=dst/(name+'.txt');report=dst/(name+'.csv')
    if model.is_file()and report.is_file()and model.stat().st_size>0 and report.stat().st_size>0:
        old=lgb.Booster(model_file=str(model));assert len(rows(report))>0 and old.num_trees()
        print('reusing',name,flush=True);return
    cols=selected(g)
    X,y,P,_,_=design(['fit','transfer'],g,1250000)
    Y=np.ascontiguousarray(X[:,cols]);del X
    opts=dict(objective='binary',learning_rate=.115,num_leaves=29,max_depth=7,max_bin=95,num_threads=3,
       verbosity=-1,seed=917,feature_fraction=.85,force_col_wise=True,min_data_in_leaf=140,lambda_l2=10.,min_gain_to_split=3.3,boost_from_average=False)
    tr=lgb.Dataset(Y,label=y,init_score=P,params=opts);tr.construct()
    del Y,y,P
    m=lgb.train(opts,tr,num_boost_round=88)
    del tr
    m.save_model(str(model))
    X,y,P,ix,fr=design(['stability','main'],g)
    X=np.ascontiguousarray(X[:,cols])
    summary=[];pred=np.zeros(len(y))
    for j in range(0,88,22):
        if j<m.num_trees():pred+=m.predict(X,start_iteration=j,num_iteration=22,raw_score=True,num_threads=3)
        gain=gains(y,P,pred)
        for i in np.unique(ix):
            z=ix==i
            summary.append(dict(group=name,scope=items[i]['scope'],case=items[i]['key'],n=z.sum(),stage=j+22,saved=gain[z].sum(),first=gain[z&(fr==0)].sum()))
    save(report,summary)
    for f in [model,report]:
        with f.open('rb')as fp:os.fsync(fp.fileno())
    print(time.asctime(),name,m.num_trees(),[round(sum(z['saved']for z in summary if z['scope']==k and z['stage']==88))for k in ('stability','main')],flush=True)
if __name__=='__main__':
    dst=r/'simple';dst.mkdir(exist_ok=True)
    for g in [0,1,2,3,4,9,10,13,12,6,16,7,11,14,15,17,5,19,18,8]:fit_small(g,dst)
    s=(t/'export_geo.py').read_text().replace('from learn import *','from restricted import *').replace('    for k in names:', '    for k in names:\n        cols=selected(names.index(k))').replace("v['split_feature'],l,q","cols[v['split_feature']],l,q")
    (t/'export_small.py').write_text(s)
    subprocess.run([sys.executable,t/'export_small.py','simple'],check=True)
