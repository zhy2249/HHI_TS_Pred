from pathlib import Path as P
import hashlib,json,re,sys
p=P('tests')
text=P('note_first.md').read_text()
get=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
def tab(c):
 return json.loads((p/(c+'.json')).read_text())
cases=[('RA 41','ra'),('LB 2','lb'),('LB 9','small')]
text+="""
## 结果

两套主窗口均通过组 0、1、2、3 的原生编解码。所有输出的逐帧 MD5 与逐样本重建一致。完整文件字节数含参数集、SEI 哈希和封装，表内用“对照 → 交付”表示。组 0 的对照是重训练 Current，其余各组对照为指定原包的相同宏。只用于核验身份与码流差异。

| 窗口 | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
"""
for label,c in cases:
 a=tab(c)
 values=['未测']*4
 for old,new in zip(a[::2],a[1::2]):
  assert old['group']==new['group']
  values[old['group']]=str(old['bytes'])+' → '+str(new['bytes'])
 text+='| '+label+' | '+' | '.join(values)+' |\n'
text+="""
- 宏 0 的两条完整短码流与重训练 Current 逐字节一致。LB 两帧的三个实验组和补充九帧的两个时域组均与原包各自逐字节相同，新旧解码器交叉解码通过。RA 组 2 同样不变。普通解码器和分析器都进行了重建比对。
- RA 时间层 0～5。四个宏在 CRA POC 32 独立起解，都仅输出 POC 32～40 的九帧，逐帧一致。初始 IDR 之后连续解码包含 31 张 RASL。新旧 RA 组 1、3 双向交叉读取均在 SPS 拒绝，三组间错配和宏 0 读取实验扩展也均被拒绝。三个实验解码器均可读取原始 Current。
- 在独立诊断副本记录最终组 1、3 的选图和配准，两组一致。39 张帧间图中，38 张使用时间两侧的参考，19 张选未来图为主图。POC 40 的 L0、L1 都指向 POC 32，只取一图。每组 5359 次有效运动缩放中，3476 次选 L0，1883 次选 L1。双向运动信息中有 602 次选 L1。按整数式独立复算，含 2317 次源与目标时间方向相反的情况。这里计数的是采样点调用，同一运动块可被多次读取。诊断代码未进入源码包。
- 27 项构造检查覆盖单侧和重复列表、缺失图像头、上层图、缩放、长期和跨层参考、CRA 前后的可用性、不同所属切片的索引、零分母以及路径重置等。这些检查与真实视频验证分开。
- 组 1、3 的 RA 文件大小相对原包分别变动 +1、−1 字节。单一 QP、微型裁剪和短时段不能支持 BD-rate 或复杂度结论。未测正式全帧、完整 Class B、多 QP、完整分辨率 RA、多层、多切片、丢包恢复和分辨率切换等系统性组合。保留原权重，无 RA 重训。

## 复核指纹

以下各列均使用 SHA-256。YUV 使用 10 位输出，按原有写出顺序计算整个文件。

| 窗口 | 重建 YUV |
|---|---|
"""
for label,c in cases:
 text+=f"| {label} | {chr(96)}{tab(c)[0]['yuv']}{chr(96)} |\n"
text+='| CRA 32～40 | '+chr(96)+get(p/'check3_ra/from_cra.yuv')+chr(96)+' |\n'
text+='''
| 构建 | EncoderApp | DecoderApp |
|---|---|---|
'''
for label,v in [('原始 Current','base'),('A0 组 1','orig1'),('A0 组 2','orig2'),('A0 组 3','orig3'),('交付 0','final0'),('交付 1','final1'),('交付 2','final2'),('交付 3','check3')]:
 text+='| '+label+' | '+' | '.join(chr(96)+get(P(v,'bin/release',app))+chr(96) for app in ['EncoderApp','DecoderApp'])+' |\n'
text+="""
## 脚本需求交接单

1. 轮次与源码　E10_A0_RA1，使用本页指纹对应的 source.zip，文档分支 codex/atg-e10-a0-ra。
2. 方法与顺序　宏 0、1、2、3，按页首表格核对选组、SPS 和解码日志。
3. 对照与通道　原始重训练 Current、原 A0 三组，本地复核，无服务器通道。
4. 测试矩阵　两套 HIGH 配置，QP 37，RA 裁剪 41 帧、LB 原分辨率 2 帧，各四个宏。时域组另有 LB 裁剪 9 帧。
5. 程序与产物　EncoderApp、DecoderApp、DecoderAnalyserApp。保留命令、输出摘要、哈希与随机接入核验。
6. 写表与回传　仅一致性和版本匹配，不计入正式率失真曲线。
7. 本轮验收　本地短测已完成，不提交全帧作业，无需另写批量脚本。
"""
text=text.replace('宏 0、1、2 分目录构建 EncoderApp 与 DecoderApp。','宏 0、1、2 分目录通过 CMake 构建全部默认目标。')
P('QA.md').write_text(text)
