"""Continue one inactive short window only. fresh.one() enforces the per-destination process lock."""
from fresh import *
def resume(qp):
    assert qp in (22,27,32,37)
    if not d.exists():raise RuntimeError('missing batch')
    os.environ.update(E4_INTERVAL='72',E4_QUEUE_LOCK=str(d/'ckpt.lock'))
    print(time.ctime(),qp,'start task',flush=True)
    one(qp)
    print(time.ctime(),qp,'done',flush=True)
if __name__=='__main__':resume(int(sys.argv[1]))

