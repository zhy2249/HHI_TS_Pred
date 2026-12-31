from twentysix import *
def gen():
 t=(lab25/'kit25.py').read_text()
 s=t[:t.index('def package():')]
 s=s.replace('twentyfive','twentysix').replace('path25/lab:path24','path26/lab:path25/lab:path24').replace('path25','path26').replace('SIR-D6-25','SIR-D6-26').replace('BASE24.md','BASE25.md').replace('HHI25','HHI26').replace('PATH25','WIDE26').replace('/Path25/ReadPath25','/Wide26/ReadWide26')
 s=s.replace('path26/lab:path26/lab','path26/lab:path25/lab')
 s=s.replace('系数幅值路径的共用预测和末端反馈','共享整数刻度与双窗口向量字典').replace('restore25','restore26').replace('verify25','verify26').replace('book25','book26').replace('draft25','draft26').replace('build25','build26').replace('replay25','replay26').replace('example25','layout26').replace('make25','make26').replace('matrix25','matrix26')
 l=s.index('`restore26.py` 从');r=s.index('## 配套')
 s=s[:l]+'''`restore26.py` 使用输入表、拟合片源汇总的二阶权重矩阵及地址重建 30 组整数表和 25 组分量码本试验，再重新构造四个实际候选。`verify26.py` 检验码字、可达范围、等价性、消融与短窗 BD-rate，计时数据由原始逐轮值重新统计。自带的训练与开发矩阵还可供 `project26.py` 复算低秩试验。原始重建和计时需另有原始输入。

'''+s[r:]
 s=s.replace('0xD6C4','0xD6D2').replace('0xD6C1 至 0xD6C3','0xD6D1、0xD6D3、0xD6D4')
 s=s[:s.index('各阶段输入沿用')]+'''各阶段输入沿用上一轮目录，另需原 BVI-DVC 历史轨迹、原码流和 44 条固定窗口轨迹。`collect26.cpp` 和 `words26.cpp` 只从训练、开发分区采集。`measure26.py` 形成低秩诊断统计，`project26.py`、`closure26.py` 与 `sweep26.cpp` 分析读出压缩及状态投影。`fixed26.py` 计算固定精度和幅度上限，`fixed26.cpp` 重放逐次舍入。`normal26.cpp` 用训练流构造权重矩阵，`origin26.py`、`palette26.py` 求解统一刻度和整数值集合。`dict26.cpp`、`palette26.cpp` 先重放展开表，`pack26.py` 紧凑编码，`core26.py` 生成原生实现。

`bvi26.py dev` 预检八条流，`audit26.py` 对比全部 25 条开发流。`seal26.py` 冻结后 `bvi26.py check` 复核 35 条流，`reviewb26.py` 汇总。`ctc26.py`、`proof26.py` 写出、核对和原生解码固定决策短窗，`rd26.py` 计算四点曲线。`clock26.py` 同核计时，`time26.py` 汇总。`layout26` 检查真实对象，`lift26.py` 检查每一通道的可达整数和。观察记录 `.obs` 与 `.words` 和原码流不随材料分发。未开始大规模视频编码。
'''
 body=t[t.index('def package():'):]
 body=body.replace('pub24','BASEPUB').replace('SIR-D6-24-materials','BASEZIP').replace('BASE24.md','BASE25.md')
 for a,b in [('pub25','pub26'),('lab25','lab26'),('tb25','tb26'),('work25','work26'),('path25','path26'),('r25/','r26/'),('SIR-D6-25','SIR-D6-26'),('tab25','tab26'),('range(25,','range(26,'),('twentyfive','twentysix'),('build25','build26'),('verify25','verify26'),('restore25','restore26'),('draft25','draft26'),('book25','book26'),('replay25','replay26'),('example25','layout26'),('make25','make26')]:body=body.replace(a,b)
 body=body.replace('BASEPUB','pub25').replace('BASEZIP','SIR-D6-25-materials').replace('74ea0dc17947909af7e6ad8a534e6661c61da5ecd2f3f3e3161ae02c9196f466',sha(pub25/'SIR-D6-25-materials.zip'))
 i=body.index(" extra+=[work26/'Stage")
 j=body.index(' path=pub26/',i)
 body=body[:i]+''' for ext in ('*.i16','*.u16','*.f64','*.u8','*.gram','*.f32','*.bin','*.pulse'):extra+=list(work26.glob(ext))
'''+body[j:]
 i=body.index("  files=['lab/");j=body.index('  for x in files:',i)
 body=body[:i]+'''  files=['lab/'+q for q in ('bank26.hpp','joined26.hpp','readout26.cpp','replay26.cpp','make26.py','audit26.py','bvi26.py')]+['work/dict.i16','work/palette.i16']+['work/'+v['model']+e for v in tab26('cards')for e in ('','.pulse')]
'''+body[j:]
 body=body.replace("  run0('path21/lab/host21.py',host)",'''  assert subprocess.check_output(['path26/work/layout26'],cwd=b,env=env)==(tb26/'layout.csv').read_bytes()
  run0('path21/lab/host21.py',host)''')
 body=body.replace("('kit','publish')","('kit','publish','maker')")
 put(lab26/'kit26.py',s+"'"*3+'\n'+body)
if __name__=='__main__':gen()
