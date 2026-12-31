from configure import *
def marker(g,e):return 0xd500+16*e+g if e else old.ids[f'prod{g}'][0]
def retag(src,g,e,reverse=False):
 start=old.ids[f'prod{g}'][0];end=marker(g,e)
 if reverse:start,end=end,start
 out=bytearray();n=0
 for pre,u in old.nal(src):
    if old.typ(u)==17:
        n+=1;head=u[:1+(u[0]&1)]
        raw=u[len(head):].replace(b'\0\0\3',b'\0\0')
        assert old.escape(raw)==u[len(head):]
        x=int.from_bytes(raw,'big')
        s=(x&-x).bit_length()
        assert 1<=s<=8 and ((x>>s)&65535)==start,((x>>s)&65535,start)
        x^=(start^end)<<s
        u=head+old.escape(x.to_bytes(len(raw),'big'))
    out+=pre+u
 assert n and len([b for a,b in old.nal(out)if old.typ(b)&8])==len([b for a,b in old.nal(src)if old.typ(b)&8])
 return bytes(out)
def actual(m,g,e):
 if 'n' in m:wd=V/f'long/{m["key"]}/{g}{e}'
 else:wd=V/f'local/{m["key"]}/{g}{e}'
 wd.mkdir(exist_ok=True,parents=True)
 src=m['stream'].read_bytes();dest=wd/'stream.bin'
 new=retag(src,g,e);synced(dest,new);assert retag(new,g,e,True)==src
 return wd
def evalshort(pair):
 k,g,e=pair;m=case(k);m['stream']=wdir(k,g)/'stream.bin'
 wd=actual(m,g,e);src=wd/'stream.bin'
 ref=wdir(k,0)/'rec.yuv'
 p=m1(g)/'bin/release/DecoderApp' if e==0 else root(g,e)/'bin/release/DecoderApp'
 expect=wdir(k,3)/f'check/F{e}.i16'
 prog=sha(p);base=load(wdir(k,g)/'meta.json')
 assert base['stream']==sha(m['stream'])
 t=wd/'rec.yuv';txt=codec.decoded(p,src,wd,m['hashes'],'run',t)
 assert f'identity=0x{marker(g,e):04X}'in txt
 u=np.fromfile(t,'<i2').reshape(3,-1)
 v=np.fromfile(ref,'<i2').reshape(3,-1)
 n=m['width']*m['height']
 assert np.array_equal(u[:,n:],v[:,n:])
 target=np.fromfile(expect,'<i2').reshape(3,-1)
 neq=np.sum(u[:,:n]!=target);alter=np.sum(u[:,:n]!=v[:,:n])
 print(k,g,e,'mismatches',neq,'moved',alter,flush=True)
 assert neq==0
 check=dict(key=k,group=g,arm=e,base=base['bits'],rate=old.count(src.read_bytes()),current=load(wdir(k,0)/'meta.json')['bits'],frames=3,md5=3,stream=sha(src),id=f'{marker(g,e):04X}',decoder=prog,reference=sha(ref),output=sha(t),sample_changes=int(alter),mismatch=int(neq))
 save(wd/'complete.json',check)
 return check
if __name__=='__main__':
 jobs=[(k,int(x[0]),int(x[1]))for x in sys.argv[1:]for k in dev+test]
 with cf.ThreadPoolExecutor(2)as pool:rows=list(pool.map(evalshort,jobs))
