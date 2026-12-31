"""Preserve the last few usable local images for this non-timed window only."""
from foundation import *
import fcntl,time,shutil
def retain():
    folder=r/'rescue';folder.mkdir(exist_ok=True)
    with (folder/'retain.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for cycle in range(240):
            active=False
            for qp in (22,27,32):
                point=r/f'fresh/lowdelay_RitualDance_s256_f8_q{qp}'
                if (point/'ok.json').exists():continue
                with (point/'lock').open('a')as qlock:
                    try:fcntl.flock(qlock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    except BlockingIOError:active=True
                with (r/'fresh/ckpt.lock').open('a') as barrier:
                    fcntl.flock(barrier,fcntl.LOCK_EX)
                    for image in point.glob('ckpt_EncoderApp_*.dmtcp'):
                        info=image.stat()
                        if info.st_size<100000000:continue
                        dst=folder/f'p{qp}_t{info.st_mtime_ns}'
                        if (dst/'checkpoint.json').exists():continue
                        dst.mkdir(exist_ok=True)
                        backup=dst/image.name
                        if not backup.exists():os.link(image,backup)
                        meta=dict(q=qp,engine='4.1.1' if qp in (22,32) else '4.2.0',size=info.st_size,mtime_ns=info.st_mtime_ns)
                        for item in ['plan.json','stream.bin','rec.yuv','encode.log']:
                            shutil.copyfile(point/item,dst/item)
                            meta[item]=sha(dst/item)
                        meta['pocs']=(dst/'encode.log').read_bytes().count(b'POC ')
                        (dst/'checkpoint.json').write_text(json.dumps(meta,indent=2))
                        subprocess.run(['sync','-f',folder],check=True)
                        print(time.ctime(),dst.name,meta['pocs'],flush=True)
            if not active:
                time.sleep(3)
                if all((r/f"fresh/lowdelay_RitualDance_s256_f8_q{qp}/ok.json").exists() for qp in (22,27,32)):break
            if len(list(folder.glob('*/checkpoint.json')))>=72 or shutil.disk_usage(r).free<100*1024**3:break
            time.sleep(20)
if __name__=='__main__':retain()
