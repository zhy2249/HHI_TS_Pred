from native9 import *
import check_native as run
def market():
    exe=r/'versions/S2'
    os.environ.update(E4_INTERVAL='145',E4_QUEUE_LOCK=str(r/'fresh/ckpt.lock'))
    one(('S2-med',exe,{},17))
    doc=json.loads((d/case/'S2-med/ok.json').read_text())
    ref=json.loads((d/case/'Current/ok.json').read_text())
    assert doc['rec']==ref['rec']and [v[:2]+v[3:]for v in doc['poc']]==[v[:2]+v[3:]for v in ref['poc']]
    assert 'ATG E9 encoder compiled=6 revision=S2 mode=17'in (d/case/'S2-med/encode.log').read_text()
    print('S2 MarketPlace matches Current reconstruction',flush=True)
def verify():
    for label,key in [('S2-med','lowdelay_RaceHorsesC_s224_f3_q37'),('S2-high','lowdelay_BasketballPass_s96_f2_q37')]:
        dest=r/'smoke2'/key/label
        mode=6 if label=='S2-med'else 5
        match=r/'s2_med'/key/'stream.bin'if mode==6 else None
        if (dest/'verified.json').is_file():
            x=json.loads((dest/'verified.json').read_text())
            assert sha(dest/'stream.bin')==x['input']and sha(dest/'rec.yuv')==x['output']
            continue
        if dest.exists():
            dest.rename(dest.with_name(label+'-'+str(int(time.time()))))
        run.encode(r/'versions/S2',key,mode,dest,match)
if __name__=='__main__':
    with futures.ThreadPoolExecutor(2)as pool:
        list(pool.map(lambda f:f(),[market,verify]))
    print('S2 native finished',flush=True)

