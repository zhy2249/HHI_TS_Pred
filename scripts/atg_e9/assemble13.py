from foundation import *
import re
sig='1e045a500d5f4dc033f860cf2896d9196dd23663092859a1ff86e6468ddf39dd'
legacy='296722b5f1713cf015d19c5814c85a6288d00918f8a02aae491668b65c08cae9'
pick='Current E85-M s8_fused_hi s10_pair s10_pairLite s13_high s13_high_intra s13_lite s13_full'
def from10(name):
    return (t/name).read_text().replace('E9-S10','E9-S13R1').replace('QA/S10','QA/S13R1').replace('versions/S10','versions/S13R1').replace('SHA256SUMS-S10','SHA256SUMS-S13R1').replace('START-S10','START-S13R1').replace('verify_s10.py','verify_s13.py').replace('part5','part7').replace(legacy,sig).replace('1372','1373').replace('1,372','1,373').replace('s10_points','s13_points').replace("'market.csv'","'s13_market.csv'")
def emit(n,s):
    (t/n).write_text(s.strip()+'\n')
p=from10('package_s10.py').replace('12_stencil.md 13_build.md','17_risk.md 18_spectrum.md 19_build.md').replace('len(media)==450','len(media)==549')
p=re.sub('if meth not in .*?:continue','assert meth in '+repr(tuple(pick.split())),p)
p=p.replace("checks=''.join","put(r/'products13/Atg9Spectrum.h','optional/equivalence/Atg9Spectrum.h')\nchecks=''.join")
emit('package_s13.py',p)
q=from10('qaS10.sh').replace('s10_pair.bin','s13_high.bin')
q=re.sub('for mode in .*?; do','for mode in '+pick+'; do',q)
q=q.replace('make -j','diff -qr source ../source\nmake -j')
emit('qaS13.sh',q)
s=from10('START-S10.md').replace('E9.10','E9.13').replace('450 个','549 个').replace('revision=S10','revision=S13R1').replace('s10_pair.bin','s13_high.bin').replace('HHI_ATG_E9=18 bin','HHI_ATG_E9=22 bin').replace('S10-18 为 76,792 位，S10-20 为 76,800 位','S13-22 为 76,768 位，S13-24 为 76,792 位').replace('12_stencil','18_spectrum').replace('13_build','19_build').replace('冲突环境；','冲突环境。')
s=s.replace('默认选择 S10-18。','默认选择 S10-18。运行 S13-22 请显式指定 `HHI_ATG_E9=22`。仅使用修订版 S13R1。').replace('32|0xe925|','''32|0xe925|
|S13-22|HHI_ATG_E9=22|33|0xe926|
|S13-23|HHI_ATG_E9=23|34|0xe927|
|S13-24|HHI_ATG_E9=24|35|0xe928|
|S13-25|HHI_ATG_E9=25|36|0xe929|''')
s=s.split('每个模式已核验')[0]+'''四个新增模式各核验 61 个窗口、1,131 帧。S13-22 和 S13-24 的同批四个 32 帧点解码时间为 Current 的 111.96% 和 105.28%。未启动正式全帧。包内无原始视频、训练数据或可执行文件。

数学条件见[方差和合并代价](docs/experiments/atg_e9/17_risk.md)。`optional/equivalence/Atg9Spectrum.h` 是另行比较过的整数交叉相乘实现，与主包构建无关，未观察到稳定提速。仅建议在独立副本中将它与 `source/Lib/CommonLib/Atg9Spectrum.h` 对照阅读。切勿覆盖已验证版本。'''
emit('START-S13R1.md',s)
s=from10('verify_s10.py').replace('packaged S10','packaged S13R1').replace("['S10']","['S13R1']").replace('gates10.csv','gates.csv').replace('==194','==238').replace('s10_verification.csv','checks.csv').replace('450','549').replace('==180','==280').replace('==45 ','==61 ').replace('==947','==1131').replace("'pilot10','long10'","'pilot13','long13','ritual13','integer'").replace("rates(d,'s10')","rates(d,'s13')").replace(",('qp_means',z)","").replace("for key,sub in [('means',y),('class',y)]:","for key,sub in ([('means',y),('class',y)] if stem=='s13' else [('means',y)]):")
s=re.sub('    modes=.*',"""    modes={'Current':0,'E85-M':0xe855,'s8_fused_hi':0xe91c,'s10_pair':0xe922,'s10_pairLite':0xe924,'s13_high':0xe926,'s13_high_intra':0xe927,'s13_lite':0xe928,'s13_full':0xe929}""",s)
s=s.replace("'s10_pair','s10_range','s10_pairLite','s10_metadata'","'s13_high','s13_high_intra','s13_lite','s13_full'").replace("==v['algorithm'] and x['case']","==v['name'] and x['case']")
s=re.sub('            tag=\\{.*?\\}.get',"""            tag={'S8-12':'s8_fused_hi','S10-20':'s10_pairLite','S13-22':'s13_high','S13-24':'s13_lite','ref':'s13_high','product':'s13_high'}.get""",s)
s=s.split("    for k in ['coarse'")[0]+'''    for k in ['generic','geometry','selective']:rates(d/k,k)
    impl=json.loads((d/'integer/identity.json').read_text())
    for name,path in [('product','optional/equivalence/Atg9Spectrum.h'),('ref','source/Lib/CommonLib/Atg9Spectrum.h')]:
        assert sha(root/path)==impl[name]['source']
    proofs=rows(d/'integer/proofs.csv')
    latest={(x['case'],x['profile']):x for x in rows(d/'checks.csv')}
    assert len(proofs)==106 and sum(int(x['checked'])for x in proofs)==1750
    for x in proofs:
        target=latest[x['case'],x['profile']]
        assert x['decoder']==impl[x['layout']]['bin']
        assert x['input']==target['input'] and x['output']==target['cur_sha']and x['checked']==target['frames']
    assert sum(sum(int(row[k])for k in ('I_sig','I_level','B_sig','B_level'))for row in rows(d/'check13.csv'))==17480832
    for x in rows(d/'s13_pieces.csv'):
        assert int(x['bits'])-int(x['ref_bits'])==int(x['delta_bits'])==int(x['idr_delta'])+int(x['after_idr_delta'])
        if x['method'] in ('s13_high_intra','s13_lite'):
            assert int(x['unchanged_trailing'])==int(x['frames'])-1 and int(x['after_idr_delta'])==0
    print('E9-S13R1 release verified')
'''
emit('verify_s13.py',s)
