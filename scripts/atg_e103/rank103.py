from common103 import *
from signature import process
jobs=['C1','C2','D1','D2','D3','D4','E1','E2']
for t in jobs:
    data=json.loads((R/t/'version.json').read_text());base=R/data['phase']/data['model']
    if not (R/'map'/t/'rank.csv').exists()or len(rows(R/'map'/t/'rank.csv'))!=20:process(t,base)
print('rank verified')
