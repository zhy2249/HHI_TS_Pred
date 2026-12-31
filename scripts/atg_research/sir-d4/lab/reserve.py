from base import *
def stash():
 d=root/'reserve';d.mkdir(exist_ok=True)
 out=[]
 for n in [1,2,3]:
  folder=p/('sir-d'+str(n))/'release'
  for line in (folder/'SHA256SUMS').read_text().splitlines():
   digest,f=line.split('  ',1);x=folder/f;assert sha(x)==digest
   out.append(dict(file=f,sha256=digest,size=x.stat().st_size))
  for file in ['.md','.xlsx']:
   x=folder/('SIR-D'+str(n)+file);shutil.copyfile(x,d/x.name)
 for name in ['SIR-567-comparison.xlsx','SIR-567-weight-tables.xlsx']:
  path=p/name;shutil.copyfile(path,d/name)
  out.append(dict(file=name,sha256=sha(path),size=path.stat().st_size))
 save(d/'index.csv',out)
 for file in d.iterdir():
  if file.name!='index.csv':assert sha(file)==idx(out,'file')[file.name,]['sha256']
 write(d/'README.md','''# 待后续复用的存储研究

本轮固定 567，以下优化不叠加到新增节码。index.csv 为前期原件指纹。旧版三个大复核包留在相应 sir-d1 至 sir-d3 的 release 下，未搬动。随附历史报告、工作簿和两个专项汇总。

| 可复用结果 | 已知数值和边界 |
|---|---|
| 567 | 292 张四位、62 张八位权值表，共 13,312 B。D3 的同口径含控制布局 22,296 B |
| SIR-D1 | 多读者共同历史与分龄遗忘。D4-P 主控和字典合计 6,004 B，可释放旧权值 480 B。历史候选 D4-P 与本轮 SIR-D4 无关 |
| SIR-D2 | H25 单级主表 7,643 B，含控制 14,993 B。共享版字典 640 B，另需 3,914 B 选择编号，二级读须独立计价。X14 省去主表却加重布尔运算 |
| SIR-D3 | D3-F 主权值 11,686 B，加校准数值 90 B，整版含控制 20,419 B。D3-M 的合并索引规则不新增权值表 |

后续若约束存储，先分别计入主权值、字典索引、解析系数、控制、持久状态和端口复制。不要将局部分支的降幅外推为整机时间收益。
''')
if __name__=='__main__':stash()
