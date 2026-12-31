from recert import *
dest=W.parent
def signed(t,keys):
 return tuple((k,t[k]) for k in keys)
def go():
 verified=[]
 for a in ('A','B','AB'):
    f=R/f'chains/{a}/E10ModelWeights.inl';s=call('inspect','--initial',f)
    tags=re.findall('weights=([0-9A-F]{16})',s)
    assert [frozen[f'{a}-{g}']['tag'] for g in (1,2,3)]==tags
    blocks=lambda f:re.findall(r'#if defined\(CM_TRAINER\).*?#endif',f.read_text(),re.S)
    for g in range(1,4):
        x=frozen[f'{a}-{g}'];single=R/x['path'];d=R/f'program/{a}-{g}';info=load(d/'build.json')
        assert sha(single)==x['sha256']==info['E10ModelWeights.inl']==sha(d/'E10ModelWeights.inl')
        assert all(sha(d/name)==v for name,v in info.items())
        assert len(blocks(f))==3 and blocks(f)[g-1]==blocks(single)[g-1]
        assert all(blocks(seed)[i]==block for i,block in enumerate(blocks(single))if i!=g-1)
        verified.append(dict(arm=a,group=g,sha256=sha(f),identity=x['identity'],tag=x['tag'],isolated_model=x['sha256'],encoder=info['EncoderApp'],decoder=info['DecoderApp'],rewriter=info['Mirror']))
    with tempfile.TemporaryDirectory(dir=R)as temp:
        test=P(temp)/'test.inl';call('export','--initial',f,'--out',test);assert sha(test)==sha(f)
 write(R/'models.csv',verified)
 native=[load(z) for z in sorted(R.glob('native/*/*/receipt.json'))]
 assert len(native)==12 and sum(v['md5']for v in native)==300 and sum(v['seek']for v in native)==54 and all(v['other_reject']and v['replay_match']and v['n']==v['md5']for v in native)
 write(R/'native.csv',native)
 repeats=[]
 for z in sorted(R.glob('reruns/*/pass.json')):
    d=load(z);label=d['label'];m=frozen[label[0]+'-'+label[1]]
    assert d['model']==m['sha256']==sha(z.parent/'repeated.inl')
    assert d['alternative']!=d['model']
    repeats.append(d)
 assert len(repeats)==6
 write(R/'reproduction.csv',repeats)
 b='''# CabacModelTraining Z1 独立训练权值

三个文件各含三组权值，组号由 TypeDef.h 中的 JVET_BJUT_ATG_E10 决定。A、B 使用不同片名独立训练。AB 使用两套样本一起从零训练，没有对 A 和 B 权值求平均。默认工程仍保留冻结 M1，研究样本按需另行使用。

选定一套后，将其 E10ModelWeights.inl 复制到 CabacModelTraining Z1 的独立工程副本 source/Lib/CommonLib/ 下，编解码双方重新编译。运行 bin/release/CabacModelTraining inspect 核对下表。仅适用于已集成训练器和模型指纹支持的工程。普通编解码无需加载外部文件。

| 数据 | 组 1 · C711 | 组 2 · C712 | 组 3 · C713 | 合并权值文件 SHA-256 |
|---|---|---|---|---|
'''
 for a in ('A','B','AB'):
    r=[v for v in verified if v['arm']==a]
    b+='| '+' | '.join([a,*[v['tag'] for v in r],r[0]['sha256']])+' |\n'
 b+='''
## 重训用法

附带 plan.csv 记录输入范围与 Current 码流校验值。提供训练清单，不提供视频、码流和采集轨迹。使用宏 1、2、3 对对应重训练 Current 原码流分别执行 CabacModelCollect。按计划中的 case 为各组采集文件命名，放入 traces/1、traces/2、traces/3。训练器采用工程初始冻结权值编译。以下从本包解压根目录执行，将 TRAINER 指向训练器的完整路径，使用 A、B 或 AB 选择数据集。复算 A 或 B 不会使用另一组数据。test 清单只用于冻结后的离线评价。

```bash
set -eu
trial=AB
mkdir "fitted-$trial"
"$TRAINER" fit --from-zero --balance-labels --require-valid --group 1 --manifest "chains/$trial/1.tsv" --out "fitted-$trial/first.inl"
"$TRAINER" fit --from-zero --balance-labels --require-valid --group 2 --manifest "chains/$trial/2.tsv" --initial "fitted-$trial/first.inl" --out "fitted-$trial/second.inl"
"$TRAINER" fit --from-zero --balance-labels --require-valid --group 3 --manifest "chains/$trial/3.tsv" --initial "fitted-$trial/second.inl" --out "fitted-$trial/E10ModelWeights.inl"
cmp "$trial/E10ModelWeights.inl" "fitted-$trial/E10ModelWeights.inl"
for g in 1 2 3
do
  "$TRAINER" evaluate --group "$g" --manifest "held$g.tsv" --initial "fitted-$trial/E10ModelWeights.inl"
done
```

浮点求解只在本次固定环境下核验逐字节一致。更换自定义训练集、编译器或处理器后请核对新指纹和实际码流。evaluate 输出载荷估计，不含 SPS、封装、防竞争等实际开销。使用自己的样本时建议另建按片名隔离的清单，先完成模型选择，再查看测试集。
'''
 kit=dest/'CabacModelTraining-Z1-weights.zip'
 with ZipFile(kit,'w',ZIP_DEFLATED)as pkg:
    pkg.writestr('README.md',b)
    for t in ('A','B','AB'):
        pkg.write(R/f'chains/{t}/E10ModelWeights.inl',t+'/E10ModelWeights.inl')
        for i in range(1,4):pkg.write(R/f'chains/{t}/{i}.tsv',f'chains/{t}/{i}.tsv')
    for key in ('plan.csv','held1.tsv','held2.tsv','held3.tsv','models.csv'):pkg.write(R/key,key)
 with ZipFile(kit)as z:
    assert z.testzip()==None
    for t in verified:assert hashlib.sha256(z.read(t['arm']+'/E10ModelWeights.inl')).hexdigest()==t['sha256']
 print('verified 9 compacted models, 6 independent reproductions, 12 native checks',kit.name,sha(kit))
 save(R/'weights.json',dict(name=kit.name,sha256=sha(kit)))
if __name__=='__main__':go()
