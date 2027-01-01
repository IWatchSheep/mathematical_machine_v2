"""A small independent example of PROJECT-07. Run: python -m project07_journeys.demo"""

from project07_journeys import StoryGraph, episode, journey, phases

if __name__ == "__main__":
    graph = StoryGraph(frozenset("ABCG"), frozenset({("A", "B"), ("B", "C"), ("C", "G"), ("G", "C")}))
    for path in ("ABCG", "ABC", "ABCGC"):
        print(path, journey(graph, list(path), {"G"}))
    found = phases(journey(graph, list("ABCG"), {"G"}), {1: "x", 2: "y", 3: "z"}, {"x": ("A", 0, 4), "y": ("A", 4, 8), "z": ("B", 8, 12)})
    made = episode(found, 12, 4, (0, 1, 4))
    print("skeleton", made.skeleton.N, made.skeleton.cuts, "terminal", made.terminal_steps)
