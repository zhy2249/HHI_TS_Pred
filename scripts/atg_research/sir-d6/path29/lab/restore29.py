from twentynine import *
import table29,split29,types29,plan29,build29
if __name__=='__main__':
 (r29/'logs').mkdir(exist_ok=True)
 table29.setup29();types29.source();split29.setup(True)
 cards=build29.pack();build29.replay(cards)
 plan29.prep();plan29.initial();plan29.paper()
