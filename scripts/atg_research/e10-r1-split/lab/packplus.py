from extra_source import *
import archive as ar
import tempfile
allout=root/'release/all'
def pack():
 allout.mkdir(exist_ok=True)
 ar.proj=extra;ar.release=allout;ar.tables=plus
 ar.use=ar.use.replace('FD2 · R1','FD2 · R1 + X7').replace('默认 201','原 210 版默认 201').replace('| 209、210 | S1 与 X6 |','| 209、210 | S1 与 X6 |\n| 211 | X7，只替换 N5。扩展包默认，0xC8D3 |').replace('## 选择与构建','原 210 模式的身份与选路保留。模式 211 是在已观察全部片段后补测的 X7。请用本扩展版的非零解码器读 211。原 210 模式的两个不同头文件和对照清单另保存在工程包 HHI/FD2-base210/，仅用于复现基版计时。\n\n## 选择与构建')
 old=extra/'FD2-base210'
 for e in get('x7_changes'):
  v=proj/e['path'];assert sha(v)==e['before'] and sha(extra/e['path'])==e['after']
  f=old/e['path'];f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(v,f)
 ar.code()
 shutil.copyfile(plus/'code.csv',tables/'x7_code.csv')
 dr=allout/'FD2-HHI.zip'
 with zipfile.ZipFile(dr,'a',zipfile.ZIP_DEFLATED)as z:
  for q in old.rglob('*'):
   if q.is_file():z.write(q,'HHI/'+str(q.relative_to(extra)))
 with tempfile.TemporaryDirectory(dir=root/'work')as t:
  with zipfile.ZipFile(dr)as z:
   assert not z.testzip()
   z.extractall(t)
  with zipfile.ZipFile(allout/'source.zip')as z:
   assert len(z.namelist())==324 and all(s.startswith('source/')for s in z.namelist())
   for q in get('x7_code'):
    assert q['sha256']==sha(Path(t)/'HHI'/q['path'])==hashlib.sha256(z.read(q['path'])).hexdigest()
  run(['cmake','--preset','vscode-r','-G','Unix Makefiles','-DNX2_ENABLE_LINK_TIME_OPT=OFF'],Path(t)/'HHI','config')
 assert len(rows(extra/'FD2-modes.csv'))==211
 write(tables/'archives.csv',[dict(variants=n,zip=f.name,size=f.stat().st_size,sha256=sha(f))for n,path in [(210,root/'release'),(211,allout)]for f in [path/'source.zip',path/'FD2-HHI.zip']])
 print('final 211-mode archive',sha(dr))
if __name__=='__main__':pack()
