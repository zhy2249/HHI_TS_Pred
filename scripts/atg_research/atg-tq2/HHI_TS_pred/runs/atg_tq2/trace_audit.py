from common import *
import numpy as np
def audit():
    allr=[]
    for k,x in cat.items():
        path,rece=area(k)
        features=E/'spectrum/trace'/k
        q=Q/k
        head=jsonfile(features/'result.json');extra=jsonfile(q/'result.json')
        assert head['src']==extra['src']==x['sha256'] and sha(features/'records.bin')==head['values']
        assert len(extra['hashes'])==int(x['frames'])
        z=np.fromfile(features/'records.bin',np.uint8).reshape(-1,52)
        proof=jsonfile((q/'0.events').resolve().with_name('receipt.json'))
        assert proof['case']==k
        i0=0;full=hashlib.sha256()
        number=0
        for j in range(int(x['frames'])):
            e=q/f'{j}.events';n=q/f'{j}.nodes';ss=features/f'{j}.spectrum'
            assert sha(n)==extra['hashes'][j] and sha(e)==proof['files'][e.name]
            a=np.fromfile(e,'u1').reshape(-1,58);c=a[:,:2].view('<u2').ravel()
            assert np.all((c==65534)|(c<1362))
            pick=a[((c>=175)&(c<1103))|((c>=1125)&(c<1203))|((c>=1299)&(c<1307))]
            t=z[i0:i0+len(pick)];i0+=len(pick)
            assert np.array_equal(t[:,:4],pick[:,:4]) and t[:,4:].tobytes()==ss.read_bytes()
            full.update(e.read_bytes());full.update(n.read_bytes());full.update(ss.read_bytes())
            number+=len(a)
        assert len(z)==i0==head['points']
        allr.append(dict(**x,events=number,matched=i0,combo=full.hexdigest()))
    save(R/'trace.csv',allr)
    print(len(allr),sum(int(x['frames']) for x in allr),sum(x['events']for x in allr),sum(x['matched']for x in allr))
if __name__=='__main__':audit()
