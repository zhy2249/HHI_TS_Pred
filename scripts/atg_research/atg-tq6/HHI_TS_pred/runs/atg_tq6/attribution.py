from native6 import *
def rows():
 s=csvread('signals.csv');frames=csvread('frames.csv');cf=csvread('cross.csv')
 pts=[];curves=[];share=[];meta=[]
 for k in cases+test:
    m=case(k)if k in test else capture(k)
    W,H=m['width'],m['height'];N=W*H
    with m['src'].open('rb')as v:
        v.seek(m['offset']*N*3//2);data=v.read(3*N*3//2);assert len(data)==3*N*3//2
    meta.append(dict(key=k,title=m['title'],file=m['src'].name,width=W,height=H,start=m['offset'],fps=m['fps'],frames=3,qp=m['qp'],raw=hashlib.sha256(data).hexdigest(),config=sha(root6(1)/'cfg/encoder_lowdelay_nx2High.cfg'),sequence=sha(root6(1)/f"cfg/per-sequence/{m['title']}.cfg")))
    d=[F/f'holdout/S{n}/{k}'if k in test else dest(n,k)for n in (1,2)]
    a,b=[list(old.nal((v/'loop.bin').read_bytes()))for v in d]
    a1,b1=[[z for _,z in c if old.typ(z)&8]for c in [a,b]]
    def totals(a):return sum(8*(len(x)+len(y))for x,y in a if not old.typ(y)&8 and old.typ(y)not in(5,6))
    delta=totals(a)-totals(b)
    for i in range(3):
        p=next(v for v in csvread('cross_parts.csv')if v['key']==k and int(v['poc'])==i)
        share.append(dict(key=k,poc=i,vcl_payload_match=a1[i]==b1[i],delta_nonvcl_bits_window=delta if not i else '',**{w:p[w]for w in ('total','direct','propagated')}))
    for h in ['S1','S2']:
        vals=[u for u in cf if u['key']==k and u['history']==h]
        assert len(vals)==3
        obs=next(r for r in s if r['key']==k and r['method']==h)if k in cases else next(r for r in csvread('transfer.csv')if r['sequence']==m['title']and r['profile']==h)
        avg=lambda j:st.mean(10*np.log10(N*1020**2/int(r['sse_guide'+j]))for r in vals)
        y1,y2=avg('1'),avg('2')
        assert abs(float(obs['Y'])-avg(h[1]))<1e-8
        pts.append(dict(key=k,sequence=m['title'],qp=m['qp'],path=h,rate_kbps=obs['rate_kbps'],Y1=y1,Y2=y2,U=obs['U'],V=obs['V'],dY=y1-y2))
 for path in ['S1','S2']:
    for title in ['RaceHorsesC','FourPeople']:
        dat=[z for z in pts if z['path']==path and z['sequence']==title]
        assert len(dat)==4
        m=[dict(qp=q['qp'],status='measured',anchor_record_status='pass',test_record_status='pass',anchor_rate_kbps=float(q['rate_kbps']),test_rate_kbps=float(q['rate_kbps']),anchor_psnr_y_db=q['Y2'],test_psnr_y_db=q['Y1'],anchor_psnr_u_db=float(q['U']),test_psnr_u_db=float(q['U']),anchor_psnr_v_db=float(q['V']),test_psnr_v_db=float(q['V']))for q in dat]
        o=ledger.sequence_result(m);assert o['status']=='complete'
        curves.append(dict(sequence=title,path=path,**{k:o[k]for k in ledger.BD}))
 write(F/'paired_points.csv',pts);write(F/'paired_conditional.csv',curves);write(F/'paired_frames.csv',share);write(F/'inputs.csv',meta)
 for r in curves:print(r)
 print('mean',st.mean(v['bd_611_pct']for v in curves))
if __name__=='__main__':rows()
