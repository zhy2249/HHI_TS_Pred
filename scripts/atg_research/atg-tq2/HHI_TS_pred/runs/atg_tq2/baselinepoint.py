from common import *
import concurrent.futures
def baseline(k):
    p,m=area(k);q=R/'directH'/k
    data=jsonfile(q/'receipt.json')
    dst=R/'direct0'/k;dst.mkdir(parents=True,exist_ok=True)
    args=data['args'];args[0]=str(R/'restore/HHI/bin/release/EncoderApp')
    yuv=dst/'recon.yuv';bits=dst/'stream.bin'
    args[args.index('-b')+1]=str(bits);args[args.index('-o')+1]=str(yuv)
    with (dst/'encode.log').open('wb')as f:
        res=subprocess.run(args,cwd=R,stdout=f,stderr=subprocess.STDOUT)
    s=(dst/'encode.log').read_text(errors='replace')
    assert res.returncode==0 and 'TQ2-H8'not in s and 'SignPred:4'in s
    d=dict(case=k,enc=sha(P(args[0])),args=args,enc_sec=float(re.search(r'Total Time:\s*([\d.]+) sec',s)[1]),sha=sha(bits),yuv=sha(yuv),bytes=bits.stat().st_size)
    d['exact']=d['sha']==sha(p/'input.bin') and d['yuv']==data['reconstruction']
    (dst/'check.json').write_text(json.dumps(d,indent=2))
    print(k,d['enc_sec'],d['exact'],flush=True)
    assert d['exact']
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2)as pool:
        list(pool.map(baseline,[k for k,t in cat.items() if t['scope']=='main' and t['qp']=='37']))
