"""Build the S3 ledger from the raw accounting, not differences of percentages."""
from common_report import *
from combine import inventory
part=outD/'part2'
def stage3():
    s=(t/'stage_data.py').read_text()
    s=s.replace('out=r/\'report1\'','out=r/\'report3\'')
    i=s.index("    if stage=='first':");j=s.index('    reports=',i)
    s=s[:i]+'''    assert stage in ('s3','b8')
    configs=[('CE3',['main']),('B3',['classB']),('CE32',['history','dev32','unseen32'])] if stage=='s3'else [('B8',['freshB'])]
    methods=['s2_med','s2_high','s3_synth','s3_rich']
    marks={'s2_med':0xe916,'s2_high':0xe915,'s3_synth':0xe918,'s3_rich':0xe919}
'''+s[j:]
    s=s.replace("if tag=='freshB'and name not in ('Current','s1_full'):", "if tag=='freshB'and name in ('E85-M','s2_med','s2_high'):")
    s=s.replace("    for label,scopes in configs:",'''    for alg in ('s3_synth','s3_rich'):
        previous[alg]={v['case']:v for v in rows(r/('bound3'if stage=='s3'else'btest3')/(alg+'_verified.csv'))}
    for label,scopes in configs:''')
    s=s.replace("r/'smoke2'/k/'S2-med'", "r/'smoke2'/k/'S2-med',r/'smoke3'/k/'s3_synth',r/'smoke3'/k/'s3_rich'")
    s=s.replace("['Current','E85-M','s1_med','s2_med']","['Current','E85-M','s2_med','s2_high','s3_synth']")
    (t/'stage3.py').write_text(s)
def verify3(stage):
    import stage3
    stage3.evaluate(stage)
    recheck(r/'report3',stage)
    tag='bound3'if stage=='s3'else 'btest3'
    records=rows(r/tag/'bits.csv')
    truth={(z['case'],z['name']):z for z in records}
    for x in rows(r/'report3'/(stage+'_points.csv')):
        z=truth[x['case'],x['name']]
        for k in ('sha256','bits','file_bits','current_bits'):assert z[k]==x[k]
        if x['name'].startswith('s3_'):assert x['status'] in ('rewritten_decoded','native_exact')
    ref=app_info('S3')
    for alg,mode in [('s3_synth',8),('s3_rich',9)]:
        z=rows(r/tag/(alg+'_verified.csv'))
        assert len(z)==(45 if stage=='s3'else 4)
        assert sum(int(y['checked'])for y in z)==(947 if stage=='s3'else 32)
        for a in z:
            assert int(a['profile'])==mode and a['decoder']==ref['apps']['DecoderApp']
            assert a['checked']==a['frames']and a['output']==a['cur_sha']and a['reference']==sha(src/'DecoderApp')
            assert a['input']==sha(r/alg/a['case']/'stream.bin')==truth[a['case'],alg]['sha256']
    print('verified',tag)
if __name__=='__main__':
    stage3()
    for arg in sys.argv[1:]:verify3(arg)
