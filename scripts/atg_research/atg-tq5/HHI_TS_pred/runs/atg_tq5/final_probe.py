from feedback4 import *
from zipfile import ZipFile
pp=V/'checked/HHI'
def prep():
 a=U.parent/'TQ5-HHI.zip'
 assert sha(a)==load('versions.json')['packages'][0]['sha256']
 with ZipFile(a)as z:
    for f in z.namelist():
        x=z.read(f)
        assert (V/'final'/f).read_bytes()==x
        if f.endswith('/TypeDef.h'):
            x=x.replace(b'#define JVET_BJUT_TQ5 1',b'#define JVET_BJUT_TQ5 3')
        synced(V/'checked'/f,x)
def verify():
 p=pp/'bin/release/DecoderApp';r=[]
 for k in cases():
    m=info(k);d=V/'loop'/k;log=(d/'enc.log').read_text();md=re.findall(r'\[MD5:([a-f0-9,]+)\]',log)
    assert len(md)==3
    with tempfile.TemporaryDirectory(dir=V)as scratch:
        y=P(scratch)/'out.yuv'
        codec.decoded(p,d/'loop.bin',d,md,'zip',y)
        assert sha(y)==sha(d/'enc.yuv')==sha(d/'dec.yuv')
    r.append(dict(key=k,decoder=sha(p),md5=3,from_archive=True,output=sha(d/'dec.yuv')))
 write(V/'checked.csv',r)
 print('zip F3 native outputs independently confirmed')
if __name__=='__main__':prep() if 'prep'in sys.argv else verify()
