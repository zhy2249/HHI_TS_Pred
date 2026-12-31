from portable import *
from summarize import data_files
def collect_docs():
 base=U.parent
 res=V/'bundle'
 d=populate(True)
 assert d==res
 for f in data_files():
    p=V/(f+'.csv');synced(res/'data'/p.name,p.read_bytes())
 for f in ('TQ5.md',):
    synced(res/f,(U/'docs/external_inputs'/f).read_bytes())
 synced(res/'README.md',(V/'usage.md').read_bytes())
 synced(res/'report.pdf',(base/'TQ5.pdf').read_bytes())
 for f in sorted(paper.glob('[0-9]*.md')):synced(res/'chapters'/f.name,f.read_bytes())
 synced(res/'data/DATA.md',(db/'README.md').read_text().replace('../../atg_tq5/README.md','../report.pdf'))
 manifest(res)
 fit=base/'TQ5-materials.zip'
 with zipfile.ZipFile(fit,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    for p in sorted(res.rglob('*')):
        if p.is_file():
            assert p.suffix in ['.csv','.md','.json','.py','.pdf','.patch']or p.name=='SHA256SUMS',p
            if p.suffix!='.pdf':assert '/home/'not in p.read_text()
            z.write(p,'TQ5/'+str(p.relative_to(res)))
 with tempfile.TemporaryDirectory(dir=V)as path:
    temp=P(path)/'TQ5'
    with zipfile.ZipFile(fit)as z:
        assert z.testzip()is None
        z.extractall(path)
    subprocess.run([sys.executable,temp/'verify.py'],cwd=temp,check=True)
    for g,label in [(3,'loop'),(5,'no_mark')]:
        k='lowdelay_RaceHorsesC_s160_f3_q37'
        subprocess.run([sys.executable,temp/'reproduce.py','--mode',str(g),'--hhi',root(3,g),'--sequence','RaceHorsesC','--input',case(k)['src'],'--qp','37','--output',P(path)/label,'--decode-only','--stream',V/label/k/'loop.bin'],cwd=temp,check=True)
 print('bundle',sha(fit))
if __name__=='__main__':collect_docs()
