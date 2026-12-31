from batch101 import *
from wide101 import inject,inline
if not (R/'G1/decoded.csv').exists():
    inject();inline('G1','G','width');batch('G1','G','width')
import inspect101
sys.argv=['inspect101.py']
inspect101.test()

