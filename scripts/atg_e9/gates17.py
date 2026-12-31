"""Version guards and fixed-path evidence. Only launches DecoderApp plus EncoderApp --help."""
from combine import *
import tempfile
def controls():
    exe=r/'versions/S17'
    scenarios=[({},29),({'HHI_ATG_E81':'0'},0),({'HHI_ATG_E81':'1'},1),({'HHI_ATG_E81':'3'},3),({'HHI_ATG_E83':'1'},5)]
    scenarios+=[({'HHI_ATG_E85':str(k)},6+k)for k in range(1,6)]
    scenarios+=[({'HHI_ATG_E9':str(k)},11+k if k else 0)for k in range(39)]
    scenarios+=[({'HHI_ATG_E9':s},-1)for s in ('39','99','100','1x','','-1','00','01','+4','0x1','3x')]
    scenarios+=[({'HHI_ATG_E9':'6',k:'0'},-1)for k in ('HHI_ATG_E81','HHI_ATG_E83','HHI_ATG_E85')]
    outcomes=[]
    def row(app,k,env,mode,exit_,frames):
        outcomes.append(dict(version=k,app=app.name,sha=sha(app),env=json.dumps(env,sort_keys=True),mode=mode,status=exit_,frames=frames))
    for env,mode in scenarios:
        app=exe/'EncoderApp'
        z=subprocess.run([app,'--help'],env=dict(clean(),**env),capture_output=True)
        out=(z.stderr+z.stdout).decode(errors='replace')
        assert f'ATG E9 encoder compiled=18 revision=S17 mode={mode}\n'in out,(env,mode,out[:300])
        if mode<0:
            assert z.returncode==2 and 'Invalid, conflicting' in out
        else:assert f'ATG E8.1 encoder compiled=3 mode={mode}\n'in out and z.returncode in (0,1)
        row(app,'S17',env,mode,z.returncode,0)
    key='lowdelay_RaceHorsesC_s224_f3_q37'
    cases={0:r8/'streams'/key/'v0.bin',1:r8/'streams'/key/'v1.bin',3:r8/'streams'/key/'v3.bin',5:r8/'streams'/key/'v5.bin',7:r8/'streams'/key/'v7.bin',8:r8/'streams'/key/'v8.bin',9:r8/'s-streams'/key/'v9.bin',10:b8/'clock3'/key/'v10.bin',11:b8/'clock3'/key/'v11.bin'}
    for i,folder in enumerate(('R0','s1_full','s1_med','s1_lite','s2_high','s2_med','s2_lite','s3_synth','s3_rich','s8_joint','s8_fused','s8_fused_hi','s8_leaf','s9_pressure','s9_early','s9_adaptive','s9_node64','s10_pair','s10_range','s10_pairLite','s10_metadata','s13_high','s13_high_intra','s13_lite','s13_full','s14_merge','s14_both','s14_plain','s14_delta','s14_peak','s16_main','s16_batch','s16_light','s16_expand','s16_expandB','s17_cut','s17_budget','s17_coeff')):cases[12+i]=r/folder/key/'stream.bin'
    info=json.loads((r8/'data'/key/'ready.json').read_text())
    with tempfile.TemporaryDirectory(dir=r)as folder:
        tmp=Path(folder)
        for mode,path in cases.items():
            options=[(exe/'DecoderApp','S17',{},True)]
            if mode>=12:
                options+=[(exe/'DecoderAnalyserApp','S17',{},True),(exe/'DecoderApp','S17',{'HHI_ATG_E82':'0'},True),(m/'DecoderApp','M',{},False)]
            if mode>=16:options.append((r/'versions/S1/DecoderApp','S1',{},False))
            if mode>=19:options.append((r/'versions/S2/DecoderApp','S2',{},False))
            if mode>=21:options.append((r/'versions/S3/DecoderApp','S3',{},False))
            if mode>=25:options.append((r/'versions/S8/DecoderApp','S8',{},False))
            if mode>=29:options.append((r/'versions/S9/DecoderApp','S9',{},False))
            if mode>=33:options.append((r/'versions/S10/DecoderApp','S10',{},False))
            if mode>=37:options.append((r/'versions/S13R1/DecoderApp','S13R1',{},False))
            if mode>=42:options.append((r/'versions/S14/DecoderApp','S14',{},False))
            if mode>=47:options.append((r/'versions/S16/DecoderApp','S16',{},False))
            for app,k,env,ok in options:
                z=subprocess.run([app,'-b',path,'-o',tmp/'reco.yuv'],env=dict(clean(),**env),cwd=tmp,capture_output=True)
                out=(z.stderr+z.stdout).decode(errors='ignore')
                md=re.findall(r'\[MD5:([a-f0-9,]+),\(OK\)\]',out)
                if ok:
                    assert z.returncode==0 and info['md5']==md and f'ATG E8.1 SPS mode={mode}\n'in out,(mode,k,out[-500:])
                    assert sha(tmp/'reco.yuv')==sha(r8/'native'/key/'v7/rec.yuv')
                else:assert z.returncode!=0 and 'unknown ATG path model'in out
                row(app,k,env,mode,z.returncode,len(md))
    save(r/'gates17.csv',outcomes)
    print('controls',len(outcomes),flush=True)
if __name__=='__main__':controls()

