"""Makes Abstractor-Digits.ipynb: the whole pipeline on handwritten digits, one picture for every step.   python build_digits.py"""
from pathlib import Path
import nbformat as nf
H = Path(__file__).resolve().parent; LIB = H.parent / "abstractor"; cells = []
md = lambda t: cells.append(nf.v4.new_markdown_cell(t.strip()))
def code(t, hide=False): cells.append(nf.v4.new_code_cell(t.strip(), metadata={"jupyter": {"source_hidden": True}, "_kg_hide-input": True} if hide else {}))
md('''
# Can a computer sort handwritten digits without knowing what a digit is?
We give our program **600 small pictures and no answers**. It must find out by itself which pictures belong together, and which groups are **real** and not just luck.

**The steps:** picture → numbers → point in hyperspace → tree → luck test → repeat inside → groups

*To run: Colab "Runtime → Run all", Kaggle "Run All". Nothing to upload.*
''')
md("## Setup: our program\nYou can skip these cells.")
code("import os\nos.makedirs('abstractor', exist_ok=True)")
for f in ("__init__.py", "machine.py", "ladder.py", "tree.py"): code(f"%%writefile abstractor/{f}\n" + (LIB / f).read_text(encoding="utf-8"), True)
code('''
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from sklearn.datasets import load_digits
from abstractor import abstract
from abstractor.machine import translate_pictures, highest_split, join, useful
plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False})
print('ready')
''')
md("## Step 1: the data\n600 pictures, written by many people. **The program sees only these.**")
code('''
D = load_digits()
pick = np.random.default_rng(1).choice(1797, 600, replace=False)
images, answer = D.images[pick], D.target[pick]          # the answers are hidden from the program
fig, ax = plt.subplots(5, 20, figsize=(13, 3.6))
for a, im in zip(ax.flat, images): a.imshow(im, cmap='gray_r'); a.axis('off')
plt.show()
''')
md("## Step 2: a picture becomes numbers\nEvery small square has a number: 0 is white, 16 is black.")
code('''
im = images[11]
fig, ax = plt.subplots(1, 2, figsize=(9, 4))
ax[0].imshow(im, cmap='gray_r'); ax[0].set_title('what we see')
ax[1].imshow(im, cmap='gray_r', alpha=.25); ax[1].set_title('what the computer sees')
for y in range(8):
    for x in range(8): ax[1].text(x, y, int(im[y, x]), ha='center', va='center')
for a in ax: a.axis('off')
plt.show()
voices, make_fake = translate_pictures(images, 8)
Z = join(useful(voices))
print('numbers for each picture: 64 squares + 16 sums of rows and columns + 64 blurred squares =', sum(v.shape[1] for v in voices))
''')
md("## Step 3: every picture is a point in hyperspace\n144 numbers are an address in a space with 144 directions. We cannot draw that, so we look at it from the 2 widest directions. **Similar pictures lie close together.** It is only a shadow of the real space.")
code('''
U, S, V = np.linalg.svd(Z - Z.mean(0), full_matrices=False); P = U[:, :2] * S[:2]
print(f'these 2 directions show {(S[:2] ** 2).sum() / (S ** 2).sum():.0%} of the spread')
fig, a = plt.subplots(figsize=(11, 7.5))
for i in range(0, 600, 2): a.add_artist(AnnotationBbox(OffsetImage(images[i], cmap='gray_r', zoom=2.6), P[i, :2], frameon=False))
a.set_xlim(P[:, 0].min() * 1.08, P[:, 0].max() * 1.08); a.set_ylim(P[:, 1].min() * 1.08, P[:, 1].max() * 1.08); a.set_xticks([]); a.set_yticks([])
a.set_xlabel('direction 1'); a.set_ylabel('direction 2'); a.set_title('300 of the pictures, placed by the numbers alone'); plt.show()
''')
md("## Step 4: is the first split real? The luck test\nA computer always finds groups, even in garbage. So we make **19 fakes**: the same shape of cloud, but no groups in it. This is what a fake looks like as pictures:")
code('''
everything, r = np.arange(600), np.random.default_rng(0)
fakes = [make_fake(everything, r) for _ in range(19)]
middle = images.reshape(600, -1).mean(0)
fig, ax = plt.subplots(2, 14, figsize=(12, 2.2))
for k in range(14):
    ax[0, k].imshow(images[k], cmap='gray_r'); ax[1, k].imshow((fakes[0][0][k] + middle).reshape(8, 8), cmap='gray_r')
for a in ax.flat: a.axis('off')
ax[0, 0].set_title('real', loc='left'); ax[1, 0].set_title('fake', loc='left'); plt.show()
''')
code('''
score = lambda v: highest_split(join(useful(v)))[0] * 100      # how much of the mess does the biggest split remove?
real, luck = score(voices), [score(f) for f in fakes]
fig, a = plt.subplots(figsize=(10, 1.9))
a.scatter(luck, np.zeros(19), s=80, color='#9aa5b1', label='19 fakes'); a.scatter([real], [0], s=170, color='#1f5fa8', label='our real pictures')
a.set_yticks([]); a.spines['left'].set_visible(False); a.set_xlabel('score of the biggest split (%)'); a.legend(ncol=2, frameon=False, loc='lower center', bbox_to_anchor=(.5, 1)); plt.show()
print(f'real {real:.1f}%, best fake {max(luck):.1f}%  ->', 'REAL: it beats all 19' if real > max(luck) else 'could be luck')
''')
md("## Step 5: repeat inside, and we get the tree\nIf a split is real, the same test starts again in both halves. It stops when luck does as well. **Every picture below is the average of one group.** From left to right the groups become smaller and clearer.")
code('''
tree = abstract(images)
place, line = {}, iter(range(1000))
def put(n):
    for c in n.children: put(c)
    place[id(n)] = (n.depth, np.mean([place[id(c)][1] for c in n.children]) if n.children else next(line))
put(tree.root)
fig, a = plt.subplots(figsize=(12, .85 * len(tree.leaves) + 1))
for n in tree.nodes:
    x, y = place[id(n)]
    for c in n.children: X, Y = place[id(c)]; a.plot([x, x + .5, x + .5, X], [y, y, Y, Y], color='#9aa5b1', lw=1.5, zorder=1)
    a.add_artist(AnnotationBbox(OffsetImage(images[n.items].mean(0), cmap='gray_r', zoom=5), (x, y), pad=.1, bboxprops=dict(edgecolor='#2e7d4f' if not n.children else '#9aa5b1', lw=2)))
    a.text(x + .21, y - .08, len(n), fontsize=11, va='bottom')
a.set_xlim(-.3, tree.depth + .4); a.set_ylim(len(tree.leaves) - .4, -.7); a.axis('off'); a.set_title('The tree. The number is the size of the group; green frame: finished'); plt.show()
''')
md("## Step 6: the groups")
code('''
groups = tree.leaves
fig, ax = plt.subplots(len(groups), 18, figsize=(13, .8 * len(groups)), squeeze=False)
for k, (row, g) in enumerate(zip(ax, groups), 1):
    for a in row: a.axis('off')
    for a, i in zip(row[1:], g.items): a.imshow(images[i], cmap='gray_r')
    row[0].text(1, .5, f'group {k}: {len(g)}', ha='right', va='center', transform=row[0].transAxes)
plt.show()
''')
md("## Step 7: now we open the answers\nThe program never saw them. One row is one group. A good group has nearly everything in one column.")
code('''
label = tree.labels()
table = np.array([[((label == k) & (answer == d)).sum() for d in range(10)] for k in range(len(groups))])
fig, a = plt.subplots(figsize=(8, .5 * len(groups) + 1)); a.imshow(table, cmap='Blues', aspect='auto')
for k in range(len(groups)):
    for d in range(10):
        if table[k, d]: a.text(d, k, table[k, d], ha='center', va='center', color='white' if table[k, d] > table.max() * .55 else 'black')
a.set_xticks(range(10)); a.set_yticks(range(len(groups)), [f'group {k + 1}' for k in range(len(groups))]); a.set_xlabel('the real digit'); a.xaxis.set_label_position('top'); a.xaxis.tick_top(); plt.show()
for k, t in enumerate(table, 1): print(f'group {k}: mostly {t.argmax()}  ({t.max()} of {t.sum()} pictures)')
print(f'\\nIf every group is named after its most common digit, {table.max(1).sum()} of 600 pictures are right ({table.max(1).sum() / 600:.0%}).')
''')
md('''**Read it like this:** some groups hold one digit only. Others are mixed, because people write those digits alike and no split inside was stronger than luck.

*Honest notes:* the fakes are random, so the number of groups can change with other pictures or on another computer. And the program does not **read** digits: it only says which pictures belong together.''')
md("## Step 8: the opposite test\nNow we give it a **fake** without groups. A good program must say so.")
code("one_fake = make_fake(everything, np.random.default_rng(5))[0]\nprint(abstract(one_fake, kind='numbers'))")
nb = nf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}})
for i, c in enumerate(nb.cells): c["id"] = f"cell{i}"
nf.validate(nb); nf.write(nb, H / "Abstractor-Digits.ipynb"); print("cells", len(cells))
