"""A small independent example of PROJECT-08. Run: python -m project08_outcomes_logic.demo"""

from project08_outcomes_logic import implication, outcome, shared

if __name__ == "__main__":
    print(outcome("main-journey", (2, 2, 2), "success", 2))
    print(outcome("main-journey", (3, 3, 3), "disappointment", 2))
    print(outcome("not-arrived", None, None, None))
    items = {"E1": {"success", "affine"}, "E2": {"success", "curved"}, "E3": {"disappointment", "affine"}}
    print("shared", shared(items))
    print("success => affine", implication(items, ["success"], ["affine"]))
    print("incomplete => success", implication(items, ["incomplete"], ["success"]))
