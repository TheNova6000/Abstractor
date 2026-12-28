"""Makes Abstractor-Demo.ipynb: one file for Colab or Kaggle, with the library and the data inside.   python build_notebook.py"""
from pathlib import Path
import nbformat as nf
H = Path(__file__).resolve().parent; LIB = H.parent / "abstractor"; ZOO = (H.parents[1] / "data/zoo/zoo.data").read_text().strip()
cells = []
md = lambda t: cells.append(nf.v4.new_markdown_cell(t.strip()))
def code(t, hide=False): cells.append(nf.v4.new_code_cell(t.strip(), metadata={"jupyter": {"source_hidden": True}, "_kg_hide-input": True} if hide else {}))

md('''
# Abstractor: which groups are really there?
**Give it data without labels. It returns groups inside groups, or it says "nothing here".**

| Demo | Data | What we expect |
|---|---|---|
| 0 | four numbers | the score, by hand |
| 1 | 100 short texts | groups by subject |
| 2 | the same words, mixed | **nothing** |
| 3 | 600 handwritten digits | groups of equal digits |
| 4 | 101 real animals | mammals, birds, fish … |
| 5 | a runner's pulse, and a random walk | rest and run; **one whole** |
| 6 | a recording with three activities | the entropy ladder: two rungs |

**How to run:** Colab: *Runtime → Run all*. Kaggle: *Run All*. No upload and no internet needed; the program and the data are inside this file.

The labels (subject, digit, class) are **never given to the program**. We use them only afterwards, to check the groups.
''')
md("## Setup: the program itself\nThe next cells write the four files of our library. **You can skip them.**")
code("import os\nos.makedirs('abstractor', exist_ok=True)")
for f in ("__init__.py", "machine.py", "ladder.py", "tree.py"): code(f"%%writefile abstractor/{f}\n" + (LIB / f).read_text(encoding="utf-8"), True)
code('''
import io
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from abstractor import abstract
from abstractor.machine import translate_pictures, highest_split, join, useful
plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False})
BLUE, GREY, GREEN = '#1f5fa8', '#9aa5b1', '#2e7d4f'

def check(tree, truth):
    """Which true labels ended up in which group? The program never saw them."""
    truth = np.asarray(truth)
    table = pd.crosstab(pd.Series(tree.labels() + 1, name='group'), pd.Series(truth, name='true label'))
    return table
print('ready')
''')

md('''
## Demo 0: the score, by hand
**Data:** 70, 72, 140, 142. We cut it into (70, 72) and (140, 142).

*Spread* = distance from the average, squared, added up. It measures the "mess".
''')
code('''
def spread(x): x = np.array(x, float); return ((x - x.mean()) ** 2).sum()

for name, a, b in [('real', [70, 72], [140, 142]), ('fake', [70, 90], [120, 140])]:
    before, after = spread(a + b), spread(a) + spread(b)
    print(f'{name}: {a} | {b}   before {before:.0f}   after {after:.0f}   score = {(before - after) / before:.1%}')
''')
md("**Read it like this:** the real cut removes nearly all of the mess. But the fake one also gets a high score. So one score alone proves nothing: **we must compare with fakes. That is the luck test.**")

md("## Demo 1: 100 short texts\n**The data:** every text has six words about cats, dogs, trains or cars.")
code('''
SUBJECTS = {'cats':   'cat kitten purr whiskers meow litter claws fur paws',
            'dogs':   'dog puppy bark leash wag kennel bone fur paws',
            'trains': 'train rails station platform carriage conductor whistle engine wheels',
            'cars':   'car road petrol bonnet gearbox driver clutch engine wheels'}
random = np.random.default_rng(1)
subject = [s for s in SUBJECTS for _ in range(25)]
texts = [' '.join(random.choice(SUBJECTS[s].split(), 6, False)) for s in subject]
pd.set_option('display.max_colwidth', None)
pd.DataFrame({'text (the program sees this)': texts, 'subject (hidden from it)': subject}).iloc[[0, 1, 25, 26, 50, 51, 75, 76]]
''')
md("**The output:**")
code("tree = abstract(texts)\nprint(tree)")
md("**Check:** each row is a group the program found.")
code("check(tree, subject)")
md("**Read it like this:** first it separates animals from vehicles, then cats from dogs and trains from cars. Nobody told it that there are four subjects or two levels.\n\n*Honest note:* if one subject is divided further (here the cats), that is a false split. Every test can be fooled by luck about 1 time in 20.")

md("## Demo 2: the same words, mixed\n**The data:** all words go into one bag and are dealt out again. The groups are destroyed. A good program must now find **nothing**.")
code('''
bag = ' '.join(texts).split()
mixed = [' '.join(random.choice(bag, 6)) for _ in range(100)]
print('\\n'.join(mixed[:5]), '\\n...\\n')
print(abstract(mixed))
''')

