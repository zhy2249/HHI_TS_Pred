from common_report import *
import actual8
part=outD/'part3'
def generate():
    s=(t/'stage3.py').read_text().replace("'report3'","'report8'").replace("'s3'","'s8'")
    s=s.replace("methods=['s2_med','s2_high','s3_synth','s3_rich']","methods=['s2_med','s3_synth','s3_rich','s8_leaf','s8_joint','s8_fused','s8_fused_hi']")
    s=s.replace("'s3_rich':0xe919}","'s3_rich':0xe919,'s8_leaf':0xe91d,'s8_joint':0xe91a,'s8_fused':0xe91b,'s8_fused_hi':0xe91c}")
    s=s.replace("    for label,scopes in configs:", """    for alg in ('s8_leaf','s8_joint','s8_fused','s8_fused_hi'):
        previous[alg]={v['case']:v for v in rows(r/('bound8'if stage=='s8'else'btest8')/(alg+'_verified.csv'))}
    for label,scopes in configs:""")
    s=s.replace("r/'smoke3'/k/'s3_rich'):","r/'smoke3'/k/'s3_rich',r/'smoke8'/k/'s8_joint',r/'smoke8'/k/'s8_fused_hi'):")
    s=s.replace("if ref0 not in ['Current','E85-M','s2_med','s2_high','s3_synth']:continue","if ref0 not in ['Current','E85-M','s2_med','s3_synth','s3_rich','s8_leaf','s8_joint','s8_fused']:continue")
    (t/'stage8.py').write_text(s)
def verify(stage):
    import stage8
    from actual8 import versions
    tag='bound8'if stage=='s8'else'btest8'
    stage8.evaluate(stage)
    dest=r/'report8'
    print('recalculated',recheck(dest,stage))
    truth={(x['case'],x['name']):x for x in rows(r/tag/'bits.csv')}
    for x in rows(dest/(stage+'_points.csv')):
        z=truth[x['case'],x['name']]
        for k in ('sha256','bits','file_bits','current_bits'):assert z[k]==x[k]
        if x['name'].startswith('s8_'):assert x['status']in ('rewritten_decoded','native_exact')
    ref=app_info('S8')
    checks=[]
    for name,loc,mode in versions:
        data=rows(r/tag/(name+'_verified.csv'))
        assert len(data)==(45 if stage=='s8'else 4)
        assert sum(int(y['checked'])for y in data)==(947 if stage=='s8'else 32)
        for z in data:
            assert int(z['profile'])==mode and z['decoder']==ref['apps']['DecoderApp']
            assert z['checked']==z['frames'] and z['output']==z['cur_sha'] and z['reference']==sha(src/'DecoderApp')
            assert z['input']==sha(r/name/z['case']/'stream.bin')==truth[z['case'],name]['sha256']
            checks.append(dict(algorithm=name,**z))
    save(dest/(stage+'_verification.csv'),checks)
    subprocess.run(['sync','-f',r],check=True)
    print('verified',tag)
if __name__=='__main__':
    generate()
    for arg in sys.argv[1:]:verify(arg)
