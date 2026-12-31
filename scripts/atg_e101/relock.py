from native101 import *
for i in range(100):
    log=R/'fixC1.log'
    if log.is_file():
        s=log.read_text()
        if 'gmake[1]: Leaving' in s and 'Built target EncoderApp'in s:break
        if 'error:'in s:raise ValueError('build')
    time.sleep(2)
else:raise ValueError('build timeout')
lock('C1','C','strong',False)
