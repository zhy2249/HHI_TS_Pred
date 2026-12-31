"""Recompute short-window PCHIP and CPU totals from per-sequence rows, without source clips."""
from pathlib import Path
import csv, math, statistics, sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'scripts'))
from ts_results_ledger import BD, QPS, sequence_result, qp_result, self_test

def read(name):
    with open(root/'tables'/(name+'.csv'),encoding='utf-8-sig') as f:return list(csv.DictReader(f))

def same(a,b):
    if not math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-8):raise ValueError((a,b))

def main():
    self_test()
    pts=read('points')
    sides=read('inputs')
    frames=read('frames')
    agg=read('averages')
    curves=read('curves')
    alt=read('qpbd')
    run=read('timing')
    assert [len(x)for x in (pts,sides,frames,agg,curves,alt,run)]==[16,32,1040,2,4,16,32]
    for cfg,n in (('LB_HIGH',32),('RA_HIGH',33)):
        ref=exp=0.0
        vals=[]
        for name in ['BasketballDrill','Johnny']:
            group=[r for r in pts if (r['config'],r['sequence'])==(cfg,name)]
            assert sorted(int(r['qp'])for r in group)==list(QPS)
            for r in group:
                assert int(r['frames'])==n and int(r['start'])==64
                r['qp']=int(r['qp'])
                for col,side in [('anchor','Current'),('test','DQ8')]:
                    s,=[x for x in sides if (x['case'],x['side'])==(r['case'],side)]
                    timing,=[x for x in run if (x['case'],x['side'])==(r['case'],side)]
                    ff=[x for x in frames if (x['case'],x['version'])==(r['case'],side)]
                    assert sorted(int(x['poc'])for x in ff)==list(range(n))
                    assert int(s['md5ok'])==n and int(s['frames'])==n
                    assert [int(x['poc'])for x in ff if x['frame']=='I']==([0,32]if n==33 else[0])
                    bits=sum(int(x['bits'])for x in ff)
                    assert bits==int(s['bits'])==int(r[col+'_bits'])
                    expected=bits*int(s['fps'])/(1000*n)
                    r[col+'_rate_kbps']=float(r[col+'_rate_kbps'])
                    same(expected,r[col+'_rate_kbps'])
                    for c in 'yuv':
                        colname=col+'_psnr_'+c+'_db'
                        r[colname]=float(r[colname])
                        same(r[colname],statistics.mean(float(x[c])for x in ff))
                    same(r[col+'_s'],float(timing['user'])+float(timing['sys'])-float(timing['ckUser'])-float(timing['ckSys']))
            seq=sequence_result(group)
            assert seq['status']=='complete'
            cc,=[x for x in curves if (x['config'],x['sequence'])==(cfg,name)]
            for b in BD:same(cc[b],seq[b])
            vals.append(seq)
            for q in QPS:
                z=qp_result(group,q)
                point,=[x for x in alt if (x['config'],x['sequence'],int(x['qp']))==(cfg,name,q)]
                for b in BD:same(z[b],point[b])
            a,t=[sum(float(x[key+'_s'])for x in group)for key in ['anchor','test']]
            same(cc['time_pct'],100*(t/a-1))
            ref+=a;exp+=t
            print(cfg,name,'BD611 %+.5f%% CPU %+.2f%%'%(seq[BD[-1]],100*(t/a-1)))
        summary,=[x for x in agg if x['config']==cfg]
        for k in BD:same(summary[k],statistics.mean(z[k]for z in vals))
        same(summary['time_pct'],100*(exp/ref-1))
        print(cfg,'mean BD611 %+.5f%%, CPU %.3f -> %.3f seconds (%+.2f%%)'%(float(summary[BD[-1]]),ref,exp,100*(exp/ref-1)))
    print('PASS 32 native runs / 16 pairs / 4 curves. Input hashes and YUV equality require original files.')
if __name__=='__main__':main()
