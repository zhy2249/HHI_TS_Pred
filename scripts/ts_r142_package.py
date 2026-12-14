#!/usr/bin/env python3
"""Create a local, source-only handoff with the checked short-window measurements."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

from ts_durable_result import sync_files,publish_text
from ts_r20_window import sha
from ts_r85_point import load
from ts_r142_macro import RESULT,REV,BASE
from ts_r142_delivery import CURRENT

README="""# R142 短窗候选

以重训练 Current 为正式参考，R82 为低延迟对照。实验源码提交 {revision}。补丁只含 source，已设置 JVET_BJUT_TS_R142=1。编码器、解码器使用同一补丁。无额外 RDOQ 或逐块开关，RA 复用既有 SPS 8 位版本字段发送 142，LB 保持 82。仍使用原实验的单切片、单 tile、4:2:0、关闭 WPP 条件。此实验语法需要配套解码器。

## 选择一个基础版本

- Current {current} 使用 R142-on-from-Current.patch。已核验上级分支 {parent} 的 source 树也与这个基础相同。
- R82 {base} 使用 R142-on-from-R82.patch。

两者等价，只选一个。先在独立的干净副本验证基础源码。包内 SHA256SUMS 覆盖两个补丁和全部表格。在解压目录运行 sha256sum -c SHA256SUMS 可以核对。

下面示例从 Current 基础开始，在工程根目录运行，解压目录命名为 R142。R82 基础应使用对应的另一个补丁名。

    git apply --check R142/R142-on-from-Current.patch
    git apply R142/R142-on-from-Current.patch
    cmake -S . -B build
    cmake --build build --target EncoderApp DecoderApp --parallel 1

使用干净环境，清除 TS_R82_MODE、TS_R48_MODE、TS_R66_MODE、TS_R69_MODE 和其它旧 TS 覆盖。TS_R82_MODE=7 会显式选择 R82。正常 RA 应显示 TS R142 encoder compiled=1 enabled=1，LB 应显示 enabled=0 且 R82 mask=7。默认 CMake 的 LTO 构建已通过 52 个短窗的解码和一次完整短窗编码复核。时间比使用同一非插桩构建分别对比启用状态与 TS_R82_MODE=0，关闭时控制码流与 Current 匹配。

## 本地验证范围

LBeu 每次 32 帧，RAeu 每次 33 帧，另有两处 65 帧单点。每个完整窗口均为 QP 22、27、32、37。对 Y、U、V 分别做同质量 PCHIP 积分后取 (6Y+U+V)/8，按序列等权。负值表示节省码率。

- RA C 四条为 {ra:.5f}%，匹配的 LB C 四条为 {lc:.5f}%，LB C/E 七条为 {ce:.5f}%。四条 C 中两条提供拟合样本。R142 在所测 LB 保持 R82 码流。
- RA A/B/C 和 LB B/C/E 尚未覆盖完整。B 仅有辅助点，A 未测，D 不计入。没有运行全帧测试，以上数值只表示对应短窗。
- 编码 CPU 时间比 {enc:.3f}%，限 BQMall 256 QP37 RA 33 帧。两个物理核同时测量，交换角色后按两轮比值的几何平均报告。另列背景负载有变化的串行对照。C 类 33 帧解码累计 CPU 比 {dec:.3f}%。不同序列和点位有波动。时间比按 100×候选/对照。
- 19 个 RA 短窗按固定 Current 搜索决策重写并独立解码。另有 BQMall 和 RaceHorsesC 各一次正常搜索的配对核验。LB 33 个 32 帧窗口按冻结码流核对，BQMall 和 Johnny 另做正常编码。

