"""A small independent example of PROJECT-09. Run: python -m project09_common_language.demo"""

from project01_ordered_units import chain_from_composition
from project09_common_language import Reading, differences, project

if __name__ == "__main__":
    def reading(name, composition):
        return Reading(name, composition, (8, 12, 6), chain_from_composition([8, 12, 6]), ("A", "A", "B", "B", "B", "B"))
    one, two = reading("E1", (2, 2, 2)), reading("E2", (3, 2, 1))
    for name, (chain, unit) in project(one).items():
        print(name, chain.N, chain.cuts, unit)
    print("same chain:", one.skeleton == two.skeleton, " differs in:", differences(one, two))
