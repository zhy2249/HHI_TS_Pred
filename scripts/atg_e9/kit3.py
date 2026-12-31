"""Produce an S3 snapshot without changing either previous release or live codecs."""
from foundation import *
import subprocess
def generate():
    contract=(t/'START-E9.md').read_text()
    contract=contract.replace('E9-S2','E9-S3').replace('E9.2 的冻结实现，默认选择中档','E9.3 的冻结实现，默认选择 S3-8')
    contract=contract.replace('1,368','1,369').replace('4dbb9c4db92bfe6d08ada3cf163c981818dc4af45f258ca7c3010318e10d3fd8','03ddebae7bac656a0ec89037f5f4a09dac3fdaea1984007097b330a14a61b382')
    contract=contract.replace('默认 6，','默认 8，').replace('225','270')
    contract=contract.replace('`revision=S2`','`revision=S3`').replace('|0xe917|','|0xe917|\n|S3-8|HHI_ATG_E9=8|19|0xe918|\n|S3-9|HHI_ATG_E9=9|20|0xe919|')
    contract=contract.replace('HHI_ATG_E9=6 bin/release','HHI_ATG_E9=8 bin/release').replace('q37/s2_med.bin','q37/s3_synth.bin').replace('该点的 S2 中档','该点的 S3-8')
    contract=contract.split('## 文档')[0]+'''## 文档和核验范围

[模型与代价](docs/experiments/atg_e9/06_relative.md) · [构建和模式](docs/experiments/atg_e9/05_build.md) · [数据和来源](docs/experiments/results/atg_e9_20261217/part2/README.md)

S3-8 的独立原生点为 RaceHorsesC 224 三帧 QP37。上面的 MarketPlace 命令针对重放生成的目标流，匹配结果须以本机原生实测为准。E9-S3-streams 仅含已核验的短窗码流，不含视频输入、重建像素、训练记录和检查点。源包包含所有解码所需的固定点表。未启动正式全帧实验。
'''
    contract=contract.replace('E9-streams','E9-S3-streams').replace('E9-S3-S3-streams','E9-S3-streams')
    (t/'START-S3.md').write_text(contract)
    v=(t/'verify_release.py').read_text()
    v=v.replace('S2 checkpoint','S3 checkpoint').replace("20261217/part1","20261217/part2").replace("ids['S2']","ids['S3']").replace('gates2.csv','gates3.csv').replace('==70','==84').replace('first_points','s3_points')
    v=v.replace("'s2_lite':0xe917","'s3_synth':0xe918,'s3_rich':0xe919")
    v=v.replace('==225','==270').replace('==195','==90').replace("('s2_high','s2_med','s2_lite')","('s3_synth','s3_rich')").replace("'E9-streams'","'E9-S3-streams'").replace('225 bitstreams','270 bitstreams')
    v=v.replace("('r0a','s1a','s2a','long2a')","('pilot3','long3')")
    v=v[:v.index('def verify_ablation()')]+'''def verify_native():
    trial=rows(d/'native.csv')
    assert len(trial)==2
    programs=json.loads((d/'catalog.json').read_text())['S3']['apps']
    verified=rows(d/'reconstruction.csv')
    all_points=rows(d/'s3_points.csv')
    for v in trial:
        found,=[x for x in verified if x['algorithm']==v['algorithm'] and x['case']==v['case']]
        pt,=[x for x in all_points if x['name']==v['algorithm'] and x['case']==v['case']]
        assert found['input']==v['input']==pt['sha256'] and v['output']==found['cur_sha'] and v['exact']=='True'
        assert v['decoder']==programs['DecoderApp'] and v['encoder']==programs['EncoderApp']
        assert pt['bits']==v['bits'] and int(pt['file_bits'])==8*int(v['bytes'])
    for stage in ['pilot3','long3']:
        for x in rows(d/stage/'all.csv'):
            tag={'S3-8':'s3_synth','S3-9':'s3_rich','S2-med':'s2_med'}.get(x['method'],x['method'])
            found,=[v for v in all_points if v['case']==x['case']and v['name']==tag]
            assert found['sha256']==x['stream']
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    self_test();inputs();clocks();rates(d,'s3');verify_native()
    print('E9-S3 release verified')
'''
    (t/'verify_s3.py').write_text(v)
    s=(t/'package_s2.py').read_text()
    s=s.replace('S2','S3').replace('part1','part2').replace('1368','1369')
    s=s.replace('4dbb9c4db92bfe6d08ada3cf163c981818dc4af45f258ca7c3010318e10d3fd8','03ddebae7bac656a0ec89037f5f4a09dac3fdaea1984007097b330a14a61b382')
    s=s.replace("'verify_release.py'","'verify_s3.py'").replace('START-E9.md','START-S3.md').replace("02_geometry.md 03_temporal.md 04_dependence.md","05_build.md 06_relative.md")
    s=s.replace('first_points.csv','s3_points.csv').replace("'s2_lite'","'s3_synth','s3_rich'").replace('E9-streams','E9-S3-streams').replace('==225','==270')
    (t/'START-S3.md').write_text(contract.replace('verify_release.py','verify_s3.py'))
    (t/'package_s3.py').write_text(s)
    f=t/'print3.py'
    p=f.read_text()
    if 'header=header.replace' not in p:
        p=p.replace('exec(source)','''exec(source)
header=header.replace("09.2","09.3").replace("ATG · E8.5","ATG · E9.3").replace("size:10.5pt,lang","size:11.2pt,lang").replace("size:8.6pt)\\\\n#show table","size:9.1pt)\\\\n#show table").replace("leading:0.78em","leading:0.84em")''')
        f.write_text(p)
if __name__=='__main__':generate()
