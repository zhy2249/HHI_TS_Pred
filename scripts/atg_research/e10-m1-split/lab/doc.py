from deliver import *
from xml.etree import ElementTree as ET
savebase='feac6e50be25cab90589adca26b8fb117d8a895b'
def baseline(p):return subprocess.check_output(['git','-C',str(m),'show',savebase+':'+str(p.relative_to(m))]).decode()
def publish():
 Z.mkdir(exist_ok=True);files=[]
 def save(path,s):
  path.write_text(s.rstrip()+'\n');files.append(path)
 h=pub/'M1-FD1.md'
 s=h.read_text().replace('**结论。**','[按组单开](../results/atg_e10_mixed/fd1/across.csv) · [完整矩阵](../results/atg_e10_mixed/fd1/matrix.csv) · [等价证据](../results/atg_e10_mixed/fd1/README.md)\n\n**结论。**',1)
 save(P/'fd1_results.md',s)
 desc='''# FD1　原版三组查表拆分

[结果说明](../../../atg_e10_mixed/fd1_results.md) · [原版母模型](../streams.csv) · [MA1 各语法族](../ma1/families.csv) · [ER1 原权值对照](../er1/overview.csv)

- [重组汇总](main.csv) 与 [逐点身份](identity.csv) 覆盖 3 组 × 2 配置 × 2 条片 × 4 个 QP。三个差值列分别是七块对原完整、20 族对原完整、9 族对六项。每条原始轨迹均核对完整信令和计费码量。
- [状态检查](check.csv)、[独立解码](decode.csv)、[表归属](membership.csv)、[原有选组方式](modes.csv)。W1 的 slots 为 0～5 号校准槽对应语法族，−1 表示该点未触发。
- [三组横比](across.csv)、[带条件增量](matrix.csv)、[直接比较](direct.csv)、[逐序列曲线](curves.csv)、[逐点数据](points.csv)。固定决策，各条比较使用同一组 PSNR，按原有重训练 Current 参考点和四个 QP 的 PCHIP 复算。各配置两片等权。百分数按原始数值登记。
- [每族实际调用](work.csv)。单开时间沿用 [ER1 的原版程序](../er1/timing.csv)，Q 及未发布的复合关断未登记原生时间。此处按已发布 R0 身份恢复的范围有 ALL、SIX、N1～N6。Q 沿用跨组逻辑对照。noN 表示完整模型关闭 N，lessN 表示六项关闭 N，按等长标识计费，未生成新原生身份。
'''
 save(Z/'README.md',desc)
 for p in sorted(tables.glob('*.csv')):
  f=Z/p.name;shutil.copyfile(p,f);files.append(f)
 q=d/'TS_Predictor_Results_Ledger.md'
 lines=['## 2026-12-27 · FD1 三组原表按族拆解复核','','BQMall、Johnny，LB_HIGH 32 帧，RA_HIGH 33 帧，QP 22/27/32/37。三组各 16 点均恢复 M1 原始文件。完整及六项合开 96 条独立解码、3,120 帧重建一致。[逐点与对照](results/atg_e10_mixed/fd1/README.md)','','| 模型 | 配置 | 重组方式 | 参考 | Y | U | V | 6∶1∶1 |','|---|---|---|---|---:|---:|---:|---:|']
 for a in read('direct'):
  if a['trial']in('JOIN7','SIX') and a['reference']=='Current':lines.append('| '+' | '.join([a['model'],a['cfg'],a['trial'],'Current',*[label(a[f])for f in fields]])+' |')
 text=baseline(q);target='## 2026-12-27 · NL1';assert target in text;save(q,text.replace(target,'\n'.join(lines)+'\n\n'+target,1))
 for f,where,new in [(d/'README.md','- 2026-12-27 · [六族查表','- 2026-12-27 · [三组原查表版按语法拆分与等价复核](atg_e10_mixed/fd1_results.md) · [原版结果](results/atg_e10_mixed/fd1/README.md)'),(P/'README.md','2026-12-27 · [六族总版','2026-12-27 · [FD1 原三组逐表拆解](fd1_results.md) · [原表开关与结果](../results/atg_e10_mixed/fd1/README.md)'),(d/'results/README.md','- 2026-12-27 · [N 系列 358','- 2026-12-27 · [FD1 原三组按语法拆分复核](atg_e10_mixed/fd1/README.md)'),(R/'README.md','2026-12-27 · [NL1、NL4','2026-12-27 · [FD1 原三组分支和完整恢复](fd1/README.md)')]:
  text=baseline(f);assert where in text;save(f,text.replace(where,new+'\n\n'+where,1))
 for f in files:
  if f.parent==Z or f.name=='fd1_results.md':
   text=f.read_text()
   assert not re.search(r'/mnt/|/home/|[A-Za-z]:\\|api[_-]?key\s*=|password\s*=',text,re.I)
   if f.suffix=='.md':
    for src in re.findall(r'\]\(([^)]+)\)',text):assert (f.parent/src).is_file(),src
 put(root/'log/allow','\n'.join(str(p.relative_to(m))for p in sorted(files))+'\n')
 print('docs',len(files))
