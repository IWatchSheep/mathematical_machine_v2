"""A small independent example of PROJECT-04. Run: python -m project04_row1.demo"""

from fractions import Fraction as F

from project02_uniform_fitting import FitMode, Interval, Lattice, RowData
from project04_row1 import Piece, build_row1

if __name__ == "__main__":
    row = RowData("only", ((Interval(0, F(5, 4)), Interval(F(5, 4), 2)),))
    for end in (F(7, 2), F(15, 4), None):
        made = build_row1(Lattice(F(0), F(1, 2)), FitMode.G, ((row, "B"),), Piece(0, 4, terminal_end=end))
        print("columns", made.column_count, "terminal", made.terminal.status, made.terminal.n1)
    print([(str(a.t), a.kind, a.index if type(a.index) is int else "non-aligned") for a in made.alignments])
