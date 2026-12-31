from record16 import *
import re
sig0='bd8c84bfb171d7db66a972159082b936994c9cfeb5935928d55c1793a4965856'
def common(name):
    s=(t/name).read_text().replace('E9-S14','E9-S16').replace('QA/S14','QA/S16').replace('versions/S14/HHI','versions/S16/HHI').replace('part8','part10')
    for a,b in [('START-S14','START-S16'),('SHA256SUMS-S14','SHA256SUMS-S16'),('verify_s14','verify_s16'),('check_law14','check_law16'),('law14.json','law16.json'),(sig0,manifest),('1375','1377'),('1,375','1,377'),('s14_points','s16_points'),('s14_pieces','s16_pieces'),('s14_market','s16_market'),('20_price','24_drift'),('21_joint','25_score'),('22_build','26_build'),('Atg9Calibration.h','Atg9Score.h')]:s=s.replace(a,b)
    return s
s=common('package_s14.py')
s=re.sub('    assert meth in .*','    assert meth in '+repr(tuple(preferred)),s)
write(t/'package_s16.py',s)
s=common('qaS14.sh')
s=re.sub('for mode in .*; do','for mode in '+' '.join(preferred)+'; do',s)
s=s.replace('s14_merge.bin','s16_expandB.bin')
write(t/'qaS16.sh',s)
s=common('verify_s14.py')
s=s.replace('packaged S14','packaged S16').replace("['S14']","['S16']").replace("'s14'","'s16'").replace("'pilot14','long14','ritual14','plus14'","'pilot16','long16','ritual16','plus16','repeat16'").replace("==298","==363").replace("['static','online','reuse','center']","['proj26','proj28','proj30']")
marks={'Current':0,'E85-M':0xe855,'s13_high':0xe926,'s14_merge':0xe92a,'s14_plain':0xe92c,'s14_peak':0xe92e,**{x:0xe910+p for x,_,p in versions}}
s=re.sub('    modes=\\{.*','    modes='+repr(marks),s)
s=re.sub("    for m in \\('s14_merge'.*","    for m in "+repr(tuple(candidates))+":",s)
s=re.sub('            tag=\\{.*?\\}.get','            tag='+repr({v:k for k,v in preferred.items()})+'.get',s)
s=s.split("    assert sum(sum(int(row[k])")[0]+'''    for x in rows(d/'s16_pieces.csv'):
        assert int(x['bits'])-int(x['ref_bits'])==int(x['delta_bits'])==int(x['idr_delta'])+int(x['after_idr_delta'])
    assert len(rows(d/'s16_points.csv'))==660 and len(rows(d/'s16_curves.csv'))==825 and len(rows(d/'s16_qp.csv'))==3300
    assert len(rows(d/'s16_pieces.csv'))==610 and len(rows(d/'visits.csv'))==854
    t=rows(d/'s16_points.csv')+rows(d/'extra.csv')
    for v in rows(d/'interaction.csv'):
        p={(x['title'],x['name'],int(x['qp'])):x for x in t if x['scope']==v['scope']}
        test=curve(p,v['title'],v['reference'],v['method'])
        for k in BD:near(test[k],v[k])
    assert len(rows(d/'bounds16.csv'))==120 and max(int(v['absolute_upper'])for v in rows(d/'bounds16.csv'))==99745792
    freeze=json.loads((d/'freeze16.json').read_text())
    for filename,inputname in [('Atg9Score.h','engine16.hpp'),('Atg9FilterWeights.inc','Atg9FilterWeights.inc')]:
        assert sha(root/'source/Lib/CommonLib'/filename)==freeze['hashes']['scripts/atg_e9/'+inputname]
    assert freeze['decoder_reference_percent']==108
    print('E9-S16 release verified')
'''
write(t/'verify_s16.py',s)
a=common('START-S14.md').replace('E9.14','E9.16').replace('运行 S14-26 请显式指定 `HHI_ATG_E9=26`。','运行 S16-35 请显式指定 `HHI_ATG_E9=35`。').replace('revision=S14','revision=S16')
a=a.replace('|41|0xe92e|','|41|0xe92e|\n'+'\n'.join(f'|S16-{v}|HHI_ATG_E9={v}|{v+11}|{hex(0xe910+v)}|'for v in range(31,36)))
a=a.replace('s14_merge.bin','s16_expandB.bin').replace('HHI_ATG_E9=26 bin','HHI_ATG_E9=35 bin').replace('S14-26 为 76,792 位，S14-28 为 76,784 位','S16-34 为 76,776 位，S16-35 为 76,784 位').replace('五个 S14 模式','五个 S16 模式')
a+='\n本轮将重训练 Current 的解码 CPU 时间设为 100%，允许上限为 108%。短窗统计不能代替全帧验收。主包内仍支持 S14 和更早的已知标记。'
write(t/'START-S16.md',a)
print('assembled verification sources')