results/groups.csv 是分类和完整性。results/matched.csv 对齐 C 类序列。results/points.csv 是各 RA 窗相对 Current 的位差与价格预测，extra 列为对 R136 的增量。results/normal.csv 只统计两个正常写端。results/time.csv 汇总各长度和类别，空白均值表示测量未齐。逐 QP 质量坐标分别在 results/ra33.csv 和 results/lb32.csv。指标与版本身份以配套工作树的 docs/experiments/TS_Predictor_R141_R142_Mix.md、TS_Decoder_RD_Recovery.md 及签收记录为准。
"""


def pack(patches,summary,dst):
    info=load(RESULT/'enabled_patches.json')
    src=load(summary/'identity.json')
    evidence=load(RESULT/'macro/identity.json')
    if (info!=load(patches/'identity.json') or src['implementation']!=REV or src['current']!=CURRENT or
        src['frozen']!=BASE or info['active_header_sha256']!=evidence['header'] or src['windows']!=19):
        raise ValueError('wrong delivery baseline')
    files={}
    for p in info['patches'].values():
        if p['verified']!=info['enabled_tree'] or sha(patches/p['path'])!=p['sha256']:
            raise ValueError('wrong patch')
        files[p['path']]=(patches/p['path']).read_bytes()
    files['identity.json']=(patches/'identity.json').read_bytes()
    for filename,digest in src['tables'].items():
        if sha(summary/filename)!=digest:raise ValueError('changed table')
        files['results/'+filename]=(summary/filename).read_bytes()
    for name,path in (('ra33.csv','fixed_c16/knots.csv'),('lb32.csv','../r114_budget/lb_ce7/points.csv'),
                      ('ra33_b.csv','cactus37/knots.csv'),('mall65.csv','mall65/knots.csv'),
                      ('party65.csv','party65/knots.csv'),('coverage.csv','cohort_c16_b1/coverage.csv'),
                      ('effects.csv','attribution_c16/effects.csv'),('stress.csv','stress_fixed_c16/scenarios.csv'),
                      ('crossed.csv','cross_a26c/pairs.csv'),('decoder_c.csv','timed_c16_a26c/sequences.csv'),
                      ('decoder_first.csv','dec_d14a/points.csv'),('decoder_last.csv','dec_a26c_last/points.csv'),
                      ('lb_normal.csv','lb_normal/points.csv')):
        files['results/'+name]=(RESULT/path).read_bytes()
    files['results/identity.json']=(summary/'identity.json').read_bytes()
    def table(filename):
        return list(csv.DictReader(io.StringIO(files['results/'+filename].decode())))
    g={(p['mode'],p['classes']):p for p in table('groups.csv')}
    if g['RA','ABC']['weighted'] or g['LB','BCE']['weighted']:raise ValueError('unexpected official estimate')
    t={(p['kind'],p['group'],int(p['frames'])):p for p in table('time.csv')}
    files['README.md']=README.format(revision=REV,current=CURRENT,base=BASE,parent=info['tested_parent_commit'],
        ra=float(g['RA','C']['weighted']),lc=float(g['LB','C']['weighted']),ce=float(g['LB','CE']['weighted']),
        enc=float(t['encoder','C',33]['cpu_ratio']),dec=float(t['decoder','C',33]['cpu_ratio'])).encode()
    files['SHA256SUMS']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(files.items())).encode()
    with zipfile.ZipFile(dst,'x') as z:
        for name,v in sorted(files.items()):
            entry=zipfile.ZipInfo('R142/'+name,(2026,12,14,0,0,0))
            entry.external_attr=0o100644<<16
            z.writestr(entry,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    sync_files([dst])
    with zipfile.ZipFile(dst) as z:
        if z.testzip() is not None or any(z.read('R142/'+k)!=v for k,v in files.items()):
            raise ValueError('archive verification failed')
    publish_text(dst.with_suffix('.sha256'),sha(dst)+'  '+dst.name+'\n')
    print(dst.name,len(files),sha(dst))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('patches','summary','dst'):p.add_argument('--'+key,required=True,type=Path)
    a=p.parse_args()
    pack(a.patches.resolve(),a.summary.resolve(),a.dst.resolve())
