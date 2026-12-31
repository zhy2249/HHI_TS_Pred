from report import *
from xml.etree import ElementTree as et
from zipfile import ZipFile
import report,book,packdata
def eqreport():
 z=get('timing_opt');rank=idx(z,'trial','ref','cfg');raw=get('cpu_opt')
 assert len(raw)==400
 def pair(a,b):
  return '、'.join(pc(rank[a,b,c]['pct'],2)for c in cfgs)
 rows0=[]
 for name in ['R-45','S-45','M-45']:
  before=[x['pct']for x in get('timing_main') if x['trial']==name and x['ref']=='R-45']
  for c in cfgs:
   t=rank[name,'Current',c];r=rank.get((name,'R-45',c),{})
   rows0.append([name,c,pc(t['pct'],2),pc(r.get('pct'),2),pc(r.get('low'),2),pc(r.get('high'),2)])
 alt=grid('版本 配置 时间比Current 时间比等价原表 最低轮比原表 最高轮比原表',rows0)
 mflag={k:sum(1 for u in raw if u['name']==k)for k in ['Current','R-45','S-45','M-45']}
 assert mflag=={'Current':96,'S-45':112,'M-45':96,'R-45':96}
 eqrate=pair('S-45','R-45');mrate=pair('M-45','R-45')
 wins=[n for n in ['S-45','M-45']if max(float(rank[n,'R-45',c]['pct'])for c in cfgs)<=100]
 if wins:e='等价实现中，'+'、'.join(wins)+' 两个配置的时间点估计都未超过同批 R-45。仍需结合轮间波动判断。'
 else:e='两种候选在 LB 的均值均略高于同批 R-45。'
 a='''### 等价实现另批复测

N5-S 的四条路径只有一处倍率取决于当前任务，N5-M 有三处倍率和一项地址依赖任务。在额外的两文件补丁中，分别将四段代码合成一段。S 的第七张表用 1＋[任务≥3]，M 的任务相关地址保留原比较。对 24、30、54 三个模式统一复用已有语法族号，先跳过非 N4/N5 的常规位。未动公共滤波、量化或重建。表数、任务映射、查表次数、概率和码流标识不变。

原配置与等价实现分批运行。等价实现重新编译相关对象并与本轮其余对象链接，验证默认 LB 编码码流和重建逐字节一致，验证 LB、RA 的默认解码小样重建。对三个组合及 Current 在主窗同核交替六轮，每点先用 S-45 预热，合计 400 次。各模式读取原短窗码流，逐帧 MD5 核对。对相同程序内的 R-45 直接比较，避免用不同批次的机器状态声称绝对提速。

'''+alt+'\n\n等价实现中 S-45 对原表的 LB、RA 时间分别为 '+eqrate+'，M-45 为 '+mrate+'。'+e+'该补丁用于复核。独立交付的主工程保留第一批通用路径和全模式验证记录。'
 put(root/'work/extra.md',a)
def checks():
 ref=idx(get('files'),'file')
 with ZipFile(release/'source.zip')as a,ZipFile(release/'NJ3-HHI.zip')as b,ZipFile(release/'NJ3-training.zip')as c:
  assert not a.testzip()and not b.testzip()and not c.testzip()
  assert len(a.namelist())==324 and all(x.startswith('source/')for x in a.namelist())
  for x in a.namelist():
   q=a.read(x);assert q==b.read('HHI/'+x)and hashlib.sha256(q).hexdigest()==ref[x,]['delivered']
  assert c.read('reproduce.py')==(lab/'reproduce.py').read_bytes()
  for x in ('links','modes','banks'):assert b.read('HHI/NJ3-'+x+'.csv')==(tables/(x+'.csv')).read_bytes()
  for val in b.namelist():
   assert not any(t in val for t in ['.git','keystore','.pem','.yuv','.bin'])
 with ZipFile(release/'NJ3.xlsx')as w:
  assert not w.testzip()
  n=0
  for k in w.namelist():
   tree=et.fromstring(w.read(k))
   if k.startswith('xl/worksheets/'):
    n+=1;assert len(tree.findall('.//{*}row'))>=4
    assert not tree.findall('.//{*}f')
    if n==1:
     assert len(tree.findall('.//{*}row'))==3+len(book.focus)
     for i,t in enumerate(tree.findall('.//{*}row')[3:]):
      a=t.findall('{*}c');assert ''.join(a[0].itertext())==book.focus[i]
      if book.focus[i]=='S-45':
       assert abs(float(a[4].find('{*}v').text)*100+.25165997936517837)<1e-11
  assert n==14
 for k in ['guard','merged-build']:assert (tables/(k+'.json')).is_file()
 assert sum(int(q['n'])for q in get('proof'))==26496
 assert sum(int(q['hits'])for q in get('proof'))==1632
 assert len(get('native'))==8
 assert all(t['matched']=='1' for t in get('collector_check'))
 assert '待核验'not in (release/'NJ3.md').read_text()
 log('delivery OK')
def create():
 clean=get('rebuild');assert len(clean)==6
 matches=sum(x['original']==x['rebuild'] for x in clean)
 put(root/'work/build.md',f'独立工程包 NJ3-HHI.zip 与仅源码包 source.zip 已分别解压到空目录，核对全部 324 个源码文件的路径和 SHA-256。后者需同版本 HHI 宿主。由前者用 `HHI_JOBS=4 make -j` 重新构建，六个程序均构建通过。异目录重建后 {6-matches} 个可执行文件的 SHA-256 有变化。原程序均包含编译目录的绝对路径，不能仅凭指纹确定全部差异。程序指纹见 rebuild.csv，性能计时使用原构建。重新运行默认模式 LB 5 帧，编码码流和重建与本轮原构建逐字节一致。独立解码器通过 LB 5 帧和 RA 41 帧重建核验，分析器通过 LB 核验。')
 prepare();eqreport();report.build();book.make()
 f0=['source.zip','NJ3-HHI.zip','NJ3-training.zip','NJ3-eq.zip']
 write(tables/'packages.csv',[dict(name=f,bytes=(release/f).stat().st_size,sha256=sha(release/f))for f in f0])
 checks()
 packdata.collect()
 put(release/'SHA256SUMS',''.join(sha(release/f)+'  '+f+'\n'for f in f0+['Handoff.md','NJ3.md','NJ3.xlsx','NJ3-results.zip']))
if __name__=='__main__':create()
