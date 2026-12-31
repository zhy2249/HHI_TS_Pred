from exact7 import *
import os
from resume7 import repair
def sync_file(p):
 with open(p,'rb') as fp:os.fsync(fp.fileno())
def fix(k):
 d=cd(k);a=load(d/'start.json')
 if (d/'final.json').exists():return repair(k)
 params,md,s,src=rawinfo(k,True)
 with tempfile.TemporaryDirectory(dir=d) as w:
    p=P(w);y=p/'rec.yuv';codec.decoded(e_base/'bin/release/DecoderApp',s,p,md,'long',y)
    assert sha(y)==a['reference']
    pixels=a['w']*a['h'];recon=np.fromfile(y,dtype='<i2').reshape(a['n'],pixels*3//2)[:,:pixels].astype('i4')
    err=(src[:,:pixels]*np.int32(4)-recon).astype('<i2')
    err.tofile(d/'post.i16');sync_file(d/'post.i16')
    assert np.array_equal(np.fromfile(d/'post.i16','<i2'),err.ravel())
 dl=d/'delta.i16';p=verify(k);v={'N1':np.fromfile(dl,'<i2')}
 b=pair(k,v)[0];b.update(post(k,v)['N1']);b.update(p)
 save(d/'final.json',b);sync_file(d/'final.json')
 print(k,b['eq'],b['postFixed'],flush=True)
 return b
if __name__=='__main__':
 with cf.ProcessPoolExecutor(2)as pool:rows=list(pool.map(fix,eval7))
 write('transfer.csv',rows);sync_file('transfer.csv')
