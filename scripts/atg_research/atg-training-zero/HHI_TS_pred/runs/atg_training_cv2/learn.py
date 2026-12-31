from folds import *
import resource
hist={(int(z['group']),z['key']):z for z in csvread(Z1/'traces.csv')}
def get(args):
 d,g,key=args;z=data[key];collector=traceprogram(g)
 rel=f'traces/{g}/{key}.cmt';path=d/rel;path.parent.mkdir(exist_ok=True,parents=True)
 info=hist.get((g,key))
 a=locked()
 assert digest(collector)==a['collectors'][g-1]
 _,md=old.checks(z)
 if info:
    assert info['app']==digest(collector) and info['input']==z['digest']and int(info['subs'])==z['n']
    with zipfile.ZipFile(Z1/'training-traces.zip') as q, q.open(rel)as src,path.open('xb')as out:shutil.copyfileobj(src,out,2**20)
    assert digest(path)==info['hash']
    src='Z1-cache'
    bins,hits,fb=map(int,[info['bins'],info['active'],info['feedback']])
 else:
    p=subprocess.run([collector,'-b',z['file'],'-o',path],cwd=d,env=old.env(),capture_output=True)
    s=(p.stdout+p.stderr).decode(errors='replace')
    synced(F/f'collect/{g}/{key}.log',s)
    assert p.returncode==0 and re.findall(r'\[MD5:([0-9a-f,]+),\(OK\)\]',s)==md,(key,s[-360:])
    a,b,bins,hits,fb=map(int,re.search(r'CabacModelCollect group=(\d+) substreams=(\d+) bins=(\d+) scored=(\d+) feedback=(\d+)',s).groups())
    assert a==g and b==z['n'] and hits>0
    src='Current'
 out=dict(case=key,group=g,member=z['fold'],frames=z['n'],collector=digest(collector),source=src,hash=digest(path),bins=bins,active=hits,feedback=fb)
 p=F/f'collect/{g}/{key}.json'
 if p.is_file():assert load(p)==out
 else:save(p,out)
 return out
def fit(d,g,f):
 p=model(g,f);p.mkdir(exist_ok=True,parents=True)
 dst=p/'E10ModelWeights.inl'
 rel=f'manifests/{f}/train{g}.tsv'
 m=F/rel
 synced(d/rel,m.read_bytes())
 assert {P(line.split('\t')[3]).stem for line in m.read_text().splitlines()}==set(part(f))
 label=p/'done.json'
 args=[tool,*locked()['recipe'],'--group',str(g),'--manifest',rel,'--out',dst]
 if label.exists():
    a=load(label)
    assert a['weights']==sha(dst)and a['lock']==sha(F/'lock.json')and a['data']==sha(m)
    return a
 print(time.ctime(),'start fit',g,f,flush=True)
 start=time.monotonic()
 with (p/'training.log').open('wb')as fp:
    proc=subprocess.Popen(args,cwd=d,env=old.env(),stdout=fp,stderr=fp)
    _,code,t=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(code)
 s=(p/'training.log').read_text()
 assert proc.returncode==0,(g,f,s[-700:])
 assert 'seed_rows=verified'not in s and 'split=test'not in s and s.count('seed_rows=ignored-zero')==48
 x=subprocess.check_output([tool,'inspect','--initial',dst],text=True)
 line=re.findall('group=(.) tables=(\\d+) identity=0x(\\w+) weights=(\\w+)',x)
 assert len(line)==3 and line[g-1][2]==f'C71{g}'
 ticks=re.findall(r'stage=(\w+) accepted=(\d)',s)
 assert len(ticks)==2
 zero,hit=map(int,re.search(r'zero_checked=(\d+) hits=(\d+)',s).groups())
 assert zero==sum(load(F/f'collect/{g}/{k}.json')['active'] for k in part(f))
 record=dict(fit=f,test=opposite[f],group=g,algorithm=tags[g],tables=int(line[g-1][1]),identity=line[g-1][2],tag=line[g-1][3],nstreams=len(part(f)),frames=sum(data[k]['n']for k in part(f)),active=zero,hits=hit,rounding=ticks[0][1],integer=ticks[1][1],weights=sha(dst),lock=sha(F/'lock.json'),data=sha(m),cpu=t.ru_utime+t.ru_stime,rss_kib=t.ru_maxrss,elapsed=time.monotonic()-start)
 save(label,record)
 print(time.ctime(),'FROZEN',g,f,record['tag'],round(record['cpu'],1),record['rss_kib'],flush=True)
 return record
def train_group(g):
 with tempfile.TemporaryDirectory(prefix=f'traces{g}_',dir=F)as td:
    d=P(td)
    with cf.ThreadPoolExecutor(4)as pool: traces=list(pool.map(get,[(d,g,k)for k in data]))
    print(time.ctime(),'ready',g,Counter(x['source']for x in traces),flush=True)
    with cf.ThreadPoolExecutor(2)as pool: fits=list(pool.map(lambda f:fit(d,g,f),groups))
    return traces,fits
def main():
 locked()
 fits=[];caps=[]
 with cf.ThreadPoolExecutor(2)as pool:
    for traces,models in pool.map(train_group,(3,2,1)):
        fits.extend(models);caps.extend(traces)
 assert len({a['tag']for a in fits})==6
 write(F/'fits.csv',sorted(fits,key=lambda a:(a['group'],a['fit'])))
 write(F/'traces.csv',sorted(caps,key=lambda a:(a['group'],a['case'])))
 save(F/'frozen.json',dict(lock=sha(F/'lock.json'),data=sha(F/'traces.csv'),models=sha(F/'fits.csv'),stamps={a['fit']+str(a['group']):a['tag']for a in fits}))
if __name__=='__main__':main()
