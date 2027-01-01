"""A small independent example of PROJECT-03. Run: python -m project03_subdivisions_cycles.demo"""

from fractions import Fraction as F

from project02_uniform_fitting import Lattice
from project03_subdivisions_cycles import merge

if __name__ == "__main__":
    for offset in (F(1), F(5, 4)):
        made = merge(Lattice(F(0), F(2)), Lattice(offset, F(3, 2)))
        print("M1 width", made.m1.width, "units", made.units, "|", made.m2)
        print("  union", made.union and (made.union.chain.cuts, "uniform" if made.union.uniform else "not uniform"))
