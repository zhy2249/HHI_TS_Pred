from base import *
prog=(U/'scripts/ts_fixed_analyze.py').read_text()
src=(V/'verifycode').read_text()+'\n# Integration from HHI scripts/ts_fixed_analyze.py\n'+prog[prog.index('def pchip_integral('):prog.index('def self_test(')]+'\nif __name__=="__main__":checks()\n'
synced(V/'verify.py',src)