def pack():
 for f in tables.glob('*.csv'):shutil.copyfile(f,dst/f.name)
 for k in ('families','protocol'):
  v=docs('ma1/'+k);write(dst/('ma1_'+k+'.csv'),[q for q in v if q.get('stage','frozen')=='frozen'])
 shutil.copyfile(meta/'catalog.csv',dst/'catalog.csv')
 put(pub/'README.md','''# FD1　M1 原三组等价核验

先读 M1-FD1.md 或 M1-FD1.xlsx。csv 包含逐点和直接比较。以 case 和 group 关联。矩阵的 dec_pct 是 ER1 原程序对 Current 的 CPU 比，单开并未去掉公共采集。单个测点的等价性见 identity.csv 与 decode.csv。Q 独立于九个核心语法族。单开和删项控制按实际原始计费基准分别积分。非原生范围只作离线研究。

tools/ 是本次拆分和回放工具，check.py 可以独立检查输出数据，无需输入码流。本地重放程序沿用 e10-ma1、e10-st2、e10-r0123、e10-mixed 配套目录和已有事件轨迹，尚需原始码流、输入清单及工具链。未附视频和原始码流。编译参数见 tools/gcc.cmd，用 split.cpp 与 Model.cpp 构建。三组已有原权值语法控制见 modes.csv，使用原 ER1-R1-source.zip 时务必将 JVET_BJUT_ER_REFERENCE 设置为 0。Q 没有新增发布开关。
''')
 with zipfile.ZipFile(pub/'M1-FD1.xlsx')as z:
  assert not z.testzip()
  tabs=[r.get('name')for r in ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')]
  for i,n in enumerate(tabs,1):
   w=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%i));row=w.find('{*}sheetData')
   assert not list(w.iterfind('.//{*}f')) and len(set(len(x)for x in row[2:]))==1
   print(n,len(row)-3,end=' ')
 print()
 pick=[(str(v.relative_to(pub)),v)for v in pub.rglob('*')if v.is_file()and v.suffix in ('.py','.md','.xlsx','.csv')]+[('tools/'+v.name,v)for v in lab.glob('*')if v.is_file()and v.name!='doc.py']+[('metadata/'+v.name,v)for v in meta.glob('*.txt')]+[('metadata/spec'+str(g),meta/f'spec{g}')for g in [1,2,3]]+[('ledger/'+f.name,f)for f in (root/'ledger').glob('*.py')]
 put(pub/'SHA256SUMS',''.join(sha(v)+'  '+n+'\n'for n,v in pick))
 with zipfile.ZipFile(pub/'M1-FD1.zip','w',zipfile.ZIP_DEFLATED)as z:
  for n,v in pick+[('SHA256SUMS',pub/'SHA256SUMS')]:z.write(v,n)
 with zipfile.ZipFile(pub/'M1-FD1.zip')as z:assert not z.testzip()
if __name__=='__main__':publish();pack()

