from base6 import *
import tempfile,zipfile,shutil
d=F/'portable'
r=W6/'docs/experiments/atg_tq6'
tbl=W6/'docs/experiments/results/atg_tq6'
sets='''align catalog changes check_all choice clique cpu cross cross_parts duplicate exhaust frames frames6 freq_summary index inputs joint moments native paired_conditional paired_frames paired_points pre programs px_summary qp_means ranks shadow shadow_summary signals times times_summary tq6_curves tq6_points tq6_qps tq6_results transfer transfer_compare transfer_frames workload'''.split()
def stage():
 for a in ('data','docs','docs/experiments','docs/experiments/atg_tq6','docs/experiments/results','docs/external_inputs'):(d/a).mkdir(exist_ok=True)
 for name in sets:shutil.copy(F/(name+'.csv'),d/'data')
 for name in ['version.json','examples.json','freeze.md']:shutil.copy(F/name,d/'data')
 for obj,fn in [('joint_native','joint'),('repeat','published')]:
    shutil.copy(F/obj/dev[1]/'ok.json',d/'data'/f'{fn}_repeat.json')
 shutil.copy(F/'fallback/receipt.json',d/'data/fallback.json')
 shutil.copy(F/'TQ6.patch',d)
 shutil.copy(W6/'docs/external_inputs/TQ6.md',d/'docs/external_inputs')
 for doc in r.glob('*.md'):shutil.copy(doc,d/'docs/experiments/atg_tq6')
 if (tbl/'README.md').is_file():
    target=d/'docs/experiments/results/atg_tq6';target.mkdir(exist_ok=True)
    for file in tbl.glob('*'):
        if file.suffix=='.md':shutil.copy(file,target)
        else:shutil.copy(file,d/'data')
    for file in [*target.glob('*.md'),*list((d/'docs/experiments/atg_tq6').glob('*.md'))]:
        text=file.read_text()
        if file.parent==target:
            for g in (d/'data').glob('*'):text=text.replace(']('+g.name+')','](../../../../data/'+g.name+')')
        else:text=text.replace('](../results/atg_tq6/',' ](../results/atg_tq6/').replace(' ](../results/atg_tq6/README.md)','](../results/atg_tq6/README.md)').replace(' ](../results/atg_tq6/','](../../../data/')
        text=text.replace('[TQ5 独立版](../atg_tq5_solo/README.md) 和 [TQ5](../atg_tq5/README.md)','历史项目文档 TQ5 独立版和 TQ5（本包内有对应逐点记录）')
        file.write_text(text)
 files=sorted(p for p in d.rglob('*')if p.is_file()and p.name!='SHA256SUMS' and '__pycache__'not in p.parts)
 for p in files:
    if p.suffix in ['.csv','.py','.json','.md']:assert not any(x in p.read_text()for x in ['/home/zhy/','/mnt/']),p
 (d/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(d))+'\n' for p in files))
 return files+[d/'SHA256SUMS']
def bundle():
 files=stage()
 pkg=W6.parent/'TQ6-materials.zip'
 with zipfile.ZipFile(pkg,'w',zipfile.ZIP_DEFLATED,compresslevel=9)as z:
    for f in files:z.write(f,'TQ6/'+str(f.relative_to(d)))
 with tempfile.TemporaryDirectory(dir=F)as temp:
    with zipfile.ZipFile(pkg)as z:
        assert not z.testzip();z.extractall(temp)
    cwd=P(temp)/'TQ6'
    subprocess.run([sys.executable,'-I','verify.py'],cwd=cwd,check=True)
    for m,k in [(1,dev[1]),(2,test[1])]:
        a=case(k);root=F/('publish/HHI' if m==1 else 'S2G0')
        bs=F/f'native/S{m}/{k}/loop.bin'if m==1 else F/f'holdout/S{m}/{k}/loop.bin'
        subprocess.run([sys.executable,'-I','reproduce.py','--decode-only','--stream',bs,'--hhi',root,'--sequence',a['title'],'--input',a['src'],'--qp',str(a['qp']),'--mode',str(m),'--output',P(temp)/f'output{m}'],cwd=cwd,check=True)
 print(len(files),pkg.name,pkg.stat().st_size,sha(pkg))
if __name__=='__main__':bundle()
