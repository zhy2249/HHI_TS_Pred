from study import *
from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
import subprocess
name=O/'E10-M1-ST1-design.zip'
path=S.parent/'standalone.md'
body=path.read_text()
docs={str(d.relative_to(D)):d.read_bytes()for d in S.glob('*.csv')}
for d in [C/'catalog.csv',C/'partition.csv',A/'A0_standalone_review.csv',A/'A0_curves.csv',A/'A0_points.csv',A/'A0_qp.csv',A/'A0_decoded.csv',A/'A0_means.csv',A/'identity.json',C/'summary.csv']:
 docs[str(d.relative_to(D))]=d.read_bytes()
text=body.replace('[原 M1 方案](README.md)','[M1 交付组三组历史汇总](../results/atg_e10_mixed/summary.csv)').replace('[A0 方法和限制](../atg_e10/01_sources.md)','[A0 原始单项逐点记录](../results/atg_e10_20261217/A0/A0_points.csv)')
docs[str(path.relative_to(D))]=text.encode()
for x in re.findall(r'\]\(([^)]+)\)',text):
 assert str((path.parent/x).resolve().relative_to(D))in docs,x
f=O/'E10-M1-ST1.xlsx';docs[f.name]=f.read_bytes()
docs['README.md']="""# E10-M1-ST1   单项工具对重训练 Current
[设计和交接](atg_e10_mixed/standalone.md) · [独立工具表](atg_e10_mixed/standalone/tools.csv) · [Excel](E10-M1-ST1.xlsx)

文档提交 f1712c7。每个候选独立对同一 Current 基线。首批测 01～07，补充 08～12。黄色输入区留给将来的 ST1 实测，时间按秒填写，分量 BD-rate 填带百分号数值。请使用同一工具四点直接比较。results 仅收录历史数据和复算，M1 的三组联合成绩与 A0 的旧条件树记录均不能代替 ST1 收益。新编号、宏和身份处于设计阶段。无新编码和训练。
""".encode()
docs['SHA256SUMS']=''.join(hashlib.sha256(y).hexdigest()+'  '+x+'\n'for x,y in sorted(docs.items())).encode()
with ZipFile(name,'w',ZIP_DEFLATED,compresslevel=6)as z:
 for n,v in sorted(docs.items()):z.writestr(n,v)
with ZipFile(name)as z:
 assert z.testzip()==None and all(z.read(n)==v for n,v in docs.items())
 print(name.name,name.stat().st_size,len(docs),sha(name))
