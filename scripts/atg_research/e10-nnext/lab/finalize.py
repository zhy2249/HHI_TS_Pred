from unify import *
from artifacts import package
def complete():
 pub=root/'release'
 input0=folder/'README.md'
 s='''# 六族查表消融结果与复核

打开 N1-N6.xlsx，先看“六族查表”“按片复核”“语法单开与去一”“来源单开与去一”。N1-N6.html 可离线检索 685 个编号。Report.md 为详细结果和适用范围。六族合开尚未测试。所有增量直接比较候选和参考，勿按表内不同组的 BD-rate 相减或加和。

独立核验使用 Python 3，在结果包根目录运行下列命令。无需视频或网络。脚本复算本轮新增的 358 条记录，包含 5,728 个候选点、5,370 条直接比较、46 组分支和本轮 CPU 比。历史 N1 和旧 N4 沿用以前的测量数据，独立编号集见 register.csv。

```bash
python3 -B verify.py
```

## 数据表

- all_six 为六族通过门槛的代表总版。historical_check 保留 N4-全01 的原始结果。acceptance 和 by_content 分别是五个新总版的配置、分片直接验收。
- catalog 记录新增实验的模式和身份。register 包含旧版 327 条和新增 358 条。overview 与 results 按模式和配置分开。单项与逐项关闭的配对见 branch，条件增量见 margins。
- points 含 5,728 个候选点、16 个共用 Current 点及 80 个 G3 参考点。curves 是逐片主对照。direct 是按配置的有向直接比较。各 CSV 的 BD-rate、CPU 比以百分数记录。原始输入条件与位流、配置摘要见 input_cases。
- timing 和 clock_points 为分批次的汇总与逐点结果。timer 含原始 CPU 时间与轮次，含预热。prefix 是所有新增模式的前缀核验。native 是各总版的原生复编码。off 记录 NL1 的独立宏 0 试验。NL4 验证了非零程序接收 Current，未另编宏 0。
- heads 和 size 记录 12 个预测头、模型预算和实际观察。work 是全开的计算次数。iterations 保留筛选路径，审计记录见 validation。以 Report.md 的原始观测边界为准。
- NL1 与 NL4 两个独立项目的使用说明见对应 Build 文件。工程及本地研究程序另存于 N-LUT-code.zip。无需在两个项目之间覆盖源码。N1 原有技术保持此前交付，不在新版编解码源码包内。

本次未提交大规模测试。原始图像、视频、码流、机器相关的绝对路径清单均未打入资料包。
'''
 put(input0,s)
 assets=[]
 for v0 in [root,sup]:
  e=batch(v0);r=v0/'release';k=r/f'{e}-HHI.zip'
  shutil.copyfile(r/'Build.md',folder/f'{e}-Build.md');shutil.copyfile(v0/'tables/source_manifest.csv',export/f'{e}-source.csv')
  assert k.is_file()
  assets.extend([(e+'/HHI.zip',k),(e+'/source.zip',r/'source.zip'),(e+'/Build.md',r/'Build.md'),(e+'/modes.csv',v0/'tables/catalog.csv')])
  for name in ['HHI.zip','source.zip']:
   f=k if name=='HHI.zip'else r/name
   with zipfile.ZipFile(f)as z:
    assert z.testzip()is None
    assert [i for i in z.namelist()if i.startswith('source/')]==sorted('source/'+str(h.relative_to(v0/'HHI/source'))for h in (v0/'HHI/source').rglob('*')if h.is_file())
    assert all(sha(v0/'HHI'/i)==hashlib.sha256(z.read(i)).hexdigest()for i in z.namelist()if i.startswith('source/'))
  for sub in ['lab','metadata','models']:
   for file in (v0/sub).iterdir():
    if (sub=='lab' and file.suffix in ('.py','.sh','.h','.inc','.cpp','.cjs') and file.name not in ('price_v1.py','replay_v1.cpp','replay_v2.cpp'))or (sub=='metadata'and file.name=='frozen.json')or (sub=='models' and file.suffix in ('.json','.wts','.par','.inp','.done','.frozen')):
     assets.append((e+'/research/'+sub+'/'+file.name,file))
  for name in ['features','roles','capture','banks']:assets.append((e+'/research/tables/'+name+'.csv',v0/'tables'/(name+'.csv')))
  assets.append((e+'/research/plan.md',v0/'plan.md'))
 names=[(path,p0)for path,p0 in assets if '/research/'not in path and not path.endswith('/source.zip')]
 package(root/'release/N-LUT-code.zip',names+[(path,p0)for path,p0 in assets if '/research/'in path]+[('README.md',input0)])
 hashes=folder/'SHA256SUMS';arr=[v for v in folder.rglob('*')if v.is_file()and v.name!='SHA256SUMS'and '__pycache__'not in str(v)]
 put(hashes,''.join(sha(v)+'  '+str(v.relative_to(folder))+'\n'for v in sorted(arr)))
 package(root/'release/N-LUT-results.zip',[(str(v.relative_to(folder)),v)for v in arr+[hashes]])
if __name__=='__main__':complete()

