"""Independent design predicates only; not sorter implementation or acceptance tests."""
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from tempfile import TemporaryDirectory
import os

assert sorted([10, 2]) == [2, 10]
assert sorted(['row2', 'row10']) == ['row10', 'row2']
assert Fraction(1,2) < Fraction(3,2)
assert Fraction(2,2) == 1  # mathematical equality, not valid wire spelling
assert (2 < 2) is False
assert (('R2',1) in {('R2',0),('R3',1)}) is False
rows = [(('row2',0,1),Fraction(3,2),Fraction(2)),(('row2',0,0),Fraction(0),Fraction(3,2))]
for order in permutations(rows):
    assert sorted(order) == list(reversed(rows))
print('Typed order, exact relations, composite FK and two row permutations: matched')
assert list(range(1,3)) == [1,2] # deleting last of 1,2,3 leaves no gap
assert [1,3] != list(range(1,4))
print('Tail deletion leaves contiguous prefix; middle deletion leaves gap')
with TemporaryDirectory() as directory:
    root=Path(directory); a=root/'a'; b=root/'b'; final=root/'final'
    a.write_bytes(b'first'); b.write_bytes(b'second'); os.link(a,final); a.unlink()
    try: os.link(b,final)
    except FileExistsError: pass
    else: raise AssertionError('existing final replaced')
    assert final.read_bytes()==b'first' and final.stat().st_nlink==1
print('Linux no-overwrite hard-link primitive: passed (not STORE)')
