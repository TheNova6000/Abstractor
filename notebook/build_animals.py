"""Makes Abstractor-Animals.ipynb: the whole pipeline on 101 animals, step by step.   python build_animals.py"""
from pathlib import Path
import nbformat as nf
H = Path(__file__).resolve().parent; LIB = H.parent / "abstractor"; ZOO = (H.parents[1] / "data/zoo/zoo.data").read_text().strip(); cells = []
md = lambda t: cells.append(nf.v4.new_markdown_cell(t.strip()))
def code(t, hide=False): cells.append(nf.v4.new_code_cell(t.strip(), metadata={"jupyter": {"source_hidden": True}, "_kg_hide-input": True} if hide else {}))
md('''
# Can a computer find mammals, birds and fish without knowing these words?
We give our program **101 animals with 16 traits each, and no answers**. It must find out by itself which animals belong together, and which groups are **real** and not just luck.

**The steps:** traits → numbers → point in hyperspace → tree → luck test → repeat inside → groups

*Animals have no order in time, so the judge here is the **luck test**. Our equation (the entropy ladder) is for recordings.*

*To run: Kaggle "Run All", Colab "Runtime → Run all". Nothing to upload.*
''')
md("## Setup: our program\nYou can skip these cells.")
code("import os\nos.makedirs('abstractor', exist_ok=True)")
for f in ("__init__.py", "machine.py", "ladder.py", "tree.py"): code(f"%%writefile abstractor/{f}\n" + (LIB / f).read_text(encoding="utf-8"), True)
code(f"ZOO = '''{ZOO}'''", True)
code('''
import io
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from abstractor import abstract
from abstractor.machine import translate_traits, highest_split, join, useful
plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False})
pd.set_option('display.max_columns', None)
BLUE, GREY, GREEN = '#1f5fa8', '#9aa5b1', '#2e7d4f'
print('ready')
''')
md("## Step 1: the data\nZoo data set (R. Forsyth, UCI repository, CC BY 4.0). 1 means yes, 0 means no; *legs* is a number. **The class is hidden from the program.**")
code('''
TRAITS = ['hair', 'feathers', 'eggs', 'milk', 'airborne', 'aquatic', 'predator', 'toothed', 'backbone', 'breathes', 'venomous', 'fins', 'legs', 'tail', 'domestic', 'catsize']
CLASS = {1: 'mammal', 2: 'bird', 3: 'reptile', 4: 'fish', 5: 'amphibian', 6: 'insect', 7: 'other'}
zoo = pd.read_csv(io.StringIO(ZOO), header=None, names=['animal'] + TRAITS + ['class'])
X, name, answer = zoo[TRAITS].to_numpy(), zoo.animal.to_numpy(), zoo['class'].map(CLASS).to_numpy()
print(len(zoo), 'animals')
zoo.drop(columns='class').set_index('animal').loc[['dolphin', 'seal', 'tuna', 'hawk', 'tortoise', 'frog', 'honeybee', 'lion']]
''')
md("## Step 2: how alike are two animals?\nWe count: **how many of the 16 traits are the same?** For this data, that is exactly the cosine of the two rows of numbers.")
code('''
voices, make_fake = translate_traits(X)
who = {n: i for i, n in enumerate(name)}
def alike(a, b): return (X[who[a]] == X[who[b]]).sum()
some = ['dolphin', 'seal', 'tuna', 'hawk', 'tortoise', 'lion']
print('dolphin and tuna:', alike('dolphin', 'tuna'), 'of 16 traits are the same.   dolphin and seal:', alike('dolphin', 'seal'), 'of 16')
pd.DataFrame([[f'{alike(a, b)} / 16' for b in some] for a in some], index=some, columns=some)
''')
md("## Step 3: every animal is a point in hyperspace\nThe traits are an address in a space with many directions. We look at it from the 2 widest ones. **Alike animals lie close together.** It is only a shadow of the real space. Animals with the same place share one label.")
code('''
Z = join(useful(voices)); U, S, V = np.linalg.svd(Z - Z.mean(0), full_matrices=False); P = U[:, :2] * S[:2]
print(f'{Z.shape[1]} columns of yes or no; these 2 directions show {(S[:2] ** 2).sum() / (S ** 2).sum():.0%} of the spread')
fig, a = plt.subplots(figsize=(13, 8.5)); a.scatter(*P.T, s=30, color=BLUE, alpha=.6)
taken = []
for q in np.unique(P.round(3), axis=0):
    here = name[(P.round(3) == q).all(1)]
    if all(abs(q[0] - t[0]) > .13 or abs(q[1] - t[1]) > .032 for t in taken):          # leave a label out if it would lie on another one
        a.text(q[0] + .008, q[1] + .006, here[0] + (f' +{len(here) - 1}' if len(here) > 1 else ''), fontsize=10); taken.append(q)
a.set_xticks([]); a.set_yticks([]); a.set_xlabel('direction 1'); a.set_ylabel('direction 2'); a.set_title('101 animals, placed by their traits alone (some names left out)'); plt.show()
''')
md("## Step 4: is the first split real? The luck test\nWe make **19 fakes**: every trait is shuffled over all animals. There are still just as many animals with feathers and with milk, but they no longer belong together. This is one fake:")
code('''
r = np.random.default_rng(0)
shuffled = np.stack([r.permutation(X[:, c]) for c in range(16)], 1)
pd.DataFrame(shuffled[:6], columns=TRAITS, index=[f'fake animal {i}' for i in range(1, 7)])
''')
code('''
everything, r = np.arange(len(X)), np.random.default_rng(0)
score = lambda v: highest_split(join(useful(v)))[0] * 100      # how much of the mess does the biggest split remove?
real, luck = score(voices), [score(make_fake(everything, r)) for _ in range(19)]
fig, a = plt.subplots(figsize=(10, 1.9))
a.scatter(luck, np.zeros(19), s=80, color=GREY, label='19 fakes'); a.scatter([real], [0], s=170, color=BLUE, label='our real animals')
a.set_yticks([]); a.spines['left'].set_visible(False); a.set_xlabel('score of the biggest split (%)'); a.legend(ncol=2, frameon=False, loc='lower center', bbox_to_anchor=(.5, 1)); plt.show()
print(f'real {real:.1f}%, best fake {max(luck):.1f}%  ->', 'REAL: it beats all 19' if real > max(luck) else 'could be luck')
''')
md("## Step 5: repeat inside, and we get the tree\nIf a split is real, the same test starts again in both halves. The words on the lines show **the trait that tells the two halves apart best**; we worked them out afterwards. Green: finished.")
code('''
tree = abstract(X, kind='traits')
values = [(c, v) for c in range(16) for v in np.unique(X[:, c])]
def word(c, v): return f'{v} legs' if TRAITS[c] == 'legs' else ('' if v else 'no ') + TRAITS[c]
def differ(one, other):
    gap = [(X[one, c] == v).mean() - (X[other, c] == v).mean() for c, v in values]; return word(*values[int(np.argmax(gap))])
place, line = {}, iter(range(1000))
def put(n):
    for c in n.children: put(c)
    place[id(n)] = (n.depth, np.mean([place[id(c)][1] for c in n.children]) if n.children else next(line))
put(tree.root)
fig, a = plt.subplots(figsize=(17, .8 * len(tree.leaves) + 1))
for n in tree.nodes:
    x, y = place[id(n)]
    for k, c in enumerate(n.children):
        u, w = place[id(c)]; a.plot([x, x + .35, x + .35, u], [y, y, w, w], color=GREY, lw=1.5, zorder=1); a.text(x + .38, w - .07, differ(c.items, n.children[1 - k].items), fontsize=10, va='bottom')
    a.text(x, y, len(n), ha='center', va='center', bbox=dict(boxstyle='round,pad=.35', fc='white', ec=GREEN if not n.children else GREY, lw=2), zorder=3)
    if not n.children: a.text(x + .17, y, ', '.join(name[n.items][:5]) + (' …' if len(n) > 5 else ''), va='center', fontsize=11, color='#444444')
a.set_xlim(-.2, tree.depth + 1.6); a.set_ylim(len(tree.leaves) - .4, -.7); a.axis('off'); plt.show()
''')
md("## Step 6: the groups, and what all their animals share")
code('''
for k, g in enumerate(tree.leaves, 1):
    same = [word(c, v) for c, v in values if (X[g.items, c] == v).all() and (v or TRAITS[c] == 'legs')]
    print(f'GROUP {k} ({len(g)} animals):', ', '.join(name[g.items])); print('   all share:', ', '.join(same) or '-', '\\n')
''')
md("## Step 7: now we open the answers\nThe program never saw them. One row is one group. A good group has everything in one column.")
code('''
groups, label, classes = tree.leaves, tree.labels(), list(CLASS.values())
table = np.array([[((label == k) & (answer == d)).sum() for d in classes] for k in range(len(groups))])
fig, a = plt.subplots(figsize=(9, .5 * len(groups) + 1)); a.imshow(table, cmap='Blues', aspect='auto')
for k in range(len(groups)):
    for d in range(7):
        if table[k, d]: a.text(d, k, table[k, d], ha='center', va='center', color='white' if table[k, d] > table.max() * .55 else 'black')
a.set_xticks(range(7), classes); a.set_yticks(range(len(groups)), [f'group {k + 1}' for k in range(len(groups))]); a.xaxis.tick_top(); plt.show()
print(f'If every group is named after its most common class, {table.max(1).sum()} of {len(X)} animals are right ({table.max(1).sum() / len(X):.0%}).')
''')
md('''**Read it like this**
- **Dolphin** lives in water like a fish, but it gives milk. Is it on the side of the mammals?
- **Tortoise** has no teeth and lays eggs. Where did it land? That is a mistake we report.
- Mammals are divided into several groups. That is not wrong: they are **groups inside a group**.

*Honest note:* the fakes are random, so small groups can change on another computer.''')
md("## Step 8: the opposite test\nNow we give it the **shuffled animals** from step 4. A good program must say so.")
code("print(abstract(shuffled, kind='traits'))")
md("## Step 9: invent your own animal\nChange the traits and run the cell. Which animals is it most like, and in which group does it land? The whole tree is built again, so other animals may move too (with the dragon, the tortoise moves to the frogs and snakes).")
code('''
mine = dict(hair=0, feathers=0, eggs=1, milk=0, airborne=1, aquatic=0, predator=1, toothed=1, backbone=1, breathes=1, venomous=0, fins=0, legs=4, tail=1, domestic=0, catsize=1)   # a dragon

row = np.array([mine[t] for t in TRAITS]); same = (X == row).sum(1); near = np.argsort(-same, kind='stable')[:5]
print('most alike:', ', '.join(f'{name[i]} ({same[i]} of 16)' for i in near))
bigger = abstract(np.vstack([X, row]), kind='traits')
home = next(g for g in bigger.leaves if len(X) in g.items)
print('it lands in the group of:', ', '.join(name[i] for i in home.items if i < len(X)))
''')
nb = nf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}})
for i, c in enumerate(nb.cells): c["id"] = f"cell{i}"
nf.validate(nb); nf.write(nb, H / "Abstractor-Animals.ipynb"); print("cells", len(cells))
