from dev import *
def lock():
 summary=dev(False)
 write(R/'development.csv',summary)
 settings={}
 for m in (1,2,3):
    ranks={v:min(i['mean']for i in summary if i['group']==m and i['design']==v) for v in variants}
    assert all(sum(i['group']==m and i['design']==v for i in summary)==2 for v in variants)
    best=max(ranks,key=ranks.get)
    settings[m]=best;print(m,best,variants[best],ranks,flush=True)
 assert all(v=='upper'for v in settings.values())
 save(R/'decision.json',dict(settings=settings,solver=variants['upper'],plan=sha('plan.csv'),development=sha('development.csv'),scope=sha('scope.txt'),timestamp=time.time()))
def stamp(m,f):
 text=subprocess.check_output([train,'inspect','--initial',f],text=True)
 z=re.findall('group=(\\d+) tables=\\d+ identity=0x([\\dA-F]+) weights=([\\dA-F]+)',text)
 assert len(z)==3
 assert all(id==['A301','5D01','B501'][int(g)-1]if int(g)!=m else id=='C71'+g for g,id,_ in z)
 return dict(sha256=sha(f),path=str(f.relative_to(R)),identity=z[m-1][1],tag=z[m-1][2])
def close():
 d=load(R/'decision.json');assert sha('development.csv')==d['development']
 out={}
 for m in (1,2,3):
    for label in ('A','B','AB','Z'):
        name=f'{label}-{m}';path=R/f'zero{m}.inl'if label=='Z'else R/'solve'/d['settings'][str(m)]/(label+str(m))/'weights.inl'
        out[name]=stamp(m,path)
        if label!='Z':assert load(path.with_name('done.json'))['model']==sha(path)
 assert len(set(i['tag']for i in out.values()))==12
 save(R/'freeze.json',out)
if __name__=='__main__':
 if sys.argv[1]=='lock':lock()
 else:close()
