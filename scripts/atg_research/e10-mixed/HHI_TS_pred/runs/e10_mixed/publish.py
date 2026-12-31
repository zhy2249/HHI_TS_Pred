from prepare_docs import *
def cp(src,tgt):
    if tgt.exists():assert tgt.read_bytes()==src.read_bytes(),tgt
    else:shutil.copyfile(src,tgt)
def external():
 for q in ['points','catalog','qp','qp_avg','summary','curves','v3_vs_v2']:cp(R/'external'/(q+'.csv'),data/('external_'+q+'.csv'))
 for old,new in [('dev_points.csv','dev_points.csv'),('frozen/changes.csv','changes.csv'),('files.csv','files.csv')]:
    cp(R/old,data/new)
 for q in ['layout','dev_summary','builds','rejection','native','legacy_dec']:cp(R/'results'/(q+'.csv'),data/(q+'.csv'))
def commitdata():
 external()
 for q in ['catalog','partition','streams','points','curves','qp','qp_avg','summary','segments','segments_total','full_native','clock_point','clock_summary','clock_rounds']:
    cp(R/'results'/(q+'.csv'),data/(q+'.csv'))
def makepoint():
 q=rows(R/'results/points.csv')
 def matched(cfg,seq,qp,s,test):
    return next(t for t in q if t['config']==cfg+'_HIGH'and t['sequence']==seq and int(t['qp'])==qp and t['anchor']==s and t['variant']==test)
 parts=['# 四点短窗的实际码率和重建质量','每行是一组同窗对照。单位为 kbps 和 dB。各版本重建均与该行 Current 逐样本相同。表中三列质量对该行所有版本通用。原、新 W1 的码流一致，因此只占一列。']
 for cfg in ('LB','RA'):
    cells=[]
    for seq in ['BQMall','Johnny']:
        for qp in qps:
            groups=[matched(cfg,seq,qp,'ref',m)for m in ['old1','prod1','prod2','old3','prod3']]
            row=groups[0]
            cells.append([seq,qp,'%.5f'%float(row['anchor_rate_kbps']),*['%.5f'%float(x['test_rate_kbps']) for x in groups],*['%.5f'%float(row['anchor_psnr_'+s+'_db']) for s in 'yuv']])
    parts.extend(['## '+cfg+'_HIGH',table(['片名','QP','Current','原 1','新 1','W1','原 3','新 3','Y','U','V'],cells)])
 parts+=['## 单点替换计算','每列仅将目标 QP 的实验点放入参考曲线，其余三个点取参考值。分量分别积分后按 6:1:1 加权。下表列出两片等权值，不能将四列相加还原整条曲线。']
 g=rows('results/qp_avg.csv');body=[]
 for cfg in ['LB_HIGH','RA_HIGH']:
    for m in ['old1','prod1','prod2','old3','prod3']:
        y=[r for r in g if r['config']==cfg and r['anchor']=='ref'and r['variant']==m]
        body.append([cfg,m,*[fmt(next(r['bd_611_pct']for r in y if int(r['qp'])==n))for n in qps]])
 parts+=[table(['配置','方法',*qps],body),'[逐点原始数据](points.csv) · [各片替换值](qp.csv) · [按配置的替换值](qp_avg.csv) · [返回索引](README.md)']
 put(data/'points.md','\n\n'.join(parts))
def timers():
 s=rows('results/clock_summary.csv')
 g=rows('results/clock_point.csv')
 body=[];t=[]
 for x in s:
    if x['config']=='both':continue
    if x['method']in ('old0','prod0')and x['title']!='all':continue
    body.append([x['config'],x['title'],x['method'],x['n'],'%.4f'%float(x['current_s']),'%.4f'%float(x['measured_s']),'%.2f%%'%float(x['ratio']),x['paired'],fmt(x['paired_pct'],2),'%.2f～%.2f%%'%(float(x['min_round']),float(x['max_round'])),'%.2f%%'%float(x['worst_pct'])])
 for cfg in ['LB','RA']:
    for seq in ['BQMall','Johnny']:
        for n in qps:
            line=[x for x in g if x['config']==cfg and x['title']==seq and int(x['qp'])==n]
            t.append([cfg,seq,n,line[0]['core'],'%.4f'%float(line[0]['ref_s']),*['%.2f%%'%float(next(r['ratio']for r in line if r['method']==m))for m in ('old1','prod1','old2','prod2','old3','prod3')]])
 put(data/'timing.md',f"""# 解码 CPU 时间

同轮原始重训练 Current 为 100%。对每个点取四轮 CPU 秒数的中位数，各点求和后相除。配置内两片共八点。old0、prod0 是两个源码包的宏 0 补充对照，仅测 QP22 和 37。全点平均时间与等权 BD-rate 统计口径不同。

## 按片名及配置

{table(['配置','序列','方法','点数','Current 秒','本方法秒','比值','另比对象','直接变化','各轮比值范围','最慢点'],body)}

## 按 QP

{table(['配置','片名','QP','逻辑核','Current 秒','原 1','新 1','原 2','新 2','原 3','新 3'],t)}

[每轮原始记录](clock_rounds.csv) · [各点中位数和波动](clock_point.csv) · [完整汇总](clock_summary.csv) · [返回索引](README.md)
""")
def main():
 commitdata();makepoint();timers()
if __name__=='__main__':main()
