from bench7 import *
def test():
 d=f/'fallback';d.mkdir(exist_ok=True)
 k=feedback4.cases()[7];p=f/'center'/k
 args=load(p/'ref/plan.json')['cmd']
 args[0]=str(C0/'bin/release/EncoderApp');args[args.index('-i')+1]=str(p/'ref/crop.yuv')
 m=measure(args,d,2)
 assert 'TQ7=0'in m[1]and sha(d/'loop.bin')==sha(p/'ref/loop.bin')and sha(d/'enc.yuv')==sha(p/'ref/dec.yuv')
 md=re.findall(r'\[MD5:([a-f0-9,]+)\]',m[1]);assert len(md)==3
 tx=codec.decoded(C0/'bin/release/DecoderApp',d/'loop.bin',d,md,'fallback',d/'dec.yuv');assert sha(d/'dec.yuv')==sha(d/'enc.yuv')
 rows=[dict(program='C2off',source='Current',ok=1,decoder=sha(C0/'bin/release/DecoderApp'),stream=sha(d/'loop.bin'),purpose='native bit-exact fallback')]
 for dest,src in [(L2,'ref'),(app,'C2'),(L2,'N1'),(C0,'C2')]:
    c=dest/'bin/release/DecoderApp';s=p/src/'loop.bin'
    rr=subprocess.run([c,'-b',s],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=old.env())
    assert rr.returncode!=0 and b'TQ7'in rr.stdout and b'POC 'not in rr.stdout
    rows.append(dict(program='C2'if dest==L2 else 'N1'if dest==app else'C2off',source=src,ok=1,decoder=sha(c),stream=sha(s),purpose='rejected wrong SPS'))
 write('identity.csv',rows);print('identity PASS',len(rows))
if __name__=='__main__':test()
