"""Generate small audit tables; no raw streams, source videos or checkpoints are written to the report tree."""
from pathlib import Path
import collections,csv,json,sys,statistics,subprocess
from time85 import save,sha
from remux import count
from totals import scores
from rates import curve
from ledger import BD
from audit85 import names
def read(p):
 with p.open()as f:return list(csv.DictReader(f))
def extract(r,out):
 root=Path(__file__).resolve().parents[2]
 meter=read(out/'events.csv')
 micro=read(out/'micro.csv')
 base={x['case']:x for x in read(out/'parity.csv')}
 checksum={5:'hash_f',7:'hash_b',8:'hash_h'}
 for v in micro:
    m=int(v['mode'])
    if m in checksum:assert base[v['case']][checksum[m]]==v['row_hash']
 diag=[]
 for phase in ('main','hold','history'):
    for label in ['all',*sorted({v['name']for v in micro})]:
        rows=[v for v in micro if (label=='all'or v['name']==label)and v['cohort']==phase]
        def group(mode):
            z=[v for v in rows if int(v['mode'])==mode]
            assert z
            return z
        def amount(q,col):return sum(int(w[col])for w in group(q))
        def average(q):return amount(q,'tick_sum')/amount(q,'samples')
        def quartile(q):
            a=sorted((int(v['median']),int(v['samples'])) for v in group(q))
            n=amount(q,'samples')
            total=0
            for t,num in a:
                total+=num
                if total*2>=n:return t
        assert len({amount(q,'samples')for q in [0,1,5,7,8]})==1
        d={'scope':phase,'syntax':label,'regular':amount(0,'n'),'samples':amount(0,'samples')}
        for m,k in [(0,'clock'),(1,'E41'),(5,'F2'),(7,'B'),(8,'H')]:
            d[k+'_mean']=average(m);d[k+'_q50']=quartile(m)
        diag.append(d)
 save(out/'kernel.csv',diag)
 cases=[]
 for s in ['smoke','ra']:
    z=read(r/('ref-'+s)/'streams.csv')+read(r/('cp-'+s)/'streams.csv')+read(r/('p9-'+s)/'streams.csv')
    bits={int(x['mode']):int(x['bits']) for x in z}
    for x in z:
       k=int(x['mode'])
       cases.append(dict(scope=s,case=x['case'],mode=k,model=names[k]if k!=9 else 'E85-S',bits=x['bits'],file_bits=x['total'],
          vs_Current_pct=100*(bits[k]/bits[0]-1),vs_E82_pct=100*(bits[k]/bits[3]-1),vs_F_pct=100*(bits[k]/bits[5]-1),
          hash=x['sha256'],origin='native' if k!=9 else 'replay'))
 save(out/'other.csv',cases)
 pilot=[];terms=[]
 for tag,sub in [('A','init'),('B','b'),('C','c')]:
    for kind in ['means','curves','points','qp']:
        folder=r/('rd-'+('init'if tag=='A'else tag))
        p=folder/('main_'+kind+'.csv')
        assert p.is_file()
        save(out/'stages'/(tag+'-'+kind+'.csv'),read(p))
 for z in ['price1','price2','cube-stability','cube-main','cube-complex','cost4-stability','cost4-main','cost4-complex',
           'step5-stability','step5-main','step5-complex','checkC-stability','checkC-main','checkC-complex',
           'init-main','init-complex','b-main','b-complex','c-main','c-complex']:
    d=scores(r/z)
    for m,x in d.items():
        assert len(x)==len(d['current'])
        pilot.append(dict(phase=z,model=m,points=len(x),bits=sum(x.values()),gain_vs_E82_bits=sum(d['e82'].values())-sum(x.values()),
           gain_vs_F_bits=sum(d['f'].values())-sum(x.values()),unweighted_change_vs_F_pct=statistics.mean((x[k]/w-1)*100 for k,w in d['f'].items())))
 save(out/'stages/screen.csv',pilot)
 for z in ['main','hold','history','transfer','stability']:
    d=scores(r/('sparse-'+z))
    for k in d['E85-H']:
        before=d['E85-H'][k];changes=[before-d[f'probe{n}'][k] for n in [1,2,4,8,15]]
        terms.append(dict(scope=z,case=k,baseline_H=before,tools=changes[0],merge_index=changes[1],short_sig=changes[2],short_level=changes[3],all_four=changes[4]))
 save(out/'sparse_diagnosis.csv',terms)
 extra=[]
 for sc in ['main','hold','history','transfer','extra','ra','smoke']:
    log={v['case']:v for v in read(r/('cp-'+sc)/'streams.csv')if v['model']=='E85-H'}
    for v in read(r/('p9-'+sc)/'streams.csv'):
        a=log[v['case']];assert int(v['md5'])==int(v['n']) and int(v['mode'])==9
        extra.append(dict(scope=sc,case=v['case'],frames=v['n'],H_bits=a['bits'],S_bits=v['bits'],saving=int(a['bits'])-int(v['bits']),hashes=v['md5'],input_sha=v['sha256']))
 save(out/'supplement_checks.csv',extra)
 trial=r/'s-native/lowdelay_RaceHorsesC_s224_f3_q37/v9'
 z=json.loads((trial/'run.json').read_text())
 assert z['stream']==sha(trial/'stream.bin')==sha(r/'s-streams'/trial.parent.name/'v9.bin')
 assert z['rec']==sha(trial/'rec.yuv')==sha(trial/'verify.yuv')==sha(r/'native'/trial.parent.name/'v7/rec.yuv')
 save(out/'supplement_native.csv',[dict(case=trial.parent.name,frames=3,sha256=z['stream'],rec=z['rec'],encoder=z['job']['encoder'],decoder=z['job']['decoder'])])
 inputs=[]
 for path in [r/'streams',r/'s-streams']:
    for i in json.loads((path/'cases.json').read_text()):
        for k,v in i.items():
            if not k.isdigit():continue
            f=path/i['case']/('v'+k+'.bin')
            assert v==sha(f)
            inputs.append(dict(archive=path.name,case=i['case'],frames=i['frames'],scope=i['scope'],mode=int(k),bits=count(f.read_bytes()),file_bytes=f.stat().st_size,sha256=v))
 save(out/'inputs.csv',inputs)
 print('program and table verification',len(diag),'kernel rows',len(pilot),'screening records',len(extra),'supplement points',len(inputs),'inputs')
if __name__=='__main__':extract(Path(sys.argv[1]),Path(sys.argv[2]))
