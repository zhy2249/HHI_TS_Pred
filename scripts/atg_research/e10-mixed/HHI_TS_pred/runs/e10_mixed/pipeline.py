from dev import *
def stats():
 print(time.strftime('%F %T'),'uptime',int(float(P('/proc/uptime').read_text().split()[0])))
 print('anchors',[(q.name[-2:],(q/'encode.log').read_text().count('POC '))for q in sorted((R/'anchors').glob('RA_Johnny_s64*'))])
 print('prod', [f.name for f in R.glob('prod?')if (f/'pass.json').exists()])
 print('matches',dict(Counter(x.parents[1].name for x in (R/'verify').glob('*/*/complete.json'))))
 for log in ('prod.log','native-test.log','test-old.log','holdout.log','full3.log','full1.log','verified.log','clock.log'):
    p=R/log
    if not p.exists():continue
    x=p.read_text(errors='replace').replace('\0','').strip().splitlines()
    print(log,x[-1][:123]if x else 'running')
 for d in ['fullLB','fullRA']:
    for q in (R/'pilot'/d).glob('*/encode.log'):print(d,q.parent.name,q.read_text(errors='ignore').count('POC '))
if __name__=='__main__':stats()
