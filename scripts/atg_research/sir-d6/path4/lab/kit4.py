from four import *
import zipfile,tempfile
notes='''# SIR-D6-04　概率路径复算和冻结原型

研究包提供报告、工作簿、算法源码、固定权值、地址分配依据和数值明细。先在解压根目录执行 `sha256sum --quiet -c SHA256SUMS`，随后下列命令从 `sir-d6` 目录运行。最终报告、工作簿与冻结说明见 `path4/release`。

## 无需视频的独立复核

```bash
cd sir-d6
export PYTHONPATH=path4/lab:lab
python3 -B path4/lab/verify4.py
python3 -B -c 'from four import compile4;compile4("example4")'
path4/work/example4
```

标准库 Python 3.10 以上复算 29 个片源分组、冻结文件摘要、BVI 计费、CTC 四点曲线、单点替换与五轮计时。该复算检查已登记的摘要及统计，不重新解码。GCC 11.4、OpenMP 和支持 AVX2 的 x86-64 可运行整数例、路径边界和地址核验。工作簿可用 `python3 -B path4/lab/book4.py` 生成。存档应保留原件。重新生成工作簿时内部时间戳可能不同。

## 源码位置

- `path4/lab/shared.hpp` 为 98 B 路由和复用内核。`options.hpp` 包含各预算设计，实际版本只引用 Map128。`arc.hpp` 用于以完整重算作对照。`path3/work/Profile8.param` 和 `Profile4.param` 为不变的上轮预测权值，R38、R10 的概率和反馈实现包含在 `path3/lab`。实验版本身份和所有关键输入摘要见 `path4/release/scheme.json`。地址预算的再优化仅在新副本上执行 `python3 -B path4/lab/compress.py`。它使用随包的训练评分 `tune.csv`，直接重建方案及选取清单。
- `path4/lab/decoder4.cpp`、`build4.py` 是专用解码入口。可在同样的原 NJ3-Q2 宿主（含已构建的 `build/vscode-r`、原对象与静态库）下使用 `python3 -B path4/lab/build4.py /实际路径/e10-q2/HHI`。运行目录须为 `sir-d6`，依赖相对路径。可用 D6_BUILD_PATH 指定原始构建的 sir-d6 目录以映射调试与断言路径，在本机重新构建可获得同样的程序摘要。该步骤不启动解码。只有单活跃子流研究原型，未提供生产编码器。
- `path4/lab/record.cpp`、`rank.cpp` 负责基础概率和候选地址估计。`arc.cpp`、`match4.cpp`、`held4.cpp` 对照未复用与复用行序列。`replay4.cpp` 产生完整算术载荷并在反向读出时翻转记录的当前真值，验证因果性。`charge4.py`、`ctc4.py`、`time4.py`、`proof4.py` 分别生成 BVI 计费、CTC 结果、计时及逐帧核验。需原有真实流、轨迹、基线应用及配置。`catch4.py` 仅用于 102 条 BVI 既有流的原始符号观察。
- `path4/tables/comparison.csv` 为 BVI 名义费用。P128 对应 A128 八位，L128 对应 F128 四位。`bvi_bits.csv` 和 `bvi_charges.csv` 统计含 SEI 的 BVI 整数文件。BVI 增量用正值表示额外节省。`bd_summary.csv` 等采用实测封装去除 SEI 的 CTC 短窗 BD-rate，负数代表节省。`times.csv` 包括首轮预热。符号、DQ 余量与 Q16 其他读出均为侧向诊断，没有合入 P128 或 L128。
- 不含原始视频、码流、大型逐事件记录、重建视频、主工程静态库或编译产物。归档的采集、拟合、计时脚本具有相应路径及数据依赖，勿直接用它们覆盖既有材料。常规复核使用上面的独立检查脚本。
'''
def kit():
 fset=set()
 for a in [lab,root/'path2/lab',root/'path3/lab',srcdir]:
  for q in a.iterdir():
   if q.suffix in ['.hpp','.cpp','.inc','.h','.py','.md']and not q.name.startswith(('publish','archive','kit')):
    if a!=root/'path2/lab'or q.suffix!='.py' or q.name in ['pack.py','streams.py']:fset.add(q)
 fset.update((p/'e10-q2/ledger').glob('*.py'))
 fset.update(tb.glob('*.csv'))
 fset.update(dist.glob('*.json'))
 fset.update((root/file).resolve()for file in json.loads((dist/'scheme.json').read_text())['files'])
 fset.update([root/'SIR-D6.md',dist/'SIR-D6-04.md',dist/'SIR-D6-04.xlsx',root/'path3/release/SIR-D6-03.md',root/'path2/tables/arithmetic.csv',root/'path3/tables/bvi_bits.csv',root/'path3/tables/ctc.csv',wk/'Stage4VLC.cpp',d5/'tables/targets.csv',r0/'logs/example'])
 fset.update([root/'path2/work'/n for n in ['StageVLC.cpp','TagReader.cpp','StageBin.cpp']])
 fset.update(work/(key+'.txt') for key in ['train','select','check'])
 fset.update(wk.glob('Q16_*_6.bin'))
 out=dist/'SIR-D6-04-materials.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as box:
  rows=[]
  for f in sorted(fset):
   rel=str(f.relative_to(p));assert f.is_file()and not f.is_symlink()
   if f.suffix not in ['.xlsx','.bin','.param']:
    assert not re.search(rb'/home/zhy/|/mnt/[a-z]/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',f.read_bytes()),f
   box.write(f,rel);rows.append(sha(f)+'  '+rel)
  box.writestr('README.md',notes);rows.append(hashlib.sha256(notes.encode()).hexdigest()+'  README.md')
  box.writestr('SHA256SUMS','\n'.join(rows)+'\n')
 print(len(fset),out.stat().st_size,sha(out),flush=True)
 with tempfile.TemporaryDirectory(dir=wk)as a:
  f=Path(a)
  with zipfile.ZipFile(out)as h:assert h.testzip()is None;h.extractall(f)
  subprocess.run(['sha256sum','--quiet','-c','SHA256SUMS'],cwd=f,check=True)
  run=f/'sir-d6';env=dict(os.environ,PYTHONPATH='path4/lab:lab',D6_BUILD_PATH=str(root))
  for cmd in [['python3','-B','path4/lab/verify4.py'],['python3','-B','path4/lab/compress.py'],['python3','-B','-c','from four import compile4;compile4("example4");compile4("replay4")'],['path4/work/example4'],['python3','-B','path4/lab/build4.py',p/'e10-q2/HHI']]:
   subprocess.run(cmd,cwd=run,env=env,check=True)
  for q in ['lab/options.hpp','tables/assign.csv','work/Read04']:assert sha(run/'path4'/q)==sha(r0/q),q
  print('rebuilt',sha(wk/'Read04'))
if __name__=='__main__':kit()
