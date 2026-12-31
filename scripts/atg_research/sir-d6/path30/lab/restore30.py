from thirty import *
import pack30,shapes30,flexscore30,transfer30,scripts30
if __name__=='__main__':
 (r30/'logs').mkdir(exist_ok=True)
 shapes30.emit();flexscore30.emit();transfer30.generate();transfer30.quantized()
 scripts30.generate()
 cards=pack30.pack();pack30.replay(cards)
