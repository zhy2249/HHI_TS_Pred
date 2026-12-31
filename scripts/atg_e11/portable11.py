from resources11 import *
import smoke11,zipfile
def run():
    while not (R/'source-packages.json').is_file():time.sleep(3)
    tmp=R/'fromzip';tmp.mkdir(exist_ok=True)
    folder=tmp/'HHI'
    zf=R/'delivery/E11-T1-HHI.zip'
    assert sha(zf)==json.loads((R/'source-packages.json').read_text())[zf.name]
    if not(tmp/'ok').exists():
        with zipfile.ZipFile(zf)as zip:zip.extractall(tmp)
        write(tmp/'ok',sha(zf))
    assert (tmp/'ok').read_text()==sha(zf)
    subprocess.run(['sha256sum','--status','-c','E11-SHA256SUMS'],cwd=folder,check=True)
    if not (tmp/'built').exists():
        with (tmp/'make.log').open('w')as fp:
            subprocess.run(['make','-j'],check=True,cwd=folder,env=dict(clean(),HHI_JOBS='5'),stdout=fp,stderr=fp)
        write(tmp/'built',sha(tmp/'make.log'));sync()
    evidence=[]
    for tag in release+['T1_off']:
        mark=tmp/(tag+'.json')
        if not mark.exists():
            if tag.startswith('T1'):place=folder
            else:
                p=R/'versions'/tag;place=tmp/tag;place.mkdir(exist_ok=True)
                (place/'bin').mkdir(exist_ok=True)
                for t,dest in [('bin/release',p),('cfg',p/'HHI/cfg')]:
                    if not (place/t).exists():(place/t).symlink_to(dest,target_is_directory=True)
            rec=smoke11.test(place,tag,{})
            if tag=='T1_off':assert rec['stream']==json.loads((R/'off/proof.json').read_text())['synthetic'][0][0]
            elif tag!='D1':assert rec['samples']==json.loads((R/'off/proof.json').read_text())['synthetic'][0][1]
            write(mark,json.dumps(rec));sync()
        evidence.append(json.loads(mark.read_text()))
    dump(test/'portable.csv',evidence)
    print('fresh package and all candidates verified');sync()
if __name__=='__main__':run()