md("## Demo 3: 600 handwritten digits\n**The data:** small pictures of 8 × 8 pixels (from scikit-learn). The program sees only the pixels.")
code('''
D = load_digits()
pick = np.random.default_rng(1).choice(1797, 600, replace=False)
images, digit = D.images[pick], D.target[pick]
fig, ax = plt.subplots(2, 12, figsize=(12, 2.3))
for a, im in zip(ax.flat, images): a.imshow(im, cmap='gray_r'); a.axis('off')
plt.show()
print('The first picture is really this table of numbers:')
print(images[0].astype(int))
''')
md("**The luck test, live:** 19 fakes without groups against the real pictures.")
code('''
voices, make_fake = translate_pictures(images, 8)
everything, r = np.arange(len(images)), np.random.default_rng(0)
real = highest_split(join(useful(voices)))[0] * 100
fakes = [highest_split(join(useful(make_fake(everything, r))))[0] * 100 for _ in range(19)]
fig, a = plt.subplots(figsize=(9, 1.8))
a.scatter(fakes, np.zeros(19), s=70, color=GREY, alpha=.8, label='19 fakes'); a.scatter([real], [0], s=130, color=BLUE, label='real data')
a.set_yticks([]); a.spines['left'].set_visible(False); a.set_xlabel('score of the biggest split (%)'); a.legend(ncol=2, frameon=False, loc='lower center', bbox_to_anchor=(.5, 1))
plt.show()
print(f'real {real:.1f}%   best fake {max(fakes):.1f}%   ->', 'REAL: it beats all 19' if real > max(fakes) else 'could be luck')
''')
md("**The output:**")
code("tree = abstract(images)\nprint(tree)")
code('''
groups = sorted(tree.leaves, key=len, reverse=True)
fig, ax = plt.subplots(len(groups), 14, figsize=(12, .85 * len(groups) + .3), squeeze=False)
for row, g in zip(ax, groups):
    for a in row: a.axis('off')
    for a, i in zip(row[1:], g.items): a.imshow(images[i], cmap='gray_r')
    row[0].text(1, .5, f'{len(g)} pictures', ha='right', va='center', transform=row[0].transAxes)
fig.suptitle('Each row is one group the program found (first 13 pictures)'); plt.show()
check(tree, digit)
''')
md('''**Read it like this:** a good group has nearly all its pictures in one column. Some groups are mixed, because no split inside them was stronger than luck.

*Honest note:* the fakes are random, so with other pictures or on another computer the number of groups can change.''')

md("## Demo 4: 101 real animals\n**The data:** 16 traits for each animal (Zoo data set, R. Forsyth, UCI repository, CC BY 4.0). The class is hidden from the program.")
code(f"ZOO = '''{ZOO}'''\n" + '''
TRAITS = ['hair', 'feathers', 'eggs', 'milk', 'airborne', 'aquatic', 'predator', 'toothed', 'backbone', 'breathes', 'venomous', 'fins', 'legs', 'tail', 'domestic', 'catsize']
CLASS = {1: 'mammal', 2: 'bird', 3: 'reptile', 4: 'fish', 5: 'amphibian', 6: 'insect', 7: 'other'}
zoo = pd.read_csv(io.StringIO(ZOO), header=None, names=['animal'] + TRAITS + ['class'])
kind = zoo['class'].map(CLASS)
print(zoo.shape[0], 'animals')
zoo.drop(columns='class').head(8)
''')
md("**The output:**")
code('''
tree = abstract(zoo[TRAITS].to_numpy(), kind='traits')
print(tree, '\\n')
for k, g in enumerate(tree.leaves, 1): print(f'group {k}:', ', '.join(zoo.animal[g.items]), '\\n')
check(tree, kind)
''')
md("**Read it like this:** look for dolphin and seal. They live in water, but they give milk, so they should stand in the branch of the 41 mammals. Then look for the tortoise: it has no teeth and lays eggs, so it may land with the birds. That is a mistake we report.")

