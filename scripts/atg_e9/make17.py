from native17 import *
s=(t/'actual16.py').read_text()
s=s.replace('from filter16 import p16 as modes, names16, run, run16, hold16','from native17 import modes, versions as spec17')
s=s.replace("versions/S16';folder=r/'results16'","versions/S17';folder=r/'results17'").replace('versions=names16','versions=spec17')
s=s.replace('4957745c0558893900602effc26d57dd6fbad51ca46f498a5af93750317efd7a','e79e047be1e77a5ff2d1095ea6d04f31cb2d37703ea8c121822ad20494433b20')
s=s.replace('freeze16.json','freeze17.json')
i=s.index('    if not header.');j=s.index('def check():',i)
s=s[:i]+'''    evidence=rows(header)
    assert all(sha(r/'states16'/x['case']/(x['frame']+'.u32'))==x['hash']for x in evidence)
    late=[(k,n)for sc,k,n,p in inventory()if sc in extra]
    if not all((r/'stop17_untouched'/k/f'{i}.rbsp').exists()and(r/'stop17_untouched'/k/f'{i}.rbsp').stat().st_size for k,n in late for i in range(n)):
        subprocess.run([r/'stopping17',r,','.join(extra)],env=dict(clean(),OMP_NUM_THREADS='2'),check=True)
        subprocess.run(['sync','-f',r],check=True)
    for sc,k,n,p in inventory():
        if sc in alltags:
            for name,source,v in versions:link(k,n,name,source)
    plans=[(x,x,0xe910+v)for x,v in [('s14_merge',26),('s14_plain',28),('s14_peak',30),('s16_batch',32),('s16_expand',34),('s16_expandB',35)]]
    plans+=[(x,x,0xe910+v)for x,_,v in versions]
    price9.rates9(plans,folder,alltags,True,'s16_expandB')
    a=rows(folder/'points.csv');prev={(v['case'],v['name']):v for v in rows(r/'results16/points.csv')}
    assert len(a)==11*61
    for v in a:
        old=prev.get((v['case'],v['name']))
        if old:assert old['sha256']==v['sha256'] and old['bits']==v['bits']
    subprocess.run(['sync','-f',r],check=True)
''' +s[j:]
s=s.replace("app_info('S16')","app_info('S17')").replace("in [34,35,31,33,32]","in [36,37,38]").replace("name='s16_'+modes","name='s17_'+modes")
s=s.replace("opt+'16.lock'","opt+'17.lock'").replace('gates16','gates17').replace('==363','==405').replace('==305','==183').replace('five short streams OK','three short streams OK')
(t/'actual17.py').write_text(s)
s=(t/'gates16.py').read_text().replace('versions/S16','versions/S17').replace('range(36)','range(39)').replace("('36','99'","('39','99'").replace('revision=S16','revision=S17').replace("'S16'","'S17'")
s=s.replace("'s16_expandB'))","'s16_expandB','s17_cut','s17_budget','s17_coeff'))")
s=s.replace('            for app,k,env,ok in options:',"            if mode>=47:options.append((r/'versions/S16/DecoderApp','S16',{},False))\n            for app,k,env,ok in options:")
assert 's17_coeff' in s
(t/'gates17.py').write_text(s.replace("gates16.csv","gates17.csv"))
s=(t/'spot16.py').read_text().replace('actual16','actual17').replace('smoke16','smoke17').replace('results16','results17').replace('revision=S16','revision=S17')
(t/'spot17.py').write_text(s)
s=(t/'panel16.py').read_text().replace('pilot16','pilot17').replace('long16','long17').replace('ritual16','ritual17').replace('plus16','repeat17').replace('roster16','roster17')
i=s.index('    roster17.update');j=s.index('    keys=',i)
s=s[:i]+'''    roster17.update({'S16-35':('s16_expandB',r/'versions/S16',35),'S17-36':('s17_cut',r/'versions/S17',36),
                     'S17-37':('s17_budget',r/'versions/S17',37),'S17-38':('s17_coeff',r/'versions/S17',38)})
'''+s[j:]
i=s.index("    if group=='repeat17':");j=s.index('    root=r/',i)
s=s[:i]+s[j:]
(t/'panel17.py').write_text(s)
s=(t/'next16.sh').read_text().replace('16','17').replace('py" 34','py" 36').replace('py" 35','py" 37').replace('spot17-34','spot17-36').replace('spot17-35','spot17-37').replace('five short streams OK','three short streams OK')
(t/'next17.sh').write_text(s)
print('S17 control and paired timing sources ready')
