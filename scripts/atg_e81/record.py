"""Validation of the auxiliary source files. The original archive is read only."""
import json,csv,sys
from pathlib import Path
from streams import count,sha
from ledger import summary,dump
root,out=map(Path,sys.argv[1:3])
rows=[]
for x in json.loads((root/'final-smoke/identity.json').read_text()):
    p=root/'final-smoke'/x['name']/'lowdelay_BasketballPass_s96_f2_q37'/('v'+str(x['mode']))
    blob=(p/'stream.bin').read_bytes()
    marks,yuv,sec=summary(p/'encode.log',2,blob,50)
    assert [r[-1] for r in marks]==x['md5']
    assert x['bitstream']==sha(blob)
    if not rows: ref=count(blob)
    rows.append(dict(sequence='BasketballPass',category='D',start=96,frames=2,qp=37,variant=x['name'],mode=x['mode'],bits=count(blob),
         anchor=ref,kbps=count(blob)*.025,psnr_y=yuv[0],psnr_u=yuv[1],psnr_v=yuv[2],md5_ok=2,sec=sec,source=str(p.relative_to(root)),stream=x['bitstream'],rec=x['rec']))
dump(out/'smoke.csv',rows)
bounds=[]
for a in ['main','hold','archive']:
    for x in csv.DictReader((root/f'mix-{a}'/'mix.csv').open()):
        assert float(x['margin'])>=-1e-5
        bounds.append(dict(cohort=a,**x))
dump(out/'share_bound.csv',bounds)
identity={}
for folder in ('off/bin','on/bin','clean/bin','clean-active/bin','release/bin','fast'):
    identity[folder]={k:sha((root/folder/k).read_bytes()) for k in ['EncoderApp','DecoderApp']}
identity['legacy']=json.loads((root/'native/lowdelay_RaceHorsesC_s160_f3_q32/v0/run.json').read_text())['job']['sha']
identity['inputs']={str(p):sha(p.read_bytes()) for p in [Path(x) for x in ['cfg/encoder_lowdelay_nx2High.cfg','cfg/encoder_randomaccess_nx2High.cfg','scripts/atg_e81/e8.tbl','scripts/atg_e81/selected.tbl','scripts/atg_e81/generated/AtgPath.cpp']]+sorted(Path('source/Lib/CommonLib').glob('Atg*'))}
identity['manifest']=sha((root/'portable/HHI/E81-SHA256SUMS').read_bytes())
identity['control']={'invalid_mode':2,'malformed':2,'compiled_out':2,'unknown_sps':1,'disabled_sps':1}
(out/'identities.json').write_text(json.dumps(identity,indent=2)+'\n')
