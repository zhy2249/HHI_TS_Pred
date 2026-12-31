from thirtyone import *
import zipfile,tempfile
readme=r'''# SIR-D6-31　同步在线更新的三个小模型

先读 release/SIR-D6-31.md。无需安装 HHI 即可编译独立示例，并从随包的逐点结果复核统计。

```bash
sha256sum --quiet -c SHA256SUMS
g++ -O2 -std=c++17 lab/example31.cpp -o demo
./demo
python3 lab/verify31.py
```

示例验证三个初始为空的预测器以及整数算术读写，两端同样获得公共条件。合成数据仅用于正确性检查。真实视频的测量结果来自随附 HHI 解码改动和既有 BVI-DVC 短流。当前包不含视频、原始码流、轨迹、已链接程序、私有 HHI 全工程或任何预训练的新增权值。

## 文件

- lab/single31.hpp 定义分组、概率行计算与更新，lab/plain31.hpp 是三版读出、写入的公共核心。lab/writer.inc 与 lab/read.inc 是算术写入、读取实现。
- lab/codec31.py 和各程序目录下的 C++ 源文件给出实际原生接入。lab/thirtyone.py 为独立包打包时提供的小型兼容接口，代替研究工程的文件辅助模块。三个程序原有参数保持在默认值，SPS 只用于识别需要的算法。
- lab/write31.cpp 是定路径写入器，使用 Linux 下给定格式的轨迹和分段清单。附最小头文件供独立构建。筛选程序可用 -fopenmp 编译。其结构消融可查旧语法类别，三个候选只用编号比较。原始研究采集与视频封装脚本需要配套项目，保留在本地实验目录。
- tables/ 中 select 是 4 个开发片源，check 是 6 个历史复核片源。actual 是实际码量和重建记录，fee_roll 是按片源等权的汇总，pilot_time 是四点计时明细。可由 lab/verify31.py 独立复算。
- 需要完整 Linux HHI 参考程序时，在匹配的 NJ3-Q2 构建目录基础上执行下列命令。HHI31 指向已构建参考工程。若校验链接哈希，D6_BUILD_PATH 应为原实验的 sir-d6/path31 路径并保持同一参考编译器、库和工程路径。三个读者只接受自己的实验码流。

```bash
g++ -O3 -std=c++17 lab/write31.cpp -o writer
python3 lab/codec31.py "$HHI31"
work/Pair31/ReadPair31 -b "$PAIR31_STREAM" --SEIDecodedPictureHash=1
```

独立示例从零启动的实际对象仅 148、580、1156 B。对应的 144、576、1152 B 是权值部分。主程序通过普通语法路径取得额外观测，不能用这个数代替整个编解码器的内存。
'''
compat=r'''import csv,hashlib,os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent.parent
lab31=root/'lab'
work31=root/'work'
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def put(f,data):f.write_text(data)
def tab31(k):
 with (root/'tables'/(k+'.csv')).open()as f:return list(csv.DictReader(f))
def save31(k,rows):
 assert tab31(k)==[{a:str(b)for a,b in v.items()}for v in rows]
'''
def package():
 path=pub31/'SIR-D6-31-kit.zip';data={'README.md':readme.encode(),'lab/thirtyone.py':compat.encode()}
 def add(file,key=None):data[key or str(file.relative_to(r31))]=file.read_bytes()
 for name in ('single31.hpp','plain31.hpp','state31.hpp','single31.cpp','review31.cpp','screen31.cpp','write31.cpp','example31.cpp','verify31.py','codec31.py','paper31.py'):add(lab31/name)
 for name in ('writer.inc','read.inc'):add(root/'path2/lab'/name,'lab/'+name)
 for f in tb31.glob('*.csv'):add(f)
 for k in ('small','valid','few','plan','fields'):add(work31/(k+'.txt'))
 for n in ('Tiny31','Pair31','Quad31'):
  for q in (work31/n).glob('*.cpp'):add(q)
 for f in pub31.iterdir():
  if f.suffix in ('.md','.json','.xlsx'):add(f)
 a=(lab/'trace.hpp').read_text().split('inline double p0')[0];b=(lab/'extra.hpp').read_text().split('struct Extra')[1].split('inline int fold')[0]
 a+=(lab/'fields.hpp').read_text().replace('#pragma once','')+'\nstruct Extra'+b
 a+='\ninline int which(const Event&e){return e.role==31?0:e.role>=13&&e.role<=16?1:-1;}\n'
 a+='''inline double price[513][2];
inline void setup(){for(int k=0;k<=512;k++){double p=(k==512?.5:(k+.5)/512);price[k][0]=-log2(1-p);price[k][1]=-log2(p);}}
'''
 a+='''#include <omp.h>
namespace p5{
inline void save5(const string&name,const void*ptr,size_t n){
 ofstream f(name,ios::binary);f.write((const char*)ptr,n);f.close();assert(f);
}}
inline vector<Meta> files(string part){
 ifstream in("work/"+part+".txt");vector<Meta> v;Meta m;while(m.next(in))v.push_back(m);assert(!v.empty());return v;
}
'''
 a+=(d5/'meta/family.h').read_text().replace('#pragma once','')+'\n'
 data['lab/extra.hpp']=b'#pragma once\n#include "measure18.hpp"\n'
 a+='\nstruct Measure{'+(lab18/'measure18.hpp').read_text().split('struct Measure{',1)[1]
 data['lab/measure18.hpp']=a.encode()
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as dst:
  for key,v in data.items():
   assert not re.search(rb'/home/|/mnt/|/tmp/|BEGIN (?:EC |RSA |OPENSSH )?PRIVATE KEY',v),key
   dst.writestr(key,v)
  dst.writestr('SHA256SUMS',''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n'for k,v in data.items()))
 with path.open('rb')as f:os.fsync(f.fileno())
 print('packed',len(data),path.stat().st_size,sha(path),flush=True)
 return path
def test(path):
 with tempfile.TemporaryDirectory(dir=work31)as tmp:
  b=Path(tmp)
  with zipfile.ZipFile(path)as z:assert z.testzip()is None;z.extractall(b)
  def run(*args):
   env=dict(os.environ,D6_BUILD_PATH=str(r31),PYTHONPATH='');subprocess.run(list(args),cwd=b,check=True,env=env)
  run('sha256sum','--quiet','-c','SHA256SUMS')
  run('g++','-O2','-std=c++17','lab/example31.cpp','-o','demo')
  run('./demo')
  run('g++','-O3','-std=c++17','lab/write31.cpp','-o','writer')
  for file in ['single31','review31','screen31']:
   run('g++','-O3','-std=c++17','-fopenmp','lab/'+file+'.cpp','-o',file)
  run('python3','lab/verify31.py');run('python3','lab/paper31.py')
  assert sha(b/'release/SIR-D6-31.md')==sha(pub31/'SIR-D6-31.md')
  run('python3','lab/codec31.py',p/'e10-q2/HHI')
  for n in ('Tiny31','Pair31','Quad31'):
   for f in (work31/n).glob('*.cpp'):assert sha(f)==sha(b/'work'/n/f.name)
   assert sha(b/'work'/n/('Read'+n))==sha(work31/n/('Read'+n))
  print('built three matching HHI decoders, demo and standalone writer')
if __name__=='__main__':test(package())
