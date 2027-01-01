"""A small independent example of PROJECT-02. Run: python -m project02_uniform_fitting.demo"""

from fractions import Fraction as F

from project02_uniform_fitting import FitMode, Interval, RowData, boundaries, fit, skeleton

if __name__ == "__main__":
    row = RowData("drum", ((Interval(0, F(3, 2)), Interval(F(3, 2), 2)), (Interval(3, 4),)))
    for mode in FitMode:
        made = fit(boundaries(row, mode))
        print(mode.value, "width", made.lattice.width, "offset", made.lattice.offset, "indices", made.indices)
    print("blocks", [(block.kind, block.length) for block in skeleton(row).blocks])
    print("one point:", fit((F(5),)).reason)
