"""Identical bitstream prefixes, recomputed picture PSNR means. No full-sequence extrapolation."""
from common_report import *
from streams import prefix
part=outD/'part6/B8'
def study():
    reference=rows(part/'ritual_points.csv')
    titled='RitualDance'
    logs={}
    for q in [22,27,32,37]:
        key0=f'lowdelay_{titled}_s256_f8_q{q}'
        log=(r/'fresh'/key0/'encode.log').read_text()
        frames=re.findall(r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]',log,re.M)
        assert len(frames)==8 and [int(v[0])for v in frames]==list(range(8))
        logs[q]=frames
    def dec(s):return struct.unpack('>d',bytes.fromhex(s.zfill(16)))[0]
    rec=[];allpts=[];result=[];tests=[];baseline=[]
    for k in range(1,9):
        array={}
        for x in reference:
            q=int(x['qp']);name=x['name'];key=x['case']
            folder=x['source'].split('/')[1]
            filename=r/'fresh'/key/'stream.bin' if name=='Current'else r/folder/key/'stream.bin'
            assert sha(filename)==x['sha256']
            raw=filename.read_bytes()
            stream=prefix(raw,k);bits=count(stream)
            psnr=[st.mean(dec(z[j+3])for z in logs[q][:k]) for j in range(3)]
            if name=='Current':
                assert bits==sum(int(z[2])for z in logs[q][:k])
                frame=logs[q][k-1]
                baseline.append(dict(case=key,qp=q,position=k-1,frame_qp=int(frame[1]),bits=int(frame[2]),psnr_y_db=dec(frame[3]),psnr_u_db=dec(frame[4]),psnr_v_db=dec(frame[5]),xY=frame[3],xU=frame[4],xV=frame[5],md5=frame[6]))
            if k==8:
                assert bits==int(x['bits'])
                for j,ch in enumerate('yuv'):proof_same(psnr[j],x['psnr_'+ch+'_db'])
            item=dict(scope=f'prefix{k}',case=key,title=titled,start=256,qp=q,frames=k,name=name,bits=bits,rate_kbps=bits*60/k/1000,psnr_y_db=psnr[0],psnr_u_db=psnr[1],psnr_v_db=psnr[2],
                      source=x['sha256'],input=hashlib.sha256(stream).hexdigest(),status='fixed_path_prefix')
            array[titled,name,q]=item
        for x in array.values():
            a=array[titled,'Current',x['qp']]
            x['current_rate_kbps']=a['rate_kbps'];x['current_bits']=a['bits']
            x['pct_current']=100*(x['bits']/a['bits']-1)
            x['delta_bits']=x['bits']-a['bits']
            for ch in 'yuv':x['current_psnr_'+ch+'_db']=a['psnr_'+ch+'_db']
            allpts.append(x)
        for name in dict.fromkeys(z['name']for z in array.values()):
            first=sum(int(logs[q][0][2])for q in logs)
            total=sum(array[titled,'Current',q]['bits']for q in logs)
            if name=='Current':continue
            a=curve(array,titled,'Current',name)
            assert a['gap']<1.e-8
            if k==8:
                final,=[z for z in rows(part/'ritual_means.csv')if z['reference']=='Current'and z['method']==name]
                for ch in BD:proof_same(a[ch],final[ch])
            result.append(dict(a,idr_share_pct=100*first/total))
            for q in [22,27,32,37]:tests.append(dict(curve(array,titled,'Current',name,q),replaced=q))
            if name in ('E85-M','S8-12','S10-20'):
                print(k,name,'%.4f'%a['bd_611_pct'],'%.2f'%(100*first/total),flush=True)
    for h,lst in [('points',allpts),('curves',result),('qp',tests),('original',baseline)]:save(part/('prefix_'+h+'.csv'),lst)
    assert len(result)==152 and len(tests)==608 and len(allpts)==640
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':study()
