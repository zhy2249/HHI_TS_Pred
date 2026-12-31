"""One independent count-verified job using the original project's tested 4.1.1 checkpoint pair."""
from foundation import *
import fresh
from resume_point import resume
installed=main.parent/'HHI_TS_decoder_r20/runs/ts_recovery_20261212_boot/bounded_heap'
tools=installed/'tools/bin'
assert sha(tools/'mtcp_restart')==json.loads((installed/'verified.json').read_text())['loader']
assert '4.1.1' in subprocess.check_output([tools/'dmtcp_restart','--version'],text=True)
if __name__=='__main__':
    fresh.tools=tools
    resume(int(sys.argv[1])if len(sys.argv)>1 else 32)
