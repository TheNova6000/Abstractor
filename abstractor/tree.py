"""abstract(): one function for all kinds of data. Tree and Node: what comes back."""
import json
from collections import Counter

import numpy as np

from . import ladder
from . import machine as M

KINDS = ("texts", "words", "numbers", "traits", "pictures", "series")


def kind_of(data):
    """Guess the kind of data. texts: strings. words: lists of words. numbers: a table of measurements.
    traits: a table with few different values (yes/no, colours, 0 to 5). pictures: items x height x width."""
    if hasattr(data, "to_numpy"):  # a pandas table
        data = data.to_numpy()
    if isinstance(data, np.ndarray):
        if data.ndim == 3 and data.shape[1] == data.shape[2]:
            return "pictures"
        if data.ndim != 2:
            raise ValueError("a table needs two dimensions: items x measurements")
        if data.dtype.kind in "OUSb":
            return "traits"
        whole = np.isfinite(data).all() and (data == np.round(data)).all()
        return "traits" if whole and max(len(np.unique(c)) for c in data.T) <= 10 else "numbers"
    data = list(data)
    if data and all(isinstance(x, str) for x in data):
        return "texts"
    if data and all(isinstance(x, (list, tuple, set, frozenset)) for x in data):
        if all(isinstance(w, str) for x in data for w in x):
            return "words"
        return kind_of(np.array([list(x) for x in data]))
    raise ValueError(f"cannot see what kind of data this is; say it with kind=, one of {KINDS}")


def _translate_words(bags):
    """lists of words or tags: rare ones weigh more"""
    table = M.text_table([" ".join(b) for b in bags], analyzer=str.split)
    translate = lambda B: [table([" ".join(b) for b in B])]
    return translate(bags), M.lucky_deal(bags, translate)


def _prepare(data, kind):
    """-> the raw items, and the translator for some of them"""
    if hasattr(data, "to_numpy"):
        data = data.to_numpy()
    if kind == "texts":
        raw, make = [str(t) for t in data], M.translate_texts
    elif kind == "words":
        raw, make = [[str(w).replace(" ", "_") for w in sorted(x) if str(w)] if isinstance(x, (set, frozenset)) else [str(w).replace(" ", "_") for w in x] for x in data], _translate_words
    elif kind == "traits":
        raw, make = np.asarray(data), M.translate_traits
    elif kind == "numbers":
        raw, make = np.asarray(data, float), M.translate_numbers
        if not np.isfinite(raw).all():
            raise ValueError("there are missing numbers (NaN) in the table; fill them or leave those rows out first")
    elif kind == "pictures":
        raw = np.asarray(data, float)
        make = lambda P: M.translate_pictures(P, P.shape[1])
    else:
        raise ValueError(f"kind must be one of {KINDS}")

    def translate(items):
        some = raw[items] if isinstance(raw, np.ndarray) else [raw[i] for i in items]
        try:
            return make(some)
        except ValueError:  # no word is left that two items share
            return [], None
    return raw, translate


class Node:
    """One group. items: their numbers in your data. children: the two halves, or none. share: how much of the spread the
    split into its children takes; luck: the most that a copy without groups reached. For a series there is no luck: height is
    the decomposability of its division, above 1 means that the border pays for itself."""
    def __init__(self, items, depth=0, parent=None):
        self.items, self.depth, self.parent, self.children = [int(i) for i in items], depth, parent, []
        self.share = self.luck = self.height = None
        self.words = []

    def __len__(self):
        return len(self.items)

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()


class Tree:
    """The answer. print(tree) shows it. tree.found is False if there is nothing to find."""
    def __init__(self, root, kind, n, recursive):
        self.root, self.kind, self.n, self.recursive = root, kind, n, recursive

    @property
    def found(self):
        return bool(self.root.children)

    @property
    def nodes(self):
        return list(self.root.walk())

    @property
    def leaves(self):
        return [node for node in self.nodes if not node.children]

    @property
    def depth(self):
        return max(node.depth for node in self.nodes)

    def labels(self, depth=None):
        """A group number for every item: at this depth of the tree, or the finest groups if no depth is given."""
        out = np.zeros(self.n, int)
        cut = [node for node in self.nodes if not node.children or node.depth == depth]
        cut = [node for node in cut if depth is None or node.depth <= depth]
        for number, node in enumerate(cut):
            out[node.items] = number
        return out

    def path(self, item):
        """The groups an item lies in, from all items down to its finest group."""
        return [node for node in self.nodes if item in node.items]

    def to_dict(self):
        def one(node):
            out = {"size": len(node), "items": node.items, "words": node.words}
            if node.children:
                why = {"height": round(node.height, 4)} if node.height is not None else {"share": round(node.share, 4), "luck": round(node.luck, 4)}
                out |= {**why, "children": [one(c) for c in node.children]}
            return out
        return {"kind": self.kind, "recursive": self.recursive, "found": self.found, "tree": one(self.root)}

    def save(self, path):
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self.to_dict(), file, ensure_ascii=False, indent=1)

    def __str__(self):
        if not self.found:
            why = "no border pays for itself, so this is one whole" if self.kind == "series" else "nothing here beats luck, so there are no groups"
            return f"{self.n} items ({self.kind}): {why}"
        lines = [f"{self.n} items ({self.kind}): {len(self.leaves)} finest groups, {self.depth} steps deep"]

        def draw(node, before):
            for k, child in enumerate(node.children):
                last = k == len(node.children) - 1
                name = "  " + ", ".join(child.words) if child.words else ""
                lines.append(f"{before}{'└─' if last else '├─'} {len(child)} items{name}")
                draw(child, before + ("   " if last else "│  "))
        draw(self.root, "")
        return "\n".join(lines)

    __repr__ = __str__


