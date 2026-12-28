"""The real tree of the animals beside the tree the program made.   python show_trees.py [seed]     Writes animals-trees.png.
Real tree: the 7 classes come with the data; "backbone / no backbone" above them is school biology, added by us."""
import sys
from collections import Counter

from show_animals import CLASS, HERE, abstract, names, plt, traits, truth

SHORT = {1: "mammals", 2: "birds", 3: "reptiles", 4: "fish", 5: "amphibians", 6: "insects", 7: "other invert."}
ONE = {c: s.removesuffix("s") for c, s in SHORT.items()}  # "1 reptile", not "1 reptiles"


def of(classes):
    return [i for i, c in enumerate(truth) if c in classes]


REAL = (of(CLASS), "all animals", [
    (of({1, 2, 3, 4, 5}), "with backbone", [(of({c}), SHORT[c], []) for c in (1, 2, 3, 5, 4)]),
    (of({6, 7}), "without backbone", [(of({c}), SHORT[c], []) for c in (6, 7)])])


def ours(node):
    return node.items, "", [ours(c) for c in sorted(node.children, key=len, reverse=True)]


def leaves(t):
    return sum(map(leaves, t[2])) if t[2] else 1


def draw(ax, tree, title):
    ax.set_title(title, fontsize=13, fontweight="bold", loc="left")

    def place(t, depth, top):
        items, name, children = t
        y, at, below = top + leaves(t) / 2, top, []
        for c in children:
            below.append(place(c, depth + 1, at))
            at += leaves(c)
        if below:
            y = (below[0] + below[-1]) / 2
        for b in below:
            ax.plot([depth + .06, depth + .5, depth + .5, depth + 1], [y, y, b, b], color="#9aa5b1", lw=1.4, zorder=1)
        inside = Counter(truth[i] for i in items).most_common()
        colour = CLASS[inside[0][0]][1] if len(inside) == 1 else "#1b2430"
        ax.scatter([depth], [y], s=30 + 5 * len(items), color=colour, zorder=2)
        if children:
            ax.text(depth, y - .24 - len(items) / 420, f"{name} {len(items)}".strip(), ha="center", va="bottom", fontsize=9.5, color=colour, zorder=3)
        else:
            words = f"{len(items)}  " + ", ".join(f"{n} {SHORT[c] if n > 1 else ONE[c]}" if len(inside) > 1 else SHORT[c] for c, n in inside)
            ax.text(depth + .16, y, words, va="center", fontsize=10, color=colour)
        return y
    place(tree, 0, 0)
    ax.set_ylim(leaves(tree) + .1, -.3)
    ax.axis("off")


if __name__ == "__main__":
    tree = abstract(traits, kind="traits", seed=int(sys.argv[1]) if len(sys.argv) > 1 else 0)
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 7.2), width_ratios=[1, 1.55], layout="constrained")
    draw(a, REAL, "REAL TREE (biology)")
    a.set_xlim(-.35, 3.1)
    draw(b, ours(tree.root), "OUR TREE (from 16 traits, no classes given)")
    b.set_xlim(-.3, 7.4)
    fig.savefig(HERE / "animals-trees.png", dpi=120)
    for n in tree.nodes:
        print("  " * n.depth, len(n), {SHORT[c]: k for c, k in Counter(truth[i] for i in n.items).most_common()})
    print("\nreal group -> best group in our tree (F, 1 is perfect)")
    for label, group in [("with backbone", REAL[2][0][0]), ("without backbone", REAL[2][1][0])] + [(SHORT[c], of({c})) for c in CLASS]:
        best = max(tree.nodes, key=lambda n: 2 * len(set(n.items) & set(group)) / (len(n) + len(group)))
        both = len(set(best.items) & set(group))
        print(f"{label:17} {len(group):3} real, best {len(best):3}, shared {both:3}, F {2 * both / (len(best) + len(group)):.2f}")
