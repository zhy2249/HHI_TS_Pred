from common import *
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
dst=W.parent;d=W/'docs/experiments';res=d/'results/atg_tq2';doc=d/'atg_tq2';ar=R/'h8proof'
def put(x,p):
    p.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(x,p)
direct=[]
for name,folder in [('U32','direct'),('H8','directH')]:
    for f in sorted((R/folder).glob('*/receipt.json')):
        q=jsonfile(f);k=q['case'];base=jsonfile(R/'direct0'/k/'check.json')
        assert base['exact'] and q['match']and q['md5']==area(k)[1]['md5']and q['reconstruction']==q['decoded']==base['yuv']
        direct.append(dict(name=name,case=k,bytes=q['bytes'],base_bytes=base['bytes'],sha256=q['actual'],current_sha=base['sha'],rec=q['reconstruction'],exact=True,frames=3,enc_seconds=q['enc_sec'],off_seconds=base['enc_sec']))
save(R/'direct.csv',direct)
for name in ['local','cpuPack','statsPack','cpuB','statsB','cpuA','statsA','native','pack','segments','direct','changes','table_sizes','comparison']:
    p=R/(name+'.csv');put(p,res/p.name);put(p,ar/'stats'/p.name)
for folder in (R/'result').iterdir():
    for p in folder.glob('*.csv'):
        put(p,ar/'data'/folder.name/p.name)
        if folder.name.startswith('h')or folder.name in ('uCE32','ualt3','ualt32'):put(p,res/folder.name/p.name)
for file in ['TQ2.lean','lean.log','proof.py','example.json','headgrid4.bin','trace.csv','frozen.json','u32.json','head8.json','grid.json','objective.sha256','prep.log']:
    put(R/file,ar/file)
for f in ['TQ2.md','TQ2_focus.md']:put(d/'../external_inputs'/f,ar/f)
for f in doc.glob('*.md'):put(f,ar/'report'/f.name)
put(dst/'TQ2-H8.pdf',ar/'TQ2-H8.pdf')
for pat in ['*.py','*.cpp','*.inc','*.h','*.bin','joint/*12.tq','head/*12.tq','envelope/*10.tq']:
    for p in R.glob(pat):
        if p.name.startswith(('TQ2Read','TQ2Write','TQ2Fast','render','archive','paper','unify.py')):continue
        put(p,ar/'lab'/p.relative_to(R))
for g in ['direct','direct0','directH']:
    for p in (R/g).glob('*/*.json'):put(p,ar/'records'/g/p.parent.name/p.name)
s=(W/'scripts/ts_fixed_analyze.py').read_text()
(ar/'bdr.py').write_text('# Extracted PCHIP integration routines from the project scripts/ts_fixed_analyze.py\nimport math\n'+s[s.index('def pchip_integral'):s.index('def self_test')])
(ar/'README.md').write_text('''# H8 阶段复核

TQ2-H8.pdf 为独立报告。运行 python3 proof.py 可在不需要视频的条件下复算四点、逐 QP、原型计时和真实整数算例。使用 lean +leanprover/lean4:v4.36.0 TQ2.lean 核验 9 项辅助引理。只覆盖各声明的代数、舍入及范围，不是整个模型的机器证明。实验编解码实现请使用同次交付的 TQ2-H8-HHI.zip。报告 Markdown 的仓库相对链接按原文档路径解析。

lab 是冻结工作脚本与模型，不是单独安装包。复跑历史链需要原主机按原目录保存的 E9、E10.1、E10.4、E11 存档、原视频与工程构建目录。目录布局为隔离工作树下 runs/atg_tq2。按 trace.csv 和各版本 JSON 对照样本及模型。先核验 trace_audit.py，再用 extract.cpp 分别按 fit,transfer 及 main 生成 fit 和 dev，start8.cpp 用 GCC 11.4 的 -O3 -ffast-math -march=native 构建，参数 0 head 12，随后 cut8.py，head_test.py 完成 H8 重放。模型以附带整数文件为准，跨编译环境重新训练未必逐字节一致。local.h 和 build.py 用于量化局部诊断。native.py、encode.py、specialize.py 保存原型生成过程，Linux Makefile 沿用 E11 的 GNU Make 回退入口。需要身份、命令和对照时查看 records。未提供原始大体积事件、码流、重建或视频。
''')
fl=sorted(p for p in ar.rglob('*')if p.is_file()and p.name!='SHA256SUMS')
(ar/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(ar))+'\n' for p in fl))
with ZipFile(dst/'TQ2-H8-repro.zip','w',ZIP_DEFLATED)as z:
    for p in fl+[ar/'SHA256SUMS']:z.write(p,'TQ2-H8/'+str(p.relative_to(ar)))
with ZipFile(dst/'TQ2-H8-repro.zip')as z:assert z.testzip()is None
