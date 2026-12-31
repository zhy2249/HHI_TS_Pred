"""Local, user's isolated checkout only. Build identity, mathematical test and independent package verifier."""
from record14 import *
import re
def text13(name):
    return (t/name).read_text().replace('S13R1','S14').replace('1e045a500d5f4dc033f860cf2896d9196dd23663092859a1ff86e6468ddf39dd',manifest).replace('1373','1375').replace('1,373','1,375').replace('part7','part8').replace('verify_s13','verify_s14').replace('s13_points','s14_points').replace('s13_market','s14_market').replace('s13_pieces','s14_pieces').replace('549','671')
pack=text13('package_s13.py')
pack=pack.replace("'verify_s14.py'","'verify_s14.py check_law14.py'").replace('17_risk.md 18_spectrum.md 19_build.md','20_price.md 21_joint.md 22_build.md')
pack=re.sub("put\\(r/'products13/.*?\\n","",pack)
pack=re.sub('    assert meth in .*','    assert meth in '+repr(tuple(preferred)),pack)
write(t/'package_s14.py',pack)
qa=text13('qaS13.sh')
qa=re.sub('for mode in .*; do','for mode in '+' '.join(preferred)+'; do',qa)
qa=qa.replace('/s13_high.bin','/s14_merge.bin').replace('python3 scripts/atg_e9/verify_s14.py','python3 scripts/atg_e9/verify_s14.py\npython3 scripts/atg_e9/check_law14.py source/Lib/CommonLib/Atg9Calibration.h > ../math.json\ncmp ../math.json docs/experiments/results/atg_e9_20261217/part8/law14.json')
write(t/'qaS14.sh',qa)
s=text13('verify_s13.py').split("    impl=json.loads")[0]
s=s.replace("'s13'","'s14'").replace("'pilot13','long13','ritual13','integer'","'pilot14','long14','ritual14','plus14'").replace("==238","==298").replace("==280","==305").replace("['generic','geometry','selective']","['static','online','reuse','center']")
marks={'Current':0,'E85-M':0xe855,'s8_fused_hi':0xe91c,'s10_pairLite':0xe924,'s13_high':0xe926,'s13_lite':0xe928,**{name:0xe910+v for name,_,v in versions}}
s=re.sub('    modes=\\{.*','    modes='+repr(marks),s)
s=re.sub("    for m in \\('s13_high'.*","    for m in "+repr(tuple(candidates))+":",s)
s=re.sub('            tag=\\{.*?\\}.get','            tag='+repr({v:k for k,v in preferred.items()})+'.get',s)
s+='''    assert sum(sum(int(row[k])for k in ('I_sig','I_level','B_sig','B_level'))for row in rows(d/'check14.csv'))==17480832
    for x in rows(d/'s14_pieces.csv'):
        assert int(x['bits'])-int(x['ref_bits'])==int(x['delta_bits'])==int(x['idr_delta'])+int(x['after_idr_delta'])
    z=rows(d/'oracle14.csv')
    assert len(z)==72 and sum(int(x['events'])for x in z)==9219028
    for x in z:
        assert all(float(x[k])>0 for k in ['identity','affine','online','unconstrained'])
        for order in [('unconstrained','monotone','affine','identity'),('monotone','K8','K4','K2','K1')]:
            assert all(float(x[i])<=float(x[j])+1.e-5 for i,j in zip(order,order[1:]))
    assert len(rows(d/'s14_points.csv'))==660 and len(rows(d/'s14_curves.csv'))==825
    assert len(rows(d/'s14_qp.csv'))==3300 and len(rows(d/'s14_pieces.csv'))==610
    assert sum(int(v['bytes'])for v in rows(d/'table14.csv'))==3264
    assert len(rows(d/'visits.csv'))==122
    assert sha(root/'source/Lib/CommonLib/Atg9Calibration.h')==json.loads((d/'freeze14.json').read_text())['hashes']['scripts/atg_e9/coherence14.h']
    print('E9-S14 release verified')
'''
write(t/'verify_s14.py',s)
a=text13('START-S13R1.md').replace('E9.13','E9.14').replace('运行 S13-22 请显式指定 `HHI_ATG_E9=22`。仅使用修订版 S14。','运行 S14-26 请显式指定 `HHI_ATG_E9=26`。')
a=a.replace("python3 scripts/atg_e9/verify_s14.py","python3 scripts/atg_e9/verify_s14.py\npython3 scripts/atg_e9/check_law14.py source/Lib/CommonLib/Atg9Calibration.h")
a=a.replace('|36|0xe929|','|36|0xe929|\n'+'\n'.join(f'|S14-{v}|HHI_ATG_E9={v}|{v+11}|{hex(0xe910+v)}|'for v in range(26,31)))
a=a.replace('s13_high.bin','s14_merge.bin').replace('HHI_ATG_E9=22 bin','HHI_ATG_E9=26 bin').replace('S13-22 为 76,768 位，S13-24 为 76,792 位','S14-26 为 76,792 位，S14-28 为 76,784 位')
a=a.split('## 材料与范围')[0]+'''## 材料与范围

[数学推导](docs/experiments/atg_e9/20_price.md) · [算法和实测](docs/experiments/atg_e9/21_joint.md) · [构建及回退](docs/experiments/atg_e9/22_build.md) · [数据口径](docs/experiments/results/atg_e9_20261217/part8/README.md)

五个 S14 模式各自原生解码 61 个短窗，共 5,655 帧次。媒体包只供本地复核，包含所有 11 种模式的 671 个短流。未启动正式全帧测试。完整构建包无视频源、训练记录、码流和已编译程序。'''
write(t/'START-S14.md',a)
print('package scripts ready')

