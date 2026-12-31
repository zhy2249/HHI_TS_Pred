from twentyone import *
def instrument():
 v=(lab18/'run18.hpp').read_text()
 v=v.replace('namespace direct18{','namespace observation21{\nusing namespace direct18;')
 v=v.replace(' __m256i xx{},ss{};', ' __m256i xx{},ss{},orientation{};').replace('xx=x;ss=p;', 'xx=x;ss=p;orientation=d;')
 put(lab21/'look21.hpp',v)
if __name__=='__main__':instrument()
