from partition import *
if __name__=='__main__':
 jobs=[(ids(group),b,op,k,group)for group in ['select','eval']for b in [0,1]for op in ['old','rp','active']for k in ([7]if b==0 else[16])]
 with ProcessPoolExecutor(4)as ex:v=list(ex.map(fit,jobs))
 write('limit',v)
 for x in v:print(x['split'],x['b'],x['geo'],np.round([x[k]for k in ['simple','common','best','free']],6))
