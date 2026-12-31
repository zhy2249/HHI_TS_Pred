from validate import *
from streams import nal
compact=root/'light'
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 while not(compact/'pass.json').exists() or not(tables/'open_points.csv').is_file():time.sleep(4)
 sig=idx(read('open_points'),'case','method')
 app=compact/'DecoderApp'
 results=[]
 for k in cat:
  trial=root/'lite'/k
  x=imageof('R3',3,7,k);expect=sig[k,'R3_six']
  assert sha(x)==expect['digest']
  r=run([app,'-b',x,'--SEIDecodedPictureHash=1'],trial,'decode',4)
  text=(trial/'decode.log').read_text()
  assert 'identity=0xE625'in text
  assert re.findall(r'\[MD5:([\w,]+),\(OK\)\]',text)==cases[k]['md5']
  results.append(dict(case=k,model='R3-only',app=sha(app),stream=sha(x),md5=cat[k]['frames'],kib=r['kib']))
 write(tables/'small_image.csv',results);log('all',len(results))
 bad=subprocess.run([app,'-b',imageof('R2',2,7,k)],capture_output=True)
 assert bad.returncode and 'mismatch'in (bad.stdout+bad.stderr).decode(errors='replace')
 while not(root/'native/R3_six/LB/ok.json').exists():time.sleep(2)
 path=root/'native/R3_six/LB';target=root/'lite/native';cmd=rd(path/'enc.cmd');cmd[3]=str(compact/'EncoderApp')
 run(cmd[3:],target,'enc',8)
 assert (target/'v.bin').read_bytes()==(path/'v.bin').read_bytes()
 assert (target/'enc.yuv').read_bytes()==(path/'enc.yuv').read_bytes()
 put(tables/'small_checks.csv','encoder,stream,recon,negative\n'+','.join([sha(compact/'EncoderApp'),sha(target/'v.bin'),sha(target/'enc.yuv'),'R2-rejected'])+'\n')
 log('compact passed')
