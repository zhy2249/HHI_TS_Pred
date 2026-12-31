import numpy as np,sys
def load(f):
    v=np.fromfile(f,np.uint16)
    return v[:len(v)//124*124].reshape(-1,124).astype(int)
a,b=map(load,sys.argv[1:3])
fields="ctx q bin row epN epWord site node tu phase inter qp channel lw lh depth qt bt split part legal col lw0 lh0 aw0 ah0 left above sm mode skip merge affine td mask ypos bpos rpos plane sub x y step nz kind state ns group ptr edge leftCBF topCBF leftMode topMode pred tool xclass yclass dep type r rr b bb diag nst piecesL piecesA halfL halfA offsetL offsetA coverL coverA thinL thinA flagsL flagsA supportL supportA narrowL narrowA axis hx hy ax ay mx my rev lastX lastY bandL bandA fillL fillA peakL peakA meanL meanA strongL strongA highestL highestA dc t0 t1 t2 t3 t4 x0 x1 x2 x3 x4 y0 y1 y2 y3 y4 total count gt tr".split()
print(a.shape,b.shape)
n=min(len(a),len(b))
a,b=a[:n],b[:n]
for j,k in enumerate(fields):
    mask=np.nonzero(a[:,j]!=b[:,j])[0]
    if len(mask):
        print(k,len(mask),[(int(i),int(a[i,0]),int(a[i,j]),int(b[i,j])) for i in mask[:3]])
for i in np.nonzero(a[:,3]!=b[:,3])[0][:10]:
    print('row',i,a[i,:6],[(k,a[i,j].item(),b[i,j].item()) for j,k in enumerate(fields) if a[i,j]!=b[i,j]])
