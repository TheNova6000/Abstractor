"""Groups 101 animals by 16 traits, without their classes, and draws the groups.   python show_animals.py [seed]
Writes animals-output.png. Data: Zoo, UCI Machine Learning Repository, in data/zoo/zoo.data."""
import sys
import textwrap
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from abstractor import abstract  # noqa: E402

TRAITS = "hair feathers eggs milk airborne aquatic predator toothed backbone breathes venomous fins legs tail domestic catsize".split()
CLASS = {1: ("mammal", "#b4472e"), 2: ("bird", "#2a6fbb"), 3: ("reptile", "#4d8a2f"), 4: ("fish", "#0f8b8d"),
         5: ("amphibian", "#8a5fbf"), 6: ("insect", "#b8860b"), 7: ("other invertebrate", "#555555")}

rows = [line.split(",") for line in (HERE.parents[1] / "data/zoo/zoo.data").read_text().splitlines() if line.strip()]
names = [r[0] for r in rows]
traits = np.array([r[1:-1] for r in rows], int)  # the class, in the last column, is left out
truth = [int(r[-1]) for r in rows]

if __name__ == "__main__":
    tree = abstract(traits, kind="traits", seed=int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    print(tree)
    lines = []  # (words, colour, bold)
    for k, leaf in enumerate(sorted(tree.leaves, key=len, reverse=True), 1):
        inside = Counter(truth[i] for i in leaf.items).most_common()
        print(f"\nGroup {k}: {len(leaf)}", {CLASS[c][0]: n for c, n in inside})
        same = [f"{t}={traits[leaf.items[0], c]}" for c, t in enumerate(TRAITS) if len(set(traits[leaf.items, c])) == 1]
        print("  all share:", ", ".join(same))
        lines.append((f"Group {k}: {len(leaf)} animals", "black", True))
        for c, _ in inside:
            members = ", ".join(names[i] for i in leaf.items if truth[i] == c)
            print("  ", CLASS[c][0] + ":", members)
            lines += [(part, CLASS[c][1], False) for part in textwrap.wrap(f"{CLASS[c][0]}: {members}", 118)]
        lines.append(("", "black", False))
    fig = plt.figure(figsize=(11, .235 * len(lines) + .9))
    fig.text(.02, 1 - .3 / fig.get_figheight(), "OUTPUT: 101 animals, grouped by traits only. Colours show the real class.", fontsize=13, fontweight="bold")
    for n, (words, colour, bold) in enumerate(lines):
        fig.text(.02, 1 - (.7 + .235 * n) / fig.get_figheight(), words, color=colour, fontsize=10.5, fontweight="bold" if bold else "normal")
    fig.savefig(HERE / "animals-output.png", dpi=130)
