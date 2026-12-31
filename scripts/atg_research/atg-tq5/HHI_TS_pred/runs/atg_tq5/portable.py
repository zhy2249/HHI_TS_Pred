from ledger5 import *
import tempfile, shutil
def populate(ready=False):
 root=V/('bundle'if ready else'draft')
 standard='local inputs short_checks budget anchor native signals positions separate release published checked changes programs clock cost cost_summary support bins coarse perline pooled dual conditional density mark project_display project_entry screen_entry screen_final bank policy pixel closed closed_frames short_signals frames32'.split()
 if ready:standard+='ablation_signals ablation_frames control extra_clock extra_cost time_summary'.split()
 for name in ['','short_','F4_']+(['ablation_']if ready else[]):
    standard.extend(name+q for q in ('curves','qps','points'))
    if name!='F4_':standard.append(name+'results')
 standard.extend(['summary','catalog','paired_points','paired_curves','qp_diagnostic','qp_average'])
 frames=[i for k in keys for i in csvread(V/f'long/{k}/frames.csv')]
 write(V/'frames32.csv',frames)
 for name in standard:
    f=V/(name+'.csv')
    assert '/home/' not in f.read_text() and '\r'not in f.read_text()
    synced(root/'data'/f.name,f.read_bytes())
 for name in ('versions.json','example.json','rules.md','feedback.md','ablation.md','design.md'):
    synced(root/'data'/name,(V/name).read_bytes())
 for name in ('reproduce.py','verify.py','TQ5.patch'):
    synced(root/name,(V/name).read_bytes())
 for name in ['fallback/ok.json','certify/1/cert.json','certify/4/cert.json']:
    synced(root/'data'/name.replace('/','_'),(V/name).read_bytes())
 return root
def manifest(root):
 synced(root/'SHA256SUMS',''.join(sha(p)+'  '+p.relative_to(root).as_posix()+'\n'for p in sorted(root.rglob('*')) if p.is_file()and p.name!='SHA256SUMS'))
if __name__=='__main__':
 root=populate();manifest(root)
 subprocess.run([sys.executable,root/'verify.py'],check=True)
