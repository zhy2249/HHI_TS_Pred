"""Independent 32-frame temporal interval for CP2. Frozen rule evaluated once, no model adjustment."""
from pathlib import Path
import json,sys,shutil,subprocess
import remux
from streams import read,sha
from ledger import summary,dump
from archive85 import source,header
r,archive,pair,store=map(Path,sys.argv[1:5])
out=[]
for qp in [22,27,32,37]:
    key=f'LB_RaceHorsesC_s128_f32_q{qp}'
    src,log,entry=source(r,archive,store,key,qp)
    folder=r/'data'/key;folder.mkdir(exist_ok=True)
    shutil.copyfile(log,folder/'encode.log')
    shutil.copyfile(src,folder/'input.bin')
    exp,_,_=header(folder/'encode.log',32,(folder/'input.bin').read_bytes(),30)
    if not (folder/'ready.json').is_file():
        md=read(r/'probe/observer',folder/'input.bin',folder,32)
        assert md==[x[-1]for x in exp]
        (folder/'ready.json').write_text(json.dumps(dict(md5=md,hash=entry['stream']),indent=2)+'\n')
    proof=json.loads((folder/'ready.json').read_text())
    assert proof['md5']==[x[-1]for x in exp] and proof['hash']==entry['stream']
    out.append(entry)
    print('observer',key,'ok',flush=True)
(r/'extra.txt').write_text(''.join('extra '+x['case']+' 32\n'for x in out))
dump(r/'results/extra_inputs.csv',out)
for folder,profiles in [('ref',[(0,'current'),(1,'e41'),(3,'e82'),(5,'f')]),('cp',[(7,'E85-B'),(8,'E85-H')])]:
    stage=folder+'-extra'
    spec='refs.spec' if folder=='ref' else 'release.spec'
    subprocess.run([str(r/'price'),str(r),'extra',stage,str(r/spec)],check=True)
    remux.run(r,'extra',stage,profiles,pair)
print('extra verified')
