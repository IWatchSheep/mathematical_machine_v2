"""A small independent example of PROJECT-06. Run: python -m project06_divisibility.demo"""

from project06_divisibility import analyse, pair_check

if __name__ == "__main__":
    for value in (1, 5, 6, 12):
        made = analyse(value)
        print(value, made.kind, "divisors", made.divisors, "tau", made.tau, "B", made.coprime_count, "squarefree", made.squarefree)
    print("square factors of 12:", analyse(12).square_factors)
    print("4 and 3:", pair_check(4, 3), " 8 and 6:", pair_check(8, 6))
