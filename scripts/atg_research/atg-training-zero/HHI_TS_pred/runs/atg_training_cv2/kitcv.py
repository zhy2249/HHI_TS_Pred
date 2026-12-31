from deploycv import *
def kit():
 audit()
 package=W.parent/'CabacModelTraining-Z1-CV2.zip'
 seedprog=W.parent/'CabacModelTraining-Z1-HHI.zip'
 assert sha(seedprog)=='b08a778587c4a71c6269c165e9a1f72fbeb96f86bf0ba0f20dcc1856abe09296'
 versions=[]
 for f in groups:
    target=F/f'models/{f}/E10ModelWeights.inl'
    with tempfile.TemporaryDirectory(dir=F)as wd:
        temp=P(wd)/'roundtrip.inl'
        subprocess.check_output([tool,'export','--initial',target,'--out',temp])
        assert sha(target)==sha(temp)
    for g in tags:
        build=load(model(g,f)/'bin/built.json')
        assert build['weights']==sha(target) and build['decoder']==sha(model(g,f)/'bin/DecoderApp')
        versions.append(dict(train=f,held=opposite[f],group=g,tag=build['tag'],model=sha(target),sha=sha(model(g,f)/'E10ModelWeights.inl')))
 write(F/'versions.csv',versions)
 txt="""# CabacModelTraining Z1 两折交叉测试

两个目录按训练集命名。复测留出结果时必须给每条片名使用对面训练集的权值。两个文件都含三组权值。不能把它们视为同一模型的两个部分，也不要按片名切换生产模型。

- I 拟合 BasketballDrill、PartyScene、FourPeople 和 KristenAndSara。用它测 BQMall、RaceHorsesC 和 Johnny。
- II 拟合 BQMall、RaceHorsesC 和 Johnny。用它测 BasketballDrill、PartyScene、FourPeople 和 KristenAndSara。
- LB 七片各 32 帧。RA 四条 C 加 Johnny 各 33 帧，其余两片没有纳入 RA。每个测试组合采用 QP22、27、32、37。时间位置和输入哈希见 plan.csv。

配套的是 CabacModelTraining-Z1-HHI.zip，SHA-256 为 b08a778587c4a71c6269c165e9a1f72fbeb96f86bf0ba0f20dcc1856abe09296。将选定目录中的 E10ModelWeights.inl 替换到独立工程副本的 source/Lib/CommonLib/。在 TypeDef.h 中保持 CABAC_RETRAINED_INIT 为 1，将 JVET_BJUT_ATG_E10 设为 1、2 或 3。编解码器使用相同权值，重新执行 make -j。用 bin/release/CabacModelTraining inspect 对照 versions.csv。0 为 Current 回退。不要覆盖手头的原版。

## 从零复算

清单从所在目录读取相对路径。将 plan.csv 中每条 Current 原始码流用相应采集器 CabacModelCollect 采集，按 traces/<组号>/<case>.cmt 放入本包解压目录。务必使用相同组别、原始 M1 权值的采集器与训练器。媒体、码流与轨迹不随包提供。以下示例在解压根目录执行，TRAINER 指向原值版 CabacModelTraining 的完整路径。只要替换 fold 即可切换训练集。

```bash
set -eu
fold=I
mkdir "check-$fold"
for g in 1 2 3
do
  "$TRAINER" fit --from-zero --group "$g" --balance-labels --ridge 2 --smooth 180 --passes 6 --integer-passes 1 \
    --manifest "manifests/$fold/train$g.tsv" --out "check-$fold/group$g.inl"
  "$TRAINER" inspect --initial "check-$fold/group$g.inl"
  "$TRAINER" evaluate --group "$g" --initial "check-$fold/group$g.inl" --manifest "manifests/$fold/test$g.tsv"
done
```

单组独立训练文件的 SHA-256 对应 versions.csv 的 sha 列，包含全部三组新权值的发布文件对应 model 列。编译环境差异可能导致训练浮点舍入不同。evaluate 给出载荷，不包含完整信令费用。本次主结果使用生成并实际解码的完整实验码流，按项目计价口径排除前后缀 SEI。
"""
 with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as out:
    out.writestr('README.md',txt)
    for f in groups:
        for n in ('E10ModelWeights.inl','inspect.log'):out.write(F/f'models/{f}/{n}',f'{f}/{n}')
    for p in sorted((F/'manifests').glob('*/*.tsv')):out.write(p,str(p.relative_to(F)))
    for filename in ('plan.csv','versions.csv','fits.csv','lock.json','frozen.json','traces.csv'):out.write(F/filename,filename)
 with zipfile.ZipFile(package)as z:
    assert not z.testzip() and len(z.namelist())==23
    assert all(b'/home/'not in z.read(k)for k in z.namelist())
    assert all(hashlib.sha256(z.read(v['train']+'/E10ModelWeights.inl')).hexdigest()==v['model']for v in versions)
 save(F/'kit.json',dict(zip=package.name,sha256=sha(package),files=23))
 print(package.name,sha(package))
if __name__=='__main__':kit()
