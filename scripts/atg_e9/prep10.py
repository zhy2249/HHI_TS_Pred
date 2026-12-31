from foundation import *
def setup():
    s=(t/'stage9.py').read_text().replace("stage=='s9'","stage=='s10'").replace("('s9','b8')","('s10','b8')").replace("'report9'","'report10'")
    i=s.index('    methods=');j=s.index('    marks=',i)
    s=s[:i]+'''    methods=['s3_synth','s8_fused_hi','s9_pressure','s9_adaptive','s10_metadata','s10_range','s10_pair','s10_pairLite']
'''+s[j:]
    s=s.replace("'s9_node64':0xe921}","'s9_node64':0xe921,'s10_pair':0xe922,'s10_range':0xe923,'s10_pairLite':0xe924,'s10_metadata':0xe925}")
    s=s.replace('    for label,scopes in configs:',"""    for alg in ('s10_pair','s10_range','s10_pairLite','s10_metadata'):
        previous[alg]={v['case']:v for v in rows(r/('bound10'if stage=='s10'else'btest10')/(alg+'_verified.csv'))}
    for label,scopes in configs:""")
    s=s.replace("r/'smoke9'/k/'s9_adaptive'):","r/'smoke9'/k/'s9_adaptive',r/'smoke10'/k/'s10_pair',r/'smoke10'/k/'s10_pairLite'):")
    s=s.replace("if ref0 not in ['Current','E85-M','s3_synth','s8_joint','s8_fused','s8_fused_hi','s9_pressure']:continue","if ref0 not in ['Current','E85-M','s3_synth','s8_fused_hi','s9_pressure','s9_adaptive','s10_metadata','s10_range','s10_pair']:continue")
    assert 's10_metadata\':0xe925' in s and 'smoke10'in s
    (t/'stage10.py').write_text(s)
    f=(t/'data9.py').read_text()
    for k,v in [('actual9b','actual10'),('stage9','stage10'),("stage=='s9'","stage=='s10'"),('bound9','bound10'),('btest9','btest10'),('part4','part5'),('report9','report10'),("'S9'","'S10'"),("'s9_'","'s10_'")]:f=f.replace(k,v)
    (t/'data10.py').write_text(f)
    script=(t/'ritual9.sh').read_text().replace('echo "complete independent B8"','''if ! test -s "$r/btest10/means.csv";then python3 -u "$t/actual10.py" prepare btest10;fi
if ! test -s "$r/btest10/s10_metadata_verified.csv";then python3 -u "$t/actual10.py" decode btest10;fi
python3 -u "$t/data10.py" b8
sync -f "$r"
echo "complete independent B8 S10"''')
    (t/'ritual10.sh').write_text(script)
if __name__=='__main__':setup()
