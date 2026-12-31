from report_data import *
import tempfile,zipfile,shutil
def archive():
 d=F8/'portable';t=here.parents[2]/'SIR-A-materials.zip'
 for doc in D.glob('[0-9]*.md'):shutil.copy(doc,d/'report')
 for n in 'catalog roster reuse compact partitions early early_counts early_hist bin_cost bin_sum entropy joint choice scores actions ablation pricing pricing_short unit_price byframe cascades'.split():shutil.copy(F8/(n+'.csv'),d/'data')
 shutil.copy('example.json',d/'data')
 files=sorted(f for f in d.glob('**/*')if f.is_file()and f.name!='SHA256SUMS')
 for f in files:assert not any(x in f.read_text()for x in ['/home/zhy/','/mnt/','/tmp/']),f
 (d/'SHA256SUMS').write_text(''.join(sha(f)+'  '+str(f.relative_to(d))+'\n'for f in files))
 with zipfile.ZipFile(t,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    for f in files+[d/'SHA256SUMS']:z.write(f,'SIR-A/'+str(f.relative_to(d)))
 with tempfile.TemporaryDirectory(dir=F8)as p:
    with zipfile.ZipFile(t)as z:
        assert z.testzip()is None;z.extractall(p)
    subprocess.run([sys.executable,'-I','verify.py'],cwd=P(p)/'SIR-A',check=True)
 print(t.name,t.stat().st_size,sha(t))
if __name__=='__main__':archive()
