from core104 import *
def run():
    wait(['timing/replica/totals.csv'])
    for _ in range(200):
        if (fin/'replica.json').is_file():break
        time.sleep(2)
    assert (fin/'replica.json').is_file()
    details=json.loads((fin/'replica.json').read_text())
    actual=rows(fin/'replica_points.csv')
    assert len(actual)==28
    import perf104
    perf104.perf()
    import index104
    index104.result_index();index104.ledger();index104.summary()
    def add(name,old,new):
        s=name.read_text();assert s.count(old)==1,(name,old)
        write(name,s.replace(old,new))
    fresh='K2 追加同核复验为 %.4f%%，四轮总计为 %.4f%%。'%(details['ratio'],details['combined'])
    add(d/'README.md','K2 追加计时单列。',fresh)
    add(D/'TS_Predictor_Experiment_Log.md','K2 另做原矩阵同核复验。',fresh)
    add(d/'07_delivery.md','K2 需结合追加复验判断边界稳定性。',fresh) if 'K2 需结合追加复验判断边界稳定性。' in (d/'07_delivery.md').read_text()else None
    for path in [d/'07_delivery.md',d/'06_timing.md']:
        text=path.read_text().replace('；','。')
        write(path,text)
    cfgdir=R/'versions/L1/HHI/cfg'
    versions=[]
    for pack in sorted((R/'delivery').glob('E104-*-HHI.zip')):
        name=pack.name.split('-')[1]
        bank=R/'versions'/name/'HHI'
        z=json.loads((bank.parent/'identity.json').read_text())
        source=R/'delivery'/('E104-'+name+'-source.zip')
        versions.append(dict(version=name,project=pack.name,project_sha=sha(pack),source=source.name,source_sha=sha(source),manifest=z['pack'],lb_high=sha(bank/'cfg/encoder_lowdelay_nx2High.cfg')))
    assert len(versions)==9 and len(set(x['lb_high']for x in versions))==1
    dump(fin/'releases.csv',versions)
    add(fin/'README.md','[解包复编码](reencode.json)。','[解包复编码](reencode.json) · [包摘要](releases.csv)。')
    seal(fin,dict(baseline=sha(R/'identity.json'),registry=sha(top/'registry.csv')))
    assert len(json.loads((fin/'catalog.json').read_text())['sources'])>=20
    for folder in [d,M]:
        for name in folder.rglob('*.md'):
            for raw in re.findall(r'\]\(([^)]+)\)',name.read_text()):
                if not raw.startswith('https://'):
                    assert (name.parent/raw).is_file(),(name,raw)
    sync()
    def call(file):
        subprocess.run([sys.executable,'-B',T/file],cwd=W,env=clean(),check=True)
    call('render104.py')
    assert not json.loads((R/'typeset/layout.json').read_text())
    call('pack104.py')
    call('verify104.py')
    print('release ok',flush=True)
if __name__=='__main__':run()
