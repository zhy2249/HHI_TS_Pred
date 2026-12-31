from segment101 import *
assert (root/'probe.yuv').stat().st_size==2*256*256*3//2
dump(root/'wave.csv',job('wpp'));sync()
