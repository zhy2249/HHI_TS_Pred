from common11 import *
from ts_fixed_analyze import pchip_integral
import math
def calculation():
    home=R/'native'
    data={}
    aa=[x for x in rows(R/'Orbit/dev/points.csv')if x['name']in ('front','Current')]
    for x in aa:
        v=dict(x,scope='main');data[x['title'],x['name'],int(x['qp'])]=v
    for name in ['Q1','Q2','R1','D1']:
        for z in (home/name).glob('*/verified.json'):
            v=json.loads(z.read_text())
            assert v['sha256']==sha(z.parent/'stream.bin')and v['md5']==3
            assert v['name']==name
            assert v['current_samples']!=v['samples']
            data[v['title'],name,v['qp']]=v
    mat=[];cross=[];detail=[]
    for title in ['RaceHorsesC','FourPeople']:
        tags=['Current','front','Q2','D1']
        for a,b in [('Current','front'),('Current','Q1'),('Current','Q2'),('Current','R1'),('Current','D1'),('front','D1'),('Q2','D1')]:
            if any((title,j,q)not in data for j in [a,b]for q in [22,27,32,37]):continue
            val=curve(data,title,a,b);assert val['gap']<1e-8
            mat.append(val)
            print(title,a,b,'%.5f'%val[BD[-1]],flush=True)
        if not all((title,'D1',q)in data for q in [22,27,32,37]):continue
        for comp in 'yuv':
            vv=[sorted((float(data[title,j,q]['psnr_'+comp+'_db']),math.log(float(data[title,j,q]['rate_kbps'])))for q in [22,27,32,37])for j in tags]
            lo=max(s[0][0]for s in vv);hi=min(s[-1][0]for s in vv);assert hi>lo
            r=[pchip_integral(*map(list,zip(*s)),lo,hi)/(hi-lo)for s in vv]
            a,b,c,d=r
            cross.append(dict(title=title,component=comp,low=lo,high=hi,**dict(zip(tags,r)),G_B=100*(a-b),G_C=100*(a-c),G_D=100*(a-d),interaction=100*(b+c-d-a),delta_D_B=100*math.expm1(d-b)))
        for q in [22,27,32,37]:
            for j in tags:
                t=data[title,j,q]
                detail.append(dict(**{k:t[k]for k in 'case title start frames qp name rate_kbps bits file_bits sha256 psnr_y_db psnr_u_db psnr_v_db'.split()},role='native'if j!='front'else'integer_native_decode'))
    if len(mat)==14:
        dump(home/'interact.csv',cross);dump(home/'factor_points.csv',detail);dump(home/'factor_curves.csv',mat);sync()
if __name__=='__main__':calculation()
