from common_report import *
import actual10
part=outD/'part5'
def verify(stage):
    import stage10
    from actual10 import versions
    tag='bound10'if stage=='s10'else'btest10'
    stage10.evaluate(stage)
    dest=r/'report10'
    print('recalculated',recheck(dest,stage))
    truth={(x['case'],x['name']):x for x in rows(r/tag/'bits.csv')}
    for x in rows(dest/(stage+'_points.csv')):
        z=truth[x['case'],x['name']]
        for k in ('sha256','bits','file_bits','current_bits'):assert z[k]==x[k]
        if x['name'].startswith('s10_'):assert x['status']in ('rewritten_decoded','native_exact')
    ref=app_info('S10')
    checks=[]
    for name,loc,mode in versions:
        data=rows(r/tag/(name+'_verified.csv'))
        assert len(data)==(45 if stage=='s10'else 4)
        assert sum(int(y['checked'])for y in data)==(947 if stage=='s10'else 32)
        for z in data:
            assert int(z['profile'])==mode and z['decoder']==ref['apps']['DecoderApp']
            assert z['checked']==z['frames'] and z['output']==z['cur_sha'] and z['reference']==sha(src/'DecoderApp')
            assert z['input']==sha(r/name/z['case']/'stream.bin')==truth[z['case'],name]['sha256']
            checks.append(dict(algorithm=name,**z))
    save(dest/(stage+'_verification.csv'),checks)
    subprocess.run(['sync','-f',r],check=True)
    print('verified',tag)
if __name__=='__main__':
    for arg in sys.argv[1:]:verify(arg)
