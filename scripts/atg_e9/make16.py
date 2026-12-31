from filter16 import *
def setup16():
    s=(t/'actual14.py').read_text()
    s=s.replace('from emit14 import modes','from filter16 import p16 as modes, names16, run, run16, hold16')
    s=s.replace("versions/S14';folder=r/'results14'","versions/S16';folder=r/'results16'")
    s=s.replace("versions=[('s14_'+label,'region14_'+label,v)for v,label in modes.items()]","versions=names16")
    s=s.replace('bd8c84bfb171d7db66a972159082b936994c9cfeb5935928d55c1793a4965856','4957745c0558893900602effc26d57dd6fbad51ca46f498a5af93750317efd7a')
    s=s.replace('freeze14.json','freeze16.json')
    i=s.index('def setup():');j=s.index('def check():')
    s=s[:i]+'''def prepare():
    verify();load()
    header=r/'states16/evidence_hold.csv'
    if not header.is_file()or header.stat().st_size==0:run16(hold16)
    evidence=rows(header)
    assert all(sha(r/'states16'/x['case']/(x['frame']+'.u32'))==x['hash']for x in evidence)
    if not (r/'cost16_late/points.csv').exists():run(hold16,'late')
    for sc,k,n,p in inventory():
        if sc in alltags:
            for name,source,v in versions:link(k,n,name,source)
    plans=[('s14_merge','s14_merge',0xe92a),('s14_plain','s14_plain',0xe92c),('s14_peak','s14_peak',0xe92e),('s13_high','s13_high',0xe926)]+[(x,x,0xe910+v)for x,_,v in versions]
    price9.rates9(plans,folder,alltags,True,'s14_merge')
    a=rows(folder/'points.csv');prev={(v['case'],v['name']):v for v in rows(r/'results14/points.csv')}
    assert len(a)==11*61
    for v in a:
        old=prev.get((v['case'],v['name']))
        if old:assert old['sha256']==v['sha256'] and old['bits']==v['bits']
    subprocess.run(['sync','-f',r],check=True)
''' +s[j:]
    s=s.replace("app_info('S14')","app_info('S16')").replace("in [26,28,29,27,30]","in [34,35,31,33,32]").replace("name='s14_'+modes","name='s16_'+modes")
    s=s.replace("opt+'14.lock'","opt+'16.lock'").replace('gates14','gates16').replace('==298','==363')
    (t/'actual16.py').write_text(s)
    s=(t/'gates14.py').read_text().replace('versions/S14','versions/S16').replace('range(31)','range(36)').replace("('31','99'","('36','99'").replace('revision=S14','revision=S16').replace("'S14'","'S16'")
    s=s.replace("'s14_peak'))","'s14_peak','s16_main','s16_batch','s16_light','s16_expand','s16_expandB'))")
    s=s.replace('            for app,k,env,ok in options:',"            if mode>=42:options.append((r/'versions/S14/DecoderApp','S14',{},False))\n            for app,k,env,ok in options:")
    assert 's16_expandB' in s
    (t/'gates16.py').write_text(s.replace("gates14.csv","gates16.csv"))
    s=(t/'spot14.py').read_text().replace('actual14','actual16').replace('smoke14','smoke16').replace('results14','results16').replace('revision=S14','revision=S16')
    (t/'spot16.py').write_text(s)
    s=(t/'panel14.py').read_text().replace('pilot14','pilot16').replace('long14','long16').replace('ritual14','ritual16').replace('plus14','plus16').replace('roster14','roster16')
    i=s.index('    roster16.update');j=s.index('    keys=',i)
    s=s[:i]+'''    roster16.update({'S14-26':('s14_merge',r/'versions/S14',26),'S16-31':('s16_main',r/'versions/S16',31),
                     'S16-34':('s16_expand',r/'versions/S16',34),'S16-35':('s16_expandB',r/'versions/S16',35)})
'''+s[j:]
    i=s.index('        roster16.update');j=s.index('    root=r/',i)
    s=s[:i]+'''        roster16.update({'S14-26':('s14_merge',r/'versions/S14',26),'S14-28':('s14_plain',r/'versions/S14',28),
                         'S16-32':('s16_batch',r/'versions/S16',32),'S16-33':('s16_light',r/'versions/S16',33)})
''' +s[j:]
    (t/'panel16.py').write_text(s)
    s=(t/'next14.sh').read_text().replace('14','16').replace('b16 prep16','build16 prep16').replace('py" 26','py" 34').replace('py" 28','py" 35').replace('spot16-26','spot16-34').replace('spot16-28','spot16-35')
    (t/'next16.sh').write_text(s)
if __name__=='__main__':setup16()
