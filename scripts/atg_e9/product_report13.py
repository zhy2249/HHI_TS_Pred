from publish13 import *
def collect():
    tmp=r/'products13';folder=part/'integer'
    path=r/'clocks/product13'
    a=check_clock(path)
    for name in ('all.csv','means.csv','points.csv','meta.json'):cp(path/name,folder/name)
    for name in ('proofs.csv','changes.csv'):cp(tmp/name,folder/name)
    ids={i:json.loads((tmp/i/'identity.json').read_text())for i in ('ref','product')}
    for nm,z in ids.items():
        assert z['bin']==sha(tmp/nm/'DecoderApp')and z['source']==sha(tmp/nm/'CommonLib/Atg9Spectrum.h')
    write(folder/'identity.json',json.dumps(ids,indent=2))
    proofs=rows(folder/'proofs.csv')
    ix={(v['case'],v['profile']):v for v in rows(part/'checks.csv')}
    assert len(proofs)==106 and sum(int(v['checked'])for v in proofs)==1750
    assert len([v for v in proofs if v['layout']=='product' and v['profile']=='22'])==61
    for v in proofs:
        b=ix[v['case'],v['profile']]
        assert v['decoder']==ids[v['layout']]['bin'] and v['input']==b['input']and v['output']==b['cur_sha']and v['checked']==b['checked']
    assert sha(tmp/'checked.csv')==sha(part/'check13.csv')
    ev=rows(folder/'changes.csv')
    assert len(ev)==107 and len(set(q['idx']for q in ev))==22
    ck=rows(folder/'all.csv')
    def cpu(m,c):return sum(float(v['cpu']) for v in ck if v['method']==m and int(v['cycle'])==c)
    delta=[100*(cpu('product',c)/cpu('ref',c)-1)for c in range(6)]
    v1=100*(a['product']/a['ref']-1);v2=100*(a['product']/a['S13-22']-1)
    c='''32 帧时间组由 RaceHorsesC 32 起 QP22、FourPeople 96 起 QP27、PartyScene 320 起 QP32、KristenAndSara 448 起 QP37 构成。三帧组为 RaceHorsesC 224 起 QP22、FourPeople 512 起 QP32、BasketballDrive 192 起 QP27、Cactus 96 起 QP37。B 八帧组为 RitualDance 256 起四个 QP。前两组中 QP 和片名同时变化，不能单独识别 QP 效应。

S13-22 在 32 帧组比 S8-12 多 0.2895 秒，其中 RaceHorsesC QP22 单点多 0.264 秒，占差额的 91.2%。该点相对 Current 达 126.32%。S13-24 比 S10-20 多 0.0205 秒，不能凭这一小差额断言开销稳定。它在 B 八帧组平均 104.48%，QP22 仍达到 106.08%。两个版本均未在三批同时守住 105%。S13-23、25 尚无独立计时。

### 等价整数比较是否值得采用

对非负整数 $N$、正整数 $D$ 和阈值 $t$，条件 $\\lfloor N/D\\rfloor>t$ 等价于 $N\\ge(t+1)D$。若上限截断值大于 $t$，截断不影响判定。保留未触发时的零值条件，并要求中间乘加不溢出。这里将 22 个特征在导出源码中的 107 处判据替换为整数比较。它们分布在不同分支，不能把 107 当作每次减少的除法数。

同样的 17,480,832 次判定复查通过。另以 61 个 S13-22 和 37 个 S13-24 的原始短流验证替换版，再以 8 个核验重链接对照版，共 106 次、1,750 帧次。所有样本哈希均吻合。对照版 ref 和替换版 product 只改变同一位置的目标文件，使用相同链接顺序。与发布版及三项基线在相同的四个 32 帧点交替六轮。

|版本|CPU 秒|相对 Current|最高单点|
|---|---:|---:|---:|
'''
    for v in rows(folder/'means.csv'):
        c+=f"|{v['method']}|{float(v['seconds']):.4f}|{float(v['pct_Current']):.2f}%|{float(v['peak']):.2f}%|\n"
    c+=f"\n按逐点中位数汇总，替换版相对同链接顺序对照的时间变化为 {pct(v1,3)}，相对原发布版为 {pct(v2,3)}。按轮次直接求四点合计，替换版相对 ref 的变化依次为 "+'、'.join(pct(x,2) for x in delta)+'。'
    print('timing',v1,v2,delta)
    if min(delta)<0<max(delta) and abs(v1)<1.5:
        c+='六轮的方向有反转，现有证据不足以认定稳定提速。保持发布版，下一轮优先减少实际参与判定的条件和表数。'
    else:raise ValueError('review timing outcome')
    c+='\n\n### 风险和后续选择\n\nS13-22 留作压缩能力对照，S13-24 留作帧内轻量对照。36 个开发窗口中，后者执行 4,178,583 次新增修正，约占前者的 23.90%。该比例按事件计，不能代替 CPU 时间。两者的父版本、修正范围均有区别，不能把它们的全部差额归因于某一特征。'
    write(t/'clock13.md',c)
    i=t/'index13.md'
    insert(i,'本阶段仅进行短窗研究','- [等价比较](integer/means.csv) · [逐次计时](integer/all.csv) · [四个位置](integer/points.csv) · [实现身份](integer/identity.json) · [替换记录](integer/changes.csv) · [核验凭据](integer/proofs.csv)。该目录记录额外同顺序链接试验，使用原 S13 码流。','integer/means.csv')
    publish()
if __name__=='__main__':collect()
