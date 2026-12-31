"""Rebuild discarded NumPy scratch matrices in the archived TQ7 work directory."""
import patch7, lift7, slope7, edge7, masks7, feedback4
from bank7 import learn,dev7,eval7,test,cd
def refill(k):
 if not (cd(k)/'x.npy').is_file():
    patch7.inputs(k,k in eval7 or k in feedback4.cases())
 if k in learn+dev7:
    lift7.table(k)
    edge7.edges(k)
    masks7.pre(k)
 if k in learn+dev7+eval7:slope7.run(k)
if __name__=='__main__':
 for k in learn+dev7+test+eval7+feedback4.cases():refill(k)
