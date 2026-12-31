from common_report import *
from report11 import part
import re
def summary():
    check=recheck(part/'B8','ritual')
    assert check==(80,114,456)
    assert recheck(part/'side','act')==(324,162,648)
    ids=json.loads((outD/'part5/catalog.json').read_text())
    template={'reference':ids['reference'],'encoder':ids['reference_encoder'],'M':ids['M'],'encoder_M':ids['encoder_M']}
    template.update({key:app_info(key)for key in ('S1','S2','S3','S8','S9','S10')})
    for key in ['S3','S9']:
        x=(r/'versions'/key/'protocol')
        orig=next(x.glob('actual*.py'))
        template[key].update(original_validation=sha(orig),archived_validation=sha(t/orig.name))
    template['run']=dict(input='RitualDance',bitdepth=10,config='encoder_lowdelay_nx2High.cfg',start=256,frames=8,qp=[22,27,32,37],step=1,fps=60)
    template['scripts']={key:sha(t/key)for key in ['price9.py','fresh_read.py','report11.py','independent8.py','time10.py','verify_family.py','exposureB.py','active11.cpp','signalling11.hpp','read11.cpp','read11.inc','bench12.py','fast12.py','recordB8.py']}
    template['archived_programs']={f'F12-{k}':json.loads((r/'fast12'/str(k)/'identity.json').read_text())for k in [0,1,2]}
    write(part/'catalog.json',json.dumps(template,indent=2))
    c8={(z['case'],z['name']):z for z in rows(part/'B8/ritual_points.csv')}
    c32={(z['case'],z['name']):z for z in rows(outD/'part5/s10_points.csv')}
    methods={'Current':template['reference'],'E85-M':template['M'],'S8-12':template['S8']['apps']['DecoderApp'],'S9-14':template['S9']['apps']['DecoderApp'],'S10-20':template['S10']['apps']['DecoderApp'],'S10-18':template['S10']['apps']['DecoderApp']}
    vNames={'Current':'Current','E85-M':'E85-M','S10-20':'s10_pairLite'}
    spot=[]
    assert sha(r/'fast12/0/BinDecoder.cpp')==sha(r/'versions/S10/HHI/source/Lib/DecoderLib/BinDecoder.cpp')
    for n in ['0','1','2']:
        k='F12-'+n;sub=r/'fast12'/n;vNames[k]='s10_pairLite'
        methods[k]=sha(sub/'DecoderApp')
        assert methods[k]==template['archived_programs'][k]['binary'] and sha(sub/'BinDecoder.cpp')==template['archived_programs'][k]['source']
        for x in rows(sub/'checks.csv'):
            k0=x['case'];proof,=[a for a in rows(outD/'part5/s10_verification.csv')if a['case']==k0 and a['algorithm']=='s10_pairLite']
            assert x['output']==proof['cur_sha'] and x['decoder']==methods[k] and x['input']==proof['input']and int(x['checked'])==32
            spot.append(dict(variant=k,**x))
    save(part/'speed/decoder.csv',spot)
    for stage in ['ritual10','long12']:
        folder=r/'clocks'/stage
        check_clock(folder)
        raw=rows(folder/'all.csv')
        for x in raw:
            k=x['method']
            assert x['program']==methods[k]
            exp=c8[x['case'],k]if stage=='ritual10'else c32[x['case'],vNames[k]]
            assert x['stream']==exp['sha256']
        cycles=[]
        for i in range(6):
            v=Counter()
            for x in raw:
                if int(x['cycle'])==i:v[x['method']]+=float(x['cpu'])
            assert len(v)==6
            for m0,sec in v.items():
                cycles.append(dict(cycle=i,method=m0,seconds=sec,pct_current=100*sec/v['Current'],pct_parent=100*sec/v['S10-20'],pct_layout=100*sec/v['F12-0']if 'F12-0'in v else ''))
        save(part/stage/'rounds.csv',cycles)
        for f in ['all.csv','points.csv','means.csv','meta.json']:cp(folder/f,part/stage/f)
    con=rows(part/'B8/single_decoder.csv')
    assert len(con)==80 and len(set((z['case'],z['method'])for z in con))==80
    for v in con:
        rec=c8[v['case'],v['method']]
        assert v['stream']==rec['sha256']and v['program']==sha(r/'QA/S10/HHI/bin/release/DecoderApp')and int(v['frames'])==8
        assert v['samples']==sha(r/'fresh'/v['case']/'rec.yuv')
    records=[]
    for line in (r/'QA/S10/proof.txt').read_text().splitlines():
        digest,file=line.split('  ')
        assert sha(r/'QA/S10/HHI'/file)==digest
        records.append(dict(file=Path(file).name,sha256=digest))
    assert len(records)==17 and len({v['sha256'] for v in records if v['file'].endswith('.yuv')})==1
    for line in (r/'release/SHA256SUMS-S10').read_text().splitlines():
        h,file=line.split('  ');assert h==sha(r/'release'/file)
        records.append(dict(file=file,sha256=h))
    save(part/'build_S10.csv',records)
    b=part/'B8';rawfile=Path.home()/'videos/classB/RitualDance_1920x1080_60fps_10bit_420.yuv'
    with rawfile.open('rb')as fp:
        size=1920*1080*3;fp.seek(256*size);raw=fp.read(8*size);assert len(raw)==8*size
    write(b/'segment.json',json.dumps(dict(sha256=hashlib.sha256(raw).hexdigest(),size=len(raw),frame_size=size,start=256,file=rawfile.name,total=rawfile.stat().st_size),indent=2))
    assert len(rows(b/'prefix_curves.csv'))==152 and len(rows(b/'prefix_points.csv'))==640
    print('verified 80 B8 streams, 114 direct rates, two timing cohorts, 12 fast-path checks')
    subprocess.run(['sync','-f',r],check=True)
if __name__=='__main__':summary()
