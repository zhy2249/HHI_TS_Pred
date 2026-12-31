from recert import *
def verify(spec):
 name,g=spec
 control=R/f'zero{g}.inl'if name=='Z'else R/'chains'/name/'E10ModelWeights.inl'
 args=['evaluate','--group',str(g),'--manifest',R/f'held{g}.tsv']
 if name!='seed':args.extend(['--initial',control])
 s=call(*args)
 pool=[]
 for k,subs,nbin,scored,fb,orig,mb,hashrow in re.findall(r'sample=(\S+) split=test streams=(\d+) bins=(\d+) scored=(\d+) feedback=(\d+) current_bytes=(\d+) model_bytes=(\d+) rows=([A-F0-9]+) seed_rows=verified',s):
    d=load(R/f'streams/{name}-{g}'/k/'pass.json')
    assert int(subs)==d['frames'] and int(mb)==d['raw_payload'],(name,g,k,mb,d['raw_payload'])
    pool.append(dict(arm=name,group=g,case=k,subs=subs,bins=nbin,active=scored,feedback=fb,raw_current_B=orig,raw_replay_B=mb,raw_writer_B=d['raw_payload'],rows=hashrow))
 assert len(pool)==16
 print(name,g,'OK x16',flush=True)
 return pool
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as pool:rows=list(pool.map(verify,[(a,g)for a in ['seed','Z','A','B','AB']for g in (1,2,3)]))
 write(R/'paths.csv',[r for group in rows for r in group])
