"""Alternative archived Current logs predate the TS_FIXED_PREDICTOR banner.
Check their separate source receipt, decoded picture hashes, and exact hex PSNR.
"""
import re,struct,json,sys
from pathlib import Path
from remux import sha,count
def source(folder,archive,store,key,q):
    label=f'RaceHorsesC_s128_q{q}'
    if q==22:
        p=archive/'ce'/key/'d0'
        v=json.loads((p/'result.json').read_text())
        assert v['run']['case']==['LB','RaceHorsesC',128,32,q] and v['run']['depth']==0
        assert v['run']['cfg']==sha(Path('cfg/encoder_lowdelay_nx2High.cfg').read_bytes())
        spec=Path('cfg/per-sequence/RaceHorsesC.cfg').read_bytes().replace(b'\r\n',b'\n')
        assert v['run']['sequence']in (sha(spec),sha(spec.replace(b'\n',b'\r\n')))
        path,log=p/'stream.bin',p/'encode.log'
        assert v['stream']==sha(path.read_bytes()) and v['log']==sha(log.read_bytes())
        kind='E4/ce/'+key+'/d0'
    else:
        root=store/'HHI_TS_R82_fast/runs/decoder_speed/control'
        receipt=store/'HHI_TS_decoder_r20/runs/ts_rd_reference'/label/'reference/ok.json'
        info=json.loads((root/'identity.json').read_text())['streams'][label]
        assert info['receipt']==sha(receipt.read_bytes())
        sign=json.loads(receipt.read_text())['signature']
        assert [sign[k]for k in ['role','sequence','start','frames','qp']]==['reference','RaceHorsesC',128,32,q]
        for f in ('cfg/encoder_lowdelay_nx2High.cfg','cfg/per-sequence/RaceHorsesC.cfg'):
            assert sha(Path(f).read_bytes())in sign['identity'].values()
        path,log=root/label/'Current.bin',root/label/'original.log'
        assert sha(path.read_bytes())==info['files']['Current.bin'] and sha(log.read_bytes())==info['files']['original.log']
        assert sha(path.read_bytes())==json.loads((archive/'windows'/label/'identity.json').read_text())['stream']
        kind='R82/control/'+label
    return path,log,dict(case=key,source=kind,stream=sha(path.read_bytes()),log=sha(log.read_bytes()))
def header(log,n,b,fps):
    txt=log.read_text()
    for key in ['SignPred:4','WPP:0','Slices: 1','Tiles: 1x1','Total Time:']:assert key in txt,key
    pattern=r'^POC\s+(\d+)\s+.*?QP\s+(-?\d+)\s+\)\s+(\d+) bits .*?\[xY (\w+) xU (\w+) xV (\w+)\].*?\[MD5:([\w,]+)\]'
    data=re.findall(pattern,txt,re.M)
    assert sorted(int(v[0])for v in data)==list(range(n)) and sum(int(v[2])for v in data)==count(b)
    rate,y,u,v=re.search(r'^\s*32\s+a\s+([0-9.]+)\s+(?:[0-9.]+\s+){4}(\w+)\s+(\w+)\s+(\w+)',txt,re.M).groups()
    assert abs(count(b)*fps/n/1000-float(rate))<.000051
    exact=lambda s:struct.unpack('>d',bytes.fromhex(s.zfill(16)))[0]
    ps=[exact(x)for x in [y,u,v]]
    for i,z in enumerate(ps):assert abs(sum(exact(p[3+i])for p in data)/n-z)<1e-9
    return data,ps,None
