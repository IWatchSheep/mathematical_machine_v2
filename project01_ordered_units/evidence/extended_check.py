from itertools import combinations, product
from math import gcd,lcm
from project01_ordered_units import *
chains=pairs=0
for n in range(1,10):
    ks=[frozenset(c) for r in range(n) for c in combinations(range(1,n),r)]
    records={k:chain_from_cuts(n,sorted(k)) for k in ks}
    assert {c.cuts for c in all_segmented_chains(n)}=={tuple(sorted(k)) for k in ks}
    for k,c in records.items():
        b=[0,*sorted(k),n]; parts=tuple(y-x for x,y in zip(b,b[1:])); assert block_lengths(c)==parts; assert chain_from_composition(parts)==c; assert classify(c).is_equal==(len(set(parts))==1); chains+=1
    for a,b in product(ks,repeat=2):
        x,y=records[a],records[b]
        assert refines(x,y)==(a>=b); assert boolean_join(x,y).cuts==tuple(sorted(a|b)); assert boolean_meet(x,y).cuts==tuple(sorted(a&b)); pairs+=1
print('chains',chains,'pairs',pairs)
class BadInt(int):
    def __lt__(self,o): return False
    def __le__(self,o): return False
    def __ge__(self,o): return False
    def __gt__(self,o): return False
class BadTuple(tuple):
    def __iter__(self): return iter(())
class BadChain(Chain): pass
for f,args in [(validated_chain,(BadInt(0),())),(validated_chain,(4,BadTuple((0,)))),(block_lengths,(object.__new__(BadChain),))]:
    try: f(*args)
    except TypeError: pass
    else: raise AssertionError((f,args))
print('3 targeted boundary rejections passed')