def _name(tree, raw, kind, most=4):
    """For words and texts: the words that are common in a group and rare outside its parent's other half."""
    if kind not in ("texts", "words"):
        return
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    clean = lambda t: {w.strip(".,:;!?()'\"").lower() for w in t.split()} - ENGLISH_STOP_WORDS - {""}
    bags = [clean(t) for t in raw] if kind == "texts" else [set(b) for b in raw]
    for node in tree.nodes:
        if node.parent is None:
            continue
        inside = Counter(w for i in node.items for w in bags[i])
        other = [c for c in node.parent.children if c is not node][0]
        outside = Counter(w for i in other.items for w in bags[i])
        worth = {w: n / len(node) - outside[w] / len(other) for w, n in inside.items()}
        node.words = [w for w in sorted(worth, key=lambda w: (-worth[w], w))[:most] if worth[w] > 0.1]


def _series(data):
    """A table whose rows follow each other in time -> Tree"""
    raw = np.asarray(data.to_numpy() if hasattr(data, "to_numpy") else data, float)
    if raw.ndim == 1:
        raw = raw[:, None]
    if raw.ndim != 2:
        raise ValueError("a series needs two dimensions: steps in time x measurements")
    if not np.isfinite(raw).all():
        raise ValueError("there are missing numbers (NaN) in the table; fill them first, do not leave steps out")
    root = Node(range(len(raw)))
    place = {tuple(root.items): root}
    for items, height, parts in ladder.climb(raw)[0] if len(raw) else []:
        parent = place[tuple(map(int, items))]
        parent.height = height
        for part in parts:
            node = Node(part, parent.depth + 1, parent)
            parent.children.append(node)
            place[tuple(node.items)] = node
    return Tree(root, "series", len(raw), False)


def abstract(data, kind="auto", recursive=False, seed=0, copies=M.COPIES, smallest=M.SMALLEST):
    """Data without labels in, a tree of groups inside groups out.

    data       texts, lists of words, a table of numbers or traits (numpy or pandas), or square pictures
    kind       "auto", or one of: texts, words, numbers, traits, pictures, series.
               series = a table whose rows follow each other in time. It is never guessed: say kind="series". The ladder is used
               then; recursive, seed, copies and smallest play no part
    recursive  the recursive ladder: weigh everything anew inside every group. Better for tables with many noisy columns,
               worse for texts (tested), so it is off
    copies     a split must beat this many copies of the data without groups; 19 means: by luck 1 time in 20
    smallest   groups with fewer items are not split further
    Returns a Tree: print it, or use .labels(), .nodes, .path(item), .save(file)."""
    if kind == "series":
        return _series(data)
    kind = kind_of(data) if kind == "auto" else kind
    raw, translate = _prepare(data, kind)
    n = len(raw)
    root = Node(range(n))
    tree = Tree(root, kind, n, recursive)
    voices, luck = translate(np.arange(n)) if n else ([], None)
    if n < 2 or not voices:
        return tree
    levels = M.find_levels(voices, luck, seed, copies, smallest, translate if recursive else None)
    place = {tuple(root.items): root}
    for (a, depth), (b, _) in zip(levels.nodes[::2], levels.nodes[1::2]):  # the machine always adds both halves together
        parent = place[tuple(sorted([*map(int, a), *map(int, b)]))]
        parent.share, parent.luck = map(float, levels.strength[tuple(parent.items[:2]) + (len(parent),)])
        for part in (a, b):
            node = Node(part, depth, parent)
            parent.children.append(node)
            place[tuple(node.items)] = node
    _name(tree, raw, kind)
    return tree
