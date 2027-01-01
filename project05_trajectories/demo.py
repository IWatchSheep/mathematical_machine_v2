"""A small independent example of PROJECT-05. Run: python -m project05_trajectories.demo"""

from project05_trajectories import census, trajectory

if __name__ == "__main__":
    for parts in ((2, 2, 2), (3, 2, 1), (1, 2, 3), (2, 1, 3)):
        made = trajectory(parts)
        print(parts, made.shapes, " ".join(str(height) for height in made.samples["polygon"]))
    print("all 32 structures on 6 columns:", census(6))
