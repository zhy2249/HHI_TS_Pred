from common import *
def seal():
    h={j:sha(R/j) for j in ['schema.h','engine.h','maps.h','potential.cpp','extract.cpp','replay.cpp','writer.inc','read.inc']+[f'envelope/{g}_10.tq' for g in range(7)]}
    splits={t:[k for k,c in cat.items() if c['scope']in keys] for t,keys in [('training',['fit','transfer']),('development',['main']),('time',['hold','extra']),('CE32',['history','dev32','unseen32'])]}
    for k in splits['training']:
        for j in splits['development']+splits['time']+splits['CE32']:
            a,b=cat[k],cat[j];assert a['title']!=b['title'] or int(a['start'])+int(a['frames'])<=int(b['start']) or int(b['start'])+int(b['frames'])<=int(a['start'])
    assert len(splits['CE32'])==28 and len(splits['training'])==21
    f=R/'frozen.json'
    s=json.dumps(dict(version='TQ2-E32',direct='127',residual='124',spectral='120',spatial='3',mask_ids='0xD200 + mask',trained_epochs=10,hash=h,scope=splits),indent=2)
    if f.exists():assert f.read_text()==s
    else:f.write_text(s)
    print(sha(f))
if __name__=='__main__':seal()
