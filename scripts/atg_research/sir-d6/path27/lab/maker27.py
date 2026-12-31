from twentyseven import *
def gen():
 t=(lab26/'kit26.py').read_text()
 lead=t[:t.index('`restore26.py` 使用输入表')]
 lead=lead.replace('26','27').replace('twentysix','twentyseven').replace('BASE25','BASE26').replace('path27/lab:path25','path27/lab:path26/lab:path25').replace('共享整数刻度与双窗口向量字典','按未来代价共享读写参数')
 lead+=r'''`restore27.py` 从训练得到的轨迹二次型、梯度和投影统计恢复配对写回、受限的读出选择、整流共享参数和四个紧凑程序所用模型。`verify27.py` 检查可达性、权值与窗口还原、机制对照、留出和四点结果、计时及记录间的一致性。独立复算不重新读取视频。完整重测需要另有原轨迹、原码流、程序和构建环境。

## 在配套 HHI 上构建

另需 NJ3-Q2 实验 567 的 HHI 源码与同一编译配置的库，HHI27 指向该 HHI 目录。原系统使用 x86-64、AVX2、BMI2 和小端整数。若需在同一主机比较可执行文件指纹，可用 D6_BUILD_PATH 把解压路径映射回原 sir-d6 编译根。

```bash
python3 path21/lab/host21.py "$HHI27"
python3 path21/lab/make21.py "$HHI27"
python3 path21/lab/package21.py gen
python3 path21/lab/package21.py "$HHI27"
python3 path27/lab/make27.py "$HHI27"
path27/work/Joint27/ReadJoint27 -b "$JOINT27_BIN" --SEIDecodedPictureHash=1
```

对应程序只读匹配身份。Twin27、Cell27、Joint27、Pair27 分别使用 0xD6E1、0xD6E2、0xD6E3、0xD6E4。恢复基线要用原重训练 Current 的原程序和码流。配套原型覆盖整数写入、独立回读和原生解码，未修改编码搜索器。验证以上命令还需对应的外部测试码流。

## 原始输入与诊断

1. BVI-DVC 训练、开发、留出分别使用 19/77、4/25、6/35 个片源与流。`setids27.py` 提取参考上下文范围，`mark27.cpp` 核对状态可达性。`factor27.cpp` 及 `factor27.py` 执行反事实状态干预及汇总，`metric27.cpp` 记录按历史位置的样本二次型。`frame27.py` 核对并分层统计。
2. `actor27.py`、`trial27.py`、`refine27.py` 拟合首批码本及读出选择，`trial27.cpp` 进行展开参数重放。`adjoint27.cpp` 求训练集误差梯度，`correct27.py`、`tune27.py`、`trust27.py` 生成校正及其对照。`cross27.py` 和生成的原型核对不同编号之间的叠加。`system27.py` 从 `system27.cpp` 的管道构造共享方程，`joint27.py`、`pair27.py` 产生联合参数，后者使用 `pair27.cpp` 验证。原训练阶段的逐事件轨迹和原视频均不随材料分发。
3. `pack27.py`、`core27.py`、`emit27.py` 生成紧凑文件和程序源码。`expand27.py` 独立还原每个地址对应的读出、两个真值分支和每一通道。`example27.cpp` 复算已有开发流的实际例子。`layout27.cpp` 核验模型与对象大小。
4. `bvi27.py dev` 与 `audit27.py` 作开发预检。`seal27.py` 冻结，`bvi27.py check` 复核旧数据，`reviewb27.py` 汇总。`ctc27.py` 和 `proof27.py` 处理 44 个既有短窗。`rd27.py` 调用项目四点函数。`clock27.py`、`time27.py` 使用预定六点。没有全帧、服务器或 DQ8 操作。
'''
 body=t[t.index('def package():'):]
 body=body.replace("pub25/'SIR-D6-25-materials.zip'","OLDZIP").replace('BASE25.md','OLDREADME').replace('26','27').replace('OLDZIP',"pub26/'SIR-D6-26-materials.zip'").replace('OLDREADME','BASE26.md').replace('twentysix','twentyseven')
 x=body.index(' assert sha(base)');j=body.index(' extra=[',x)
 body=body[:x]+" assert sha(base)=='f0391ba8ff1e81c2da117774c33c3b611765a2c6e9b606c1622ddf38718dc486'\n"+body[j:]
 x=body.index(' for ext in');j=body.index(' path=pub',x)
 body=body[:x]+""" for ext in ('*.i16','*.moment','*.f64','*.npz','*.blob','*.bin','*.pulse'):extra+=list(work27.glob(ext))
"""+body[j:]
 x=body.index('  files=[');j=body.index('  for x in files:',x)
 body=body[:x]+"""  files=['lab/'+q for q in ('bank27.hpp','joined27.hpp','readout27.cpp','replay27.cpp','make27.py','audit27.py','bvi27.py','pair27.cpp','pair27.hpp')]+['work/'+k for k in ('joint.npz','trust.npz','trust.i16','reduced.npz','reduced.i16','pair.i16')]+['work/'+v['model']+e for v in tab27('cards')for e in ('','.pulse')]
"""+body[j:]
 s=lead+"'"*3+'\n'+body
 compile(s,'kit27.py','exec');put(lab27/'kit27.py',s)
if __name__=='__main__':gen()