md('''## Demo 5: recordings, and our equation
In a recording every value follows from the one before. Here the luck test fails, so our equation decides:

> **decomposability = (differentiation − integration) / boundary cost**   above 1: divide

**The data:** a runner's pulse (rest, run, rest, run, rest) and a random walk, which has no groups. Both are made up, so that we know the right answer.''')
code('''
g = np.random.default_rng(3); state = np.repeat([0, 1, 0, 1, 0], 24)
pulse = np.where(state == 1, 140, 70) + g.normal(0, 6, 120)
walk = 100 + np.cumsum(g.normal(0, 6, 120))
print('pulse, steps 20 to 30:', pulse[19:30].round().astype(int))
print('walk,  steps 20 to 30:', walk[19:30].round().astype(int))
found = {}
fig, ax = plt.subplots(1, 2, figsize=(12, 3))
for a, (name, x) in zip(ax, {'pulse': pulse, 'random walk': walk}.items()):
    found[name] = abstract(x[:, None], kind='series')
    a.plot(x, color=GREY, lw=.8); a.scatter(range(120), x, s=18, c=np.array([GREY, BLUE, GREEN])[found[name].labels() % 3], zorder=2)
    a.set_title(name + ': ' + (f'{len(found[name].leaves)} groups' if found[name].found else 'one whole')); a.set_xlabel('step')
plt.show()
for name, t in found.items(): print(name, '->', t, '\\n')
''')
md("**The equation, term by term.** Both recordings are cut into two parts, and we calculate whether the cut pays.")
code('''
def left(x, known):
    """mean squared error when x is predicted from these columns (least squares)"""
    A = np.column_stack([np.ones(len(x)), *known]); return ((x - A @ np.linalg.lstsq(A, x, rcond=None)[0]) ** 2).mean()

def equation(x, part):
    now, past, name, m = x[2:], [x[1:-1], x[:-2]], part[2:] * 1., len(x) - 2
    differentiation = m / 2 * np.log2(left(now, []) / left(now, [name]))
    new = m / 2 * np.log2(left(now, past) / left(now, [name, *past]))
    c = (part[2:] != part[1:-1]).mean(); H = -c * np.log2(c) - (1 - c) * np.log2(1 - c)
    size = np.bincount(part); cost = m * H + (np.log2(size).sum() - np.log2(len(x))) / 2
    return {'differentiation': differentiation, 'integration': differentiation - new, 'boundary cost': cost, 'DECOMPOSABILITY': new / cost}

pd.DataFrame({'pulse': equation(pulse, state), 'random walk': equation(walk, (walk > np.median(walk)).astype(int))}).round(2)
''')
md("**Read it like this:** both cuts look different (differentiation). But in the walk the past already explains nearly all of it (integration). So only the pulse is above 1.")

md("**How the prediction works, at step 25, when the runner starts:**")
code('''
now, past, name = pulse[2:], [pulse[1:-1], pulse[:-2]], state[2:] * 1.
rows = []
for title, known in (('only the past', past), ('the past + the group', [*past, name])):
    A = np.column_stack([np.ones(118), *known]); guess = (A @ np.linalg.lstsq(A, now, rcond=None)[0])[22]
    rows.append((title, guess, pulse[24], abs(guess - pulse[24])))
pd.DataFrame(rows, columns=['the system knows', 'prediction', 'real value', 'error']).round(1)
''')

md("## Demo 6: the entropy ladder\n**The data:** a made-up recording with resting, walking and running. The same question is asked again inside every part.")
code('''
g = np.random.default_rng(11)
day = np.concatenate([np.concatenate([g.normal(70, 4, 50), g.normal(100, 4, 50)]) for _ in range(2)] + [g.normal(165, 4, 80)])
tree = abstract(day[:, None], kind='series')
fig, ax = plt.subplots(tree.depth + 1, 1, figsize=(11, 1.9 * (tree.depth + 1)), sharex=True)
for d, a in enumerate(np.atleast_1d(ax)):
    a.scatter(range(len(day)), day, s=12, c=np.array([GREY, BLUE, GREEN, '#b3262e'])[tree.labels(d) % 4]); a.set_title('start: one whole' if d == 0 else f'rung {d}', loc='left')
plt.tight_layout(); plt.show()
print(tree, '\\n')
for n in tree.nodes:
    if n.children: print(f'{len(n)} steps, average {day[n.items].mean():.0f}: decomposability {n.height:.2f}, above 1 -> divide into', ' and '.join(f'{len(c)} steps (average {day[c.items].mean():.0f})' for c in n.children))
    else: print(f'{len(n)} steps, average {day[n.items].mean():.0f}: no border pays -> stop')
''')

md('''## Try your own texts
Change the lines and run the cell. Use many lines (20 or more) and let texts on one subject share words. With few or very different lines the honest answer is often "nothing here".''')
code("""
mine = '''
the cat chased the mouse
my cat sleeps on the sofa
a cat and a kitten play
the kitten drinks milk
cat food for a hungry kitten
the cat sleeps after food
our kitten chased a mouse
a sleepy cat on the sofa
the mouse ran from the kitten
kitten and cat share the food
the rocket flew to the moon
a rocket launch was delayed
astronauts landed on the moon
the launch of a new rocket
astronauts train for the launch
moon rocks came back by rocket
the astronauts saw the moon
a rocket carried two astronauts
the moon launch is on monday
astronauts repair the rocket
'''.strip().splitlines()
print(abstract(mine))
""")
nb = nf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}, "colab": {"name": "Abstractor-Demo.ipynb"}})
for i, c in enumerate(nb.cells): c["id"] = f"cell{i}"
nf.validate(nb); nf.write(nb, H / "Abstractor-Demo.ipynb"); print("cells", len(cells))
