from verifyrows import *
import csv
def writecsv(p,v):
 with p.open('w')as f:
    w=csv.DictWriter(f,v[0].keys(),lineterminator='\n');w.writeheader();w.writerows(v);f.flush();os.fsync(f.fileno())
def do(i):
 trainer=H/'bin/release/CabacModelTraining'
 others={'LB_BQMall':next(P(x.split()[-1])for x in (A/'files.txt').read_text().splitlines()if x.split()[1]=='LB_BQMall_s64_f32_q37')/'input.bin','RA_Johnny':X/'anchors/RA_Johnny_s64_n33_q37/stream.bin'}
 lab=R/'examples'/f'g{i}';updated=R/'verify_tapes'/f'g{i}';updated.mkdir(exist_ok=True,parents=True)
 teams=dict(**source,**others);lines=[]
 lengths=[8,33,9,41,32,33]
 for (tag,p),n in zip(teams.items(),lengths):
    split='train'if tag.endswith('HIGH')else'valid'if tag.endswith('crop')else'test'
    for tuned,wd in [(False,lab),(True,updated)]:
        exe=program(i,tuned)/'CabacModelCollect';target=wd/(tag+'.cmt')
        if not target.exists():run(R,[exe,'-b',p,'-o',target],wd/(tag+'.log'))
        assert (wd/(tag+'.log')).read_text().count('(OK)')==n
    lines.append(f'{split}\t{tag}\t1\t{tag}.cmt\n')
 synced(lab/'manifest.tsv',''.join(lines))
 synced(updated/'manifest.tsv',''.join(lines))
 def call(mode,wd,extra,log):
    p=subprocess.run([trainer,mode,'--group',str(i),'--manifest',wd/'manifest.tsv',*extra],check=True,text=True,capture_output=True)
    synced(R/log,p.stdout);return p.stdout
 a=call('evaluate',lab,[],f'original{i}.txt')
 initial=['--initial',R/'fitted'/f'g{i}.inl']
 b=call('evaluate',lab,initial,f'trained{i}.txt')
 c=call('evaluate',updated,initial,f'replayed{i}.txt')
 assert fields(b)==fields(c)and len(fields(c))==6
 tgt=R/f'fitted/repeat{i}.inl'
 if not tgt.exists():
    f=call('fit',lab,['--out',tgt],f'fit-final{i}.txt')
    assert 'split=test'not in f
 assert sha(tgt)==sha(initial[1])
 rows=[]
 for (k,p),n,ln in zip(teams.items(),lengths,lines):
    x,y=fields(a)[k],fields(b)[k]
    rows.append(dict(group=i,split=ln.split()[0],label=k,frames=n,stream=sha(p),bins=x['bins'],active=x['scored'],feedback=x['feedback'],current=x['current_bytes'],seed=x['model_bytes'],tuned=y['model_bytes'],change_pct=100*(int(y['model_bytes'])/int(x['model_bytes'])-1),seed_rows=x['rows'],tuned_rows=y['rows'],recompiled_rows=fields(c)[k]['rows']))
 print(i,len(rows),'checks ok',flush=True)
 return rows
if __name__=='__main__':
 out=[]
 for i in (2,1,3):out+=do(i)
 writecsv(R/'raw.csv',out)
