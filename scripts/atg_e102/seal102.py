from native102 import *
def finish(tag):
    meta=json.loads((R/tag/'version.json').read_text())
    assert meta['tag']==tag
    log=R/('build'+tag+'.log')
    deadline=time.time()+1200
    while time.time()<deadline:
        if log.is_file():
            text=log.read_text(errors='ignore')
            if 'error:'in text:raise ValueError('build')
            if 'gmake[1]: Leaving' in text and all('Built target '+s in text for s in ('EncoderApp','DecoderApp','DecoderAnalyserApp')):break
        time.sleep(3)
    else:raise TimeoutError('build')
    engine=(W/'source/Lib/CommonLib/E102Engine.cpp').read_text()
    assert f'revision[]="{tag}"' in engine and f'modelId={hex(meta["sps"])};' in engine
    lock(tag,meta['phase'],meta['model'],False)
if __name__=='__main__':finish(sys.argv[1])
