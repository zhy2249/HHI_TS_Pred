from fresh104 import *
import fcntl
def hold(tag):
    # This lock is independent of the RDO development cases.
    with (folder/(tag+'.lock')).open('a')as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        define()
        z=dict(tag=tag,selection='C/E development, held-out positions only used for verification',apps=json.loads((R/'versions'/tag/'identity.json').read_text()),scope=sha(folder/'scope.json'))
        seal=folder/('freeze_'+tag+'.json')
        assert not seal.exists()or json.loads(seal.read_text())==z
        write(seal,json.dumps(z,indent=1));sync()
        print('frozen',tag,sha(seal),flush=True)
        for i in range(500):
            if len(list((R/'price/J1R3').glob('*/verified.json')))>=4:break
            time.sleep(3)
        assert len(list((R/'price/J1R3').glob('*/verified.json')))>=4
        os.environ['E104_LANE']='1'
        start(tag)
if __name__=='__main__':hold('L1')
