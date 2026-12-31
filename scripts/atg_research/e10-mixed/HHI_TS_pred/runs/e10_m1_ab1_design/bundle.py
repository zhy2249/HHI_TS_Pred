from workbook import *
import subprocess,urllib.parse
dst=F.parent/'E10-M1-AB1-design.zip'
base=D.parents[1]
rev=subprocess.check_output(['git','-C',str(M),'rev-parse','HEAD'],text=True).strip()
assert rev.startswith('a110289')
docs={};todo=[D.parent/'ablation.md',R/'catalog.csv',R/'streams.csv',R/'summary.csv',R/'curves.csv',R/'partition.csv',R/'changes.csv']
while todo:
 p=todo.pop().resolve();name=str(p.relative_to(base))
 assert p.suffix in {'.md','.csv'} and (name.startswith('atg_e10_mixed/')or name.startswith('results/atg_e10_mixed/')),name
 if name in docs:continue
 docs[name]=p.read_bytes()
 if p.suffix=='.md':
  for x in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://'not in x:todo.append(p.parent/x.split('#')[0])
docs[F.name]=F.read_bytes()
docs['README.md']=f"""# E10-M1-AB1  三组查表模型消融设计
设计版本 r1，2026-12-26。文档提交 `{rev}`。
1. [实验设计与脚本交接](atg_e10_mixed/ablation.md)
2. [模型构造及验收](atg_e10_mixed/ablation/protocol.md)
3. [实验表和录入页]({F.name})
4. [冻结模型的各模块诊断](atg_e10_mixed/ablation/frozen_checks.csv)

先查模块效果可直接按 12～25 进行，关心微调改进原因则按 00～11 进行。Excel 包含备选版本，黄色栏留待实测。公式在表格软件中打开时重算。只在逐片录入页填写已验证的四点分量 BD-rate，载荷单点不能替代。随附 results 目录仅含以往已登记资料，未运行新的实验。06～57 是设计编号。无新训练器、消融程序或提交脚本。
""".encode()
docs['SHA256SUMS']=''.join(hashlib.sha256(blob).hexdigest()+'  '+name+'\n'for name,blob in sorted(docs.items())).encode()
with ZipFile(dst,'w',ZIP_DEFLATED,compresslevel=6) as zz:
 for n,v in sorted(docs.items()):zz.writestr(n,v)
with ZipFile(dst) as zz:
 assert zz.testzip()is None
 for x,y in docs.items():assert zz.read(x)==y
 print(len(docs),'verified',dst.name,dst.stat().st_size,sha(dst))
