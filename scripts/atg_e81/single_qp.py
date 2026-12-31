"""Four-point curves with only the indicated test point replaced."""
from ledger import dump,sequence_result,BD,cat
from pathlib import Path
import csv,sys,itertools
out=Path(sys.argv[1])
values=list(csv.DictReader((out/'native_points.csv').open()))
rows=[]
for title,start in cat['sets']['native']['positions'].items():
    d={(r['method'],int(r['qp'])):r for r in values if r['title']==title}
    for a,b in itertools.combinations(cat['modes'][:4],2):
        for q in cat['qp']:
            curve=[]
            for k in cat['qp']:
                r=dict(qp=k,status='measured',anchor_record_status='pass')
                for u,v in [('anchor',a),('test',b if k==q else a)]:
                    for m in ['rate_kbps','psnr_y_db','psnr_u_db','psnr_v_db']:r[u+'_'+m]=float(d[v,k][m])
                curve.append(r)
            z=sequence_result(curve)
            assert z['status']=='complete'
            rows.append(dict(title=title,start=start,reference=a,method=b,replaced_qp=q,frames=3,**{m:z[m] for m in BD}))
dump(out/'native_qp.csv',rows)
