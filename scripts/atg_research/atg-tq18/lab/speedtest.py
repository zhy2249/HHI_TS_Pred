from runner import *
def check(m,tag,k,cpu,seq=titles[0]):
 ctrl=root/'spot'/seq/f'0_{m}'
 u=load(ctrl/'plan.json')
 y=root/'speed'/f'{m}{tag}'/'EncoderApp' if tag else exe(m,'Encoder')
 p=root/'speedrun'/seq/f'{m}{tag}'/str(k);p.mkdir(parents=True,exist_ok=True)
 cmd=u['cmd'];cmd[0]=str(y)
 if not (p/'enc.log.time.json').is_file():run(cmd,cpu,p,'enc.log')
 log=(p/'enc.log').read_text()
 assert sha(ctrl/'stream.bin')==sha(p/'stream.bin') and sha(p/'enc.yuv')==load(ctrl/'ok.json')['recon'],p
 elapsed=float(re.search(r'Total Time:\s*([\d.]+)',log)[1])
 diag=re.findall(r'^REPAIR .*$',log,re.M)
 print(stamp(),m,tag,k,seq,elapsed,diag,flush=True)
 return elapsed
if __name__=='__main__':
 for m in ['B0','D0']:check(m,'P',0,11)
