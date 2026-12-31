"""Capture only an original Current stream with the read-only E8 path reader."""
import sys,os,re,json
from pathlib import Path
from streams import read,sha
from validate import decode,models,emit
def capture(probe,origin,dest):
    data=json.loads((origin/'run.json').read_text())
    n=data['job']['n']
    dest.mkdir(exist_ok=True,parents=True)
    current=(origin/'stream.bin').read_bytes()
    assert sha(current)==data['stream'] and data['job']['mode']==0
    (dest/'input.bin').write_bytes(current)
    (dest/'encode.log').write_bytes((origin/'encode.log').read_bytes())
    md5=read(probe,dest/'input.bin',dest,n)
    assert md5==re.findall(r'\[MD5:([^]]+)\]',(origin/'encode.log').read_text())
    (dest/'ready.json').write_text(json.dumps(dict(input=sha(current),md5=md5),indent=2)+'\n')
    return n
if __name__=='__main__':
    root=Path(sys.argv[1])
    probe=Path(sys.argv[2])
    output=[]
    for arg in sys.argv[4:]:
        p=Path(arg)
        n=capture(probe,p/'v0',root/'data'/p.name)
        output.append('new '+p.name+' '+str(n))
    (root/(sys.argv[3]+'.txt')).write_text('\n'.join(output)+'\n')
