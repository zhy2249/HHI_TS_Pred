from records import *
from zipfile import ZipFile
def main():
 assert audit()
 led={a['case']:a for a in csvread(dest/'anchors.csv')}
 plans={r['case']:r for r in csvread(dest/'plan.csv')}
 summary=csvread(dest/'summary.csv')
 chk=csvread(dest/'checks.csv')
 assert len(led)==len(plans)==48 and len(chk)==432
 for layer in ('held','M1','inside'):
    pairs=set()
    for r in chk:
        if r['method']!=layer:continue
        k=r['case'];p=plans[k];a=led[k];g=int(r['group'])
        assert r['fit']==(opposite[p['member']]if layer=='held'else 'M1'if layer=='M1'else p['member'])
        folder=F/f'streams/{layer}/{g}/{k}'
        stream=(folder/'stream.bin').read_bytes()
        assert r['anchor_sha']==p['anchor']==a['stream'] and r['recon']==a['rec']
        assert sha(folder/'stream.bin')==r['stream']and old.count(stream)==int(r['bits'])
        assert len(re.findall(r'\[MD5:[0-9a-f,]+,\(OK\)\]',(folder/'decoder.log').read_text()))==int(p['n'])
        pairs.add((k,g))
    assert len(pairs)==144
 raw=csvread(dest/'held_points.csv')
 assert len(raw)==144 and len({(r['case'],r['group'])for r in raw})==144
 for s in summary:
    rows=[r for r in raw if r['config']==s['config'] and r['group']==s['group'] and s['slice'] in (r['member'],r['category'],'union')]
    names=set(r['sequence']for r in rows)
    assert len(names)==int(s['n_titles'])
    b=[]
    for t in names:
        z=sorted([r for r in rows if r['sequence']==t],key=lambda r:int(r['qp']))
        assert [int(r['qp'])for r in z]==old.qps
        w=[]
        for y in 'yuv':
            make=lambda a:[(float(r[a+'_psnr_'+y+'_db']),float(r[a+'_rate_kbps']))for r in z]
            w.append(ledger.workbook_bdrate(make('anchor'),make('test')))
        b.append((6*w[0]+w[1]+w[2])/8)
    assert abs(st.mean(b)-float(s['held_bd_611_pct']))<1e-8
 assert sha(W.parent/'CabacModelTraining-Z1-HHI.zip')=='b08a778587c4a71c6269c165e9a1f72fbeb96f86bf0ba0f20dcc1856abe09296'
 kit=load('kit.json')
 assert sha(W.parent/kit['zip'])==kit['sha256']
 with ZipFile(W.parent/kit['zip'])as pkg:
    assert pkg.testzip()is None
    for f in groups:
        assert pkg.read(f+'/E10ModelWeights.inl')==(F/'models'/f/'E10ModelWeights.inl').read_bytes()
        for g in tags:
            for role in ('train','test'):
                n=f'manifests/{f}/{role}{g}.tsv';assert (F/n).read_bytes()==pkg.read(n)
 assert len([r for r in raw if float(r['delta_rate_pct'])<0])==144
 print('PASS 432 streams, independent workbook recomputation of 30 rows, 144 unique out-of-fold points, 6 weights, 12 manifests')
if __name__=='__main__':main()
