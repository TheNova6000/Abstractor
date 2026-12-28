import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1]))
from abstractor import abstract, kind_of

SUBJECTS = {"cats": "cat kitten purr whiskers meow litter claws fur paws", "dogs": "dog puppy bark leash wag kennel bone fur paws",
            "trains": "train rails station platform carriage conductor whistle engine wheels", "cars": "car road petrol bonnet gearbox driver clutch engine wheels"}


def subjects(seed=1):
    g = np.random.default_rng(seed)
    return [" ".join(g.choice(w.split(), 6, False)) for w in SUBJECTS.values() for _ in range(25)], np.repeat(np.arange(4), 25)


def clouds(seed=1):
    g = np.random.default_rng(seed)
    big = g.normal(size=(2, 10)) * 6
    small = np.repeat(big, 2, 0) + g.normal(size=(4, 10)) * 2.5
    return np.repeat(small, 30, 0) + g.normal(size=(120, 10)) * .5, np.repeat(np.arange(4), 30)


class Abstract(unittest.TestCase):
    def holds(self, tree, truth):  # is every known group exactly a node of the tree?
        nodes = {tuple(sorted(n.items)) for n in tree.nodes}
        return all(tuple(np.flatnonzero(truth == k)) in nodes for k in np.unique(truth))

    def test_texts_two_levels(self):
        texts, y = subjects()
        tree = abstract(texts)
        self.assertEqual(tree.kind, "texts")
        self.assertTrue(self.holds(tree, y) and self.holds(tree, y // 2))
        self.assertIn("dog", [w for n in tree.nodes for w in n.words])

    def test_numbers_two_levels(self):
        X, y = clouds()
        tree = abstract(X)
        self.assertEqual(tree.kind, "numbers")
        self.assertTrue(self.holds(tree, y) and self.holds(tree, y // 2))

    def test_nothing_is_nothing(self):
        g = np.random.default_rng(3)
        words = " ".join(SUBJECTS.values()).split()
        found = [abstract(g.normal(size=(100, 8)), seed=k).found for k in range(10)]
        found += [abstract([" ".join(g.choice(words, 6)) for _ in range(80)], seed=k).found for k in range(10)]
        self.assertLessEqual(sum(found), 4)  # by luck about 1 in 20

    def test_words_traits_pictures(self):
        texts, y = subjects()
        self.assertTrue(self.holds(abstract([t.split() for t in texts]), y // 2))
        g = np.random.default_rng(2)
        traits = np.where(g.random((80, 12)) < .05, 1, 0) ^ np.repeat(np.array([[1] * 6 + [0] * 6, [0] * 6 + [1] * 6]), 40, 0)
        tree = abstract(traits)
        self.assertEqual(tree.kind, "traits")
        self.assertTrue(self.holds(tree, np.repeat([0, 1], 40)))
        P = g.random((60, 8, 8)) * .3
        P[:30, :4] += 1
        P[30:, 4:] += 1
        self.assertEqual(kind_of(P), "pictures")
        self.assertTrue(self.holds(abstract(P), np.repeat([0, 1], 30)))

    def test_every_item_stands_once_in_the_leaves(self):
        for recursive in (False, True):
            tree = abstract(subjects()[0], recursive=recursive)
            self.assertEqual(sorted(i for n in tree.leaves for i in n.items), list(range(100)))
            for node in tree.nodes:
                if node.children:
                    self.assertEqual(sorted(i for c in node.children for i in c.items), sorted(node.items))
                    self.assertGreater(node.share, node.luck)

    def test_labels_path_and_file(self):
        texts, y = subjects()
        tree = abstract(texts)
        self.assertEqual(len(set(tree.labels(1))), 2)
        self.assertEqual(len(set(tree.labels())), len(tree.leaves))
        self.assertTrue(all(len(set(tree.labels(0)[y == k])) == 1 for k in range(4)))
        path = tree.path(0)
        self.assertEqual([n.depth for n in path], list(range(len(path))))
        with tempfile.TemporaryDirectory() as folder:
            tree.save(Path(folder) / "t.json")
            self.assertEqual(json.loads((Path(folder) / "t.json").read_text("utf-8"))["tree"]["size"], 100)

    def test_same_seed_same_tree(self):
        self.assertEqual(str(abstract(subjects()[0], seed=5)), str(abstract(subjects()[0], seed=5)))

    def test_small_strange_and_wrong_data(self):
        for data in ([], ["one"], ["a", "b", "c"], ["same words here"] * 20, np.ones((30, 4))):
            self.assertFalse(abstract(data, kind="texts" if isinstance(data, list) else "numbers").found)
        with self.assertRaises(ValueError):
            abstract(np.array([[1.5, np.nan]] * 10), kind="numbers")
        with self.assertRaises(ValueError):
            abstract([1, 2, 3])
        with self.assertRaises(ValueError):
            abstract(["a"], kind="music")


class Series(unittest.TestCase):
    """kind="series": the ladder for data in the order of time"""
    def states(self, seed=0, stay=.97, n=900):
        g = np.random.default_rng(seed)
        y = np.zeros(n, int)
        for i in range(1, n):
            y[i] = y[i - 1] if g.random() < stay else g.integers(3)
        return g.normal(size=(n, 6)) + 7 * np.eye(6)[y], y

    def test_finds_states(self):
        X, y = self.states()
        tree = abstract(X, kind="series")
        self.assertTrue(tree.found and tree.kind == "series")
        for k in range(3):  # every true state is one group, but for a few items
            self.assertGreater(max(len(set(n.items) & set(np.flatnonzero(y == k))) / len(set(n.items) | set(np.flatnonzero(y == k))) for n in tree.nodes), .98)
        self.assertTrue(all(n.height > 1 for n in tree.nodes if n.children))

    def test_a_walk_a_wave_and_noise_are_one_whole(self):
        g = np.random.default_rng(1)
        t = np.arange(800)
        for X in (np.cumsum(g.normal(size=(800, 6)), 0), g.normal(size=(800, 6)), g.normal(size=(800, 6)) + 3 * np.sin(t / 16)[:, None], g.normal(size=(800, 6)) + np.linspace(-3, 3, 800)[:, None]):
            tree = abstract(X, kind="series")
            self.assertFalse(tree.found)
            self.assertIn("one whole", str(tree))

    def test_same_groups_as_in_the_lab(self):
        # written down from the lab's own program (Abstractions/code/bothways) on 2026-12-27; 12 other series agreed as well
        tree = abstract(self.states(4)[0], kind="series")
        self.assertEqual(sorted(len(n) for n in tree.leaves), [279, 288, 333])
        self.assertAlmostEqual(tree.root.height, 4.7779, 3)

    def test_file_labels_and_strange_series(self):
        X, _ = self.states(2)
        tree = abstract(X, kind="series")
        self.assertEqual(len(set(tree.labels())), len(tree.leaves))
        self.assertIn("height", tree.to_dict()["tree"])
        for X in (np.ones((40, 3)), np.arange(5.), np.zeros((0, 3)), np.random.default_rng(0).normal(size=300)):
            self.assertFalse(abstract(X, kind="series").found)
        with self.assertRaises(ValueError):
            abstract([[1., np.nan]] * 30, kind="series")

    def test_a_series_is_never_guessed(self):
        self.assertEqual(kind_of(self.states()[0]), "numbers")


if __name__ == "__main__":
    unittest.main()
