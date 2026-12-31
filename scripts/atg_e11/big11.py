from factory11 import *
if __name__=='__main__':
    for i in range(1000):
        if (R/'B3/decoded.csv').is_file():break
        time.sleep(2)
    assert (R/'B3/decoded.csv').is_file()
    for tag,key in [('B4','all'),('B5','rich')]:compile_model(tag,key)

