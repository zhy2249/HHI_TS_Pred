from native6 import *
lp.case=case
rows=[]
for k in test:
 m=case(k);a=[]
 for n in range(3):
    d=F/f'holdout/S{n}/{k}';v=load(d/'receipt.json')
    stream=(m['stream']if n==0 else d/'loop.bin');assert sha(stream)==v['stream_sha']
    y=d/'dec.yuv';assert sha(y)==v['yuv_sha']
    a.append((lp.metrics(k,y),lp.frame_bits(stream.read_bytes())))
 for i in range(3):
    s,b,c=a[1],a[2],a[0]
    for r,h in [('Current',c),('S2',b)]:
        row=dict(sequence=m['title'],start=m['offset'],frames=3,qp=32,poc=i,model='S1',ref=r,ref_vcl=h[1][i],s1_vcl=s[1][i],delta_bits=s[1][i]-h[1][i],**{'d'+tag:x for tag,x in zip('YUV',s[0][i]-h[0][i])})
        print(row['sequence'],i,r,row['delta_bits'],*(round(row['d'+c],6)for c in 'YUV'))
        rows.append(row)
write(F/'transfer_frames.csv',rows)
