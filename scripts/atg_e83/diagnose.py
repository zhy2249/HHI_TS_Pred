"""Derive repair checks and a compact catalog of all frozen roles and controls."""
from pathlib import Path
import sys,json,csv,collections,hashlib,statistics
from rd import dump
t=Path(__file__).resolve().parent
r,out=map(Path,sys.argv[1:3])
def fingerprint(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ab=[]
for tag in ['eval','eval2','eval3','eval4','phase','select','finaldev']:
 rows=list(csv.DictReader((r/tag/'frames.csv').open()))
 for case in dict.fromkeys(v['case']for v in rows):
    a=collections.defaultdict(collections.Counter)
    for z in rows:
        if z['case']==case:
            for k in ['bits','integer','nll']: a[z['model']][k]+=float(z[k])
    for name,x in a.items():
        ab.append(dict(stage=tag,case=case,model=name,nominal=a['selected']['nll']-x['nll'],
            integer=a['selected']['integer']-x['integer'],rbsp=int(a['selected']['bits']-x['bits'])))
dump(out/'development.csv',ab)
prior=['v1','j1','off/bin','portable/HHI/bin/release']
a=dict(source_base='ac367360b7e0d4e78f8ba06625948c9a34ff9e6a',frozen=fingerprint(r/'frozen.json'),
       catalog=json.loads((r/'frozen.json').read_text()),source=fingerprint(r/'portable/HHI/E83-SHA256SUMS'),
       inputs=fingerprint(r/'streams/cases.json'),cfg={k:fingerprint(Path('cfg')/('encoder_'+k+'_nx2High.cfg')) for k in ['lowdelay','randomaccess']},
       methods={'0':'Current','1':'E4.1','3':'E8.2','5':'E8.3-F','6':'E8.3-L'},
       archives=['RaceHorsesC s32 f32','FourPeople s96 f32'],other=['BQMall s400 f3 RA QP37','BasketballPass s96 f2 LB QP37'],
       programs={f:{p.name:fingerprint(p) for p in (r/f).glob('*App')} for f in prior},
       static_models={p.name:fingerprint(p) for p in Path('source/Lib/CommonLib').glob('Atg83*')},
       parity=(r/'parity.log').read_text().strip(),
       negative_controls=[x for x in (r/'control.log').read_text().splitlines() if not x.startswith(('Wed','Thu','Fri','Mon','Tue','Sat','Sun'))])
(out/'catalog.json').write_text(json.dumps(a,indent=2)+'\n')
early=[]
for tag in ['pilot','precost','fuse-test']:
 vals=list(csv.DictReader((r/tag/'time.csv').open()))
 for k in dict.fromkeys(v['method'] for v in vals):
    total=sum(statistics.median(float(v['cpu_s']) for v in vals if v['case']==p and v['method']==k) for p in set(z['case'] for z in vals))
    if k=='Current':current=total
    early.append(dict(scope='concurrent-load exploratory only',stage=tag,method=k,median_sum_s=round(total,6),pct=100*total/current))
dump(out/'diagnostic_only.csv',early)
