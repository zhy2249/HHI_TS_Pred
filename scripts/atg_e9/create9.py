from foundation import *
def prepare():
    s=(t/'time8.py').read_text().replace('pilot8','pilot9').replace('long8','long9').replace('ritual8','ritual9')
    s=s.replace("'S8-10':('s8_joint',r/'versions/S8',10),'S8-11':('s8_fused',r/'versions/S8',11),'S8-12':('s8_fused_hi',r/'versions/S8',12)","'S8-12':('s8_fused_hi',r/'versions/S8',12),'S9-14':('s9_pressure',r/'versions/S9',14),'S9-16':('s9_adaptive',r/'versions/S9',16)")
    assert 'S9-16' in s
    (t/'time9.py').write_text(s)
    (t/'bench9.sh').write_text((t/'bench8.sh').read_text().replace('time8.py','time9.py'))
    s=(t/'stage8.py').read_text().replace('report8','report9').replace("'s8'","'s9'")
    s=s.replace("methods=['s2_med','s3_synth','s3_rich','s8_leaf','s8_joint','s8_fused','s8_fused_hi']","methods=['s3_synth','s8_joint','s8_fused','s8_fused_hi','s9_pressure','s9_early','s9_adaptive','s9_node64']")
    s=s.replace("'s8_fused_hi':0xe91c}","'s8_fused_hi':0xe91c,'s9_pressure':0xe91e,'s9_early':0xe91f,'s9_adaptive':0xe920,'s9_node64':0xe921}")
    s=s.replace("    for label,scopes in configs:","""    for alg in ('s9_pressure','s9_early','s9_adaptive','s9_node64'):
        previous[alg]={v['case']:v for v in rows(r/('bound9'if stage=='s9'else'btest9')/(alg+'_verified.csv'))}
    for label,scopes in configs:""")
    s=s.replace("r/'smoke8'/k/'s8_fused_hi'):","r/'smoke8'/k/'s8_fused_hi',r/'smoke9'/k/'s9_pressure',r/'smoke9'/k/'s9_adaptive'):")
    s=s.replace("if ref0 not in ['Current','E85-M','s2_med','s3_synth','s3_rich','s8_leaf','s8_joint','s8_fused']:continue","if ref0 not in ['Current','E85-M','s3_synth','s8_joint','s8_fused','s8_fused_hi','s9_pressure']:continue")
    assert "'s9_node64':0xe921" in s and "r/'smoke9'"in s
    (t/'stage9.py').write_text(s)
    s=(t/'data8.py').read_text()
    s=s[:s.index('def generate():')] +s[s.index('def verify(stage):'):]
    s=s.replace("    generate()\n",'').replace('part3','part4').replace('actual8','actual9b').replace('stage8','stage9').replace("stage=='s8'","stage=='s9'").replace('bound8','bound9').replace('btest8','btest9').replace('report8','report9').replace("'S8'","'S9'").replace("'s8_'","'s9_'")
    (t/'data9.py').write_text(s)
if __name__=='__main__':prepare()
