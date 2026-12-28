"""Shows the 300 digit pictures that go in, and the groups that come out.   python show_digits.py [seed]
Writes digits-input.png and digits-output.png. The data comes with scikit-learn."""
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import load_digits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from abstractor import abstract  # noqa: E402

WIDE = 30  # pictures in a row


def sheet(pictures):
    """lay the pictures side by side on one white sheet"""
    rows = -(-len(pictures) // WIDE)
    page = np.zeros((rows * 10, WIDE * 10))
    for k, p in enumerate(pictures):
        r, c = divmod(k, WIDE)
        page[r * 10 + 1:r * 10 + 9, c * 10 + 1:c * 10 + 9] = p
    return page


def draw(groups, titles, heading, file):
    sheets = [sheet(g) for g in groups]
    fig, axes = plt.subplots(len(sheets), 1, figsize=(11, sum(len(s) for s in sheets) / 27 + .55 * len(sheets) + .5),
                             height_ratios=[len(s) for s in sheets], squeeze=False, layout="constrained")
    fig.suptitle(heading, fontsize=14, fontweight="bold")
    for a, s, title in zip(axes[:, 0], sheets, titles):
        a.imshow(s, cmap="gray_r", vmin=0, vmax=16)
        a.set_title(title, loc="left", fontsize=11)
        a.set_xticks([]); a.set_yticks([])
    fig.savefig(HERE / file, dpi=130)
    plt.close(fig)


digits = load_digits()
chosen = np.random.default_rng(1).choice(len(digits.images), 300, replace=False)
pictures, truth = digits.images[chosen], digits.target[chosen]
tree = abstract(pictures, seed=int(sys.argv[1]) if len(sys.argv) > 1 else 0)  # it never sees truth
print(tree)
leaves = sorted(tree.leaves, key=len)
titles = []
for k, leaf in enumerate(leaves, 1):
    inside = sorted(Counter(truth[leaf.items].tolist()).items(), key=lambda x: -x[1])
    titles.append(f"Group {k}: {len(leaf)} pictures.   Correct answers: " + ", ".join(f"{n} × '{d}'" for d, n in inside))
    print(titles[-1])
draw([pictures], ["300 pictures, mixed. The program gets no answers."], "INPUT", "digits-input.png")
draw([pictures[leaf.items] for leaf in leaves], titles, "OUTPUT: the groups the program made", "digits-output.png")
