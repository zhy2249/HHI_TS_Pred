from folds import *
@lru_cache(None)
def audit():
 check=locked();lock=load(F/'frozen.json')
 assert lock['lock']==sha(F/'lock.json')and lock['data']==sha(F/'traces.csv')and lock['models']==sha(F/'fits.csv')
 tracemap=csvread(F/'traces.csv')
 fitmap=csvread(F/'fits.csv')
 assert len({(r['case'],r['group'])for r in tracemap})==len(tracemap)==144
 assert len({r['tag']for r in fitmap})==len(fitmap)==6
 for g in [1,2,3]:
    seen=set()
    for f in groups:
        r=next(r for r in fitmap if r['fit']==f and int(r['group'])==g)
        assert r['test']==opposite[f]
        target=model(g,f)/'E10ModelWeights.inl'
        assert sha(target)==r['weights']and lock['stamps'][f+str(g)]==r['tag']
        for mode,sample in [('train',f),('test',opposite[f])]:
            path=F/f'manifests/{f}/{mode}{g}.tsv'
            if mode=='train':assert r['data']==sha(path)
            keys={P(s.split('\t')[-1]).stem for s in path.read_text().splitlines()if s.startswith(mode+'\t')}
            assert keys==set(part(sample)) and {data[k]['title']for k in keys}==set(groups[sample])
            if mode=='test':
                assert not seen.intersection(keys)
                seen.update(keys)
    assert seen==set(data)
 return True
def combined(f):
 audit()
 blocks=lambda s:re.findall(r'#if defined\(CM_TRAINER\).*?#endif',s,re.S)
 s=orig.read_text();fixed=blocks(s)
 assert len(fixed)==3
 for i in range(3):
    src=(model(i+1,f)/'E10ModelWeights.inl').read_text();chosen=blocks(src)
    assert len(chosen)==3 and all(chosen[j]==fixed[j]for j in range(3)if j!=i)
    s=s.replace(fixed[i],chosen[i])
 full=F/'models'/f/'E10ModelWeights.inl';synced(full,s)
 result=subprocess.check_output([tool,'inspect','--initial',full],text=True)
 for g in tags:assert load(model(g,f)/'done.json')['tag'] in result
 synced(full.with_name('inspect.log'),result)
 return full
def build(pair):
 g,f=pair;check=locked();base=Z1/f'compile{g}';c=base/'source/Lib/CommonLib';m=model(g,f)
 d=m/'bin';d.mkdir(exist_ok=True,parents=True)
 full=F/'models'/f/'E10ModelWeights.inl'
 assert sha(c/'E10Models.inl')==check['structure']and sha(c/'E10ModelWeights.inl')==check['source']
 assert f'#define JVET_BJUT_ATG_E10 {g}' in (c/'TypeDef.h').read_text()
 files=['E10Models.inl','Contexts.cpp']
 for name in files:
    assert sha(c/name)==sha(Z1/'clean/HHI/source/Lib/CommonLib'/name)
    synced(d/name,(c/name).read_bytes())
 synced(d/'E10ModelWeights.inl',full.read_bytes())
 out=Z1/'probes'/str(g)
 obj=d/'model.o'
 codec.compile_src(base,d/'Contexts.cpp','CommonLib',obj)
 codec.link(base,'DecoderApp',[obj],d/'DecoderApp')
 codec.link(base,'EncoderApp',[obj],d/'EncoderApp')
 codec.link(base,'DecoderApp',[out/'mirror.o',out/'activate.o',obj],d/'Mirror')
 mdata=load(m/'done.json')
 r=dict(group=g,fit=f,identity=mdata['identity'],tag=mdata['tag'],weights=sha(full),structure=sha(c/'E10Models.inl'),encoder=sha(d/'EncoderApp'),decoder=sha(d/'DecoderApp'),mirror=sha(d/'Mirror'))
 save(d/'built.json',r)
 print('compiled',g,f,r['tag'],flush=True)
 return r
if __name__=='__main__':
 for f in groups:combined(f)
 with cf.ThreadPoolExecutor(3)as pool:rows=list(pool.map(build,[(g,f)for g in tags for f in groups]))
 write(F/'builds.csv',rows)
