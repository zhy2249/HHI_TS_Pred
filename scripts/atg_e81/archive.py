"""Recheck a separate longer window per title. Only reads the E4.1 archive."""
from pathlib import Path
from streams import read,sha,count,prefix
from validate import check
import json,sys,subprocess,re,shutil
root,er,probe,decoder=map(Path,sys.argv[1:5])
lst=[]
for title,start in [('RaceHorsesC',32),('FourPeople',96)]:
    for q in [22,27,32,37]:
        k=f'{title}_s{start}_q{q}'
        out='LB_'+title+'_s'+str(start)+'_f32_q'+str(q)
        folder=root/'data'/out
        old=er/'ce'/out/'d0'
        archive=er/'verified/CE/d4'/k
        v=archive/'current'
        blob=(old/'stream.bin').read_bytes()
        assert sha(blob)==json.loads((v/'identity.json').read_text())['stream']
        log=(old/'encode.log').read_text()
        if not (folder/'ready.json').exists():
            folder.mkdir(exist_ok=True,parents=True)
            (folder/'input.bin').write_bytes(blob)
            md5=read(probe,folder/'input.bin',folder,32)
            assert md5==re.findall(r'\[MD5:([^]]+)\]',log)
            for i in range(32):
                for suffix in ('ev','rbsp'):
                    name=f'{i}.{suffix}'
                    assert (folder/name).read_bytes()==(v/name).read_bytes()
            if q in (27,37):assert prefix(blob,8)==(root/'data'/k/'input.bin').read_bytes()
            (folder/'ready.json').write_text(json.dumps(dict(stream=sha(blob),md5=md5),indent=2)+'\n')
        assert (folder/'input.bin').read_bytes()==blob
        shutil.copyfile(old/'encode.log',folder/'encode.log')
        lst.append('archive '+out+' 32')
        print('Current',out,count(blob),flush=True)
(root/'archive.txt').write_text('\n'.join(lst)+'\n')
subprocess.run([str(root/'score'),str(root),'archive','extended','current','+e41','+e8','+selected','plain','lateral','free','reuse'],check=True)
check(root,'archive','extended',decoder)
for row in json.loads((root/'extended/verified.json').read_text()):
    k=row['case'][3:].replace('_f32','')
    if row['mode']==1:
        assert sha((er/'verified/CE/d4'/k/'test.bin').read_bytes())==row['hash'],k
print('8/8 E4.1 streams identical')
