# Abstractor

> **Guide.** *What:* The library: install, use, limits. *Use it when* you want groups from data without labels. *Watch out:* keep the numbers honest; run the tests after a change.

**Give it data without labels. You get a tree of groups inside groups, or the answer that there are none.**

```python
from abstractor import abstract

tree = abstract(headlines)      # a list of texts, or a table, or pictures ...
print(tree)
```
```
100 items (texts): 6 finest groups, 4 steps deep
├─ 50 items  engine, wheels, road, carriage
│  ├─ 25 items  carriage, rails, station, whistle
│  └─ 25 items  road, bonnet, petrol, driver
└─ 50 items  fur, paws, kitten, claws
   ├─ 25 items  bark, dog, kennel, leash
   └─ 25 items  kitten, claws, meow, cat
      ...
```
Nobody told it that the texts are about trains, cars, dogs and cats.

A computer can build a tree from anything, even from random numbers. The hard question is **which groups are really there**. Abstractor keeps a split only if it beats 19 copies of the same data without groups.

## Install
Python 3.10 or newer. In this folder:
```
python -m pip install .
```
Or without installing: keep the folder `abstractor/` beside your program. It needs `numpy`, `scipy`, `scikit-learn`. No language model, no training, no internet.

## Use
| Your data | Pass it as | `kind` |
|---|---|---|
| headlines, short texts | list of strings | `texts` |
| tags, words, shopping baskets | list of lists of words | `words` |
| measurements | numpy or pandas table, a row for each item | `numbers` |
| yes/no answers, few-valued traits | table | `traits` |
| small square grey pictures | array items x height x width | `pictures` |
| **steps in time:** sensors, movement, machines | table, one row for each step, in order | `series` (always say it) |

The kind is guessed. If the guess is wrong, say it: `abstract(data, kind="numbers")`. **A series is never guessed:** a table does not show that its rows follow each other.

```python
tree.found                 # False: nothing here beats luck
tree.labels()              # number of the finest group for every item
tree.labels(1)             # the same at the first step of the tree
tree.path(17)              # all groups item 17 lies in, from large to small
for node in tree.nodes:    # node.items, node.depth, node.words, node.children, node.share, node.luck
    ...
tree.save("tree.json")
```
| Option | Normal | Meaning |
|---|---|---|
| `recursive` | `False` | the recursive ladder, see below |
| `copies` | 19 | more copies = stricter; 19 means 1 chance in 20 to be fooled at a split |
| `smallest` | 6 | groups with fewer items are not split |
| `seed` | 0 | the luck copies; the same seed gives the same tree |

It compares all pairs, so a few thousand items are the practical limit.

## The recursive ladder
`abstract(data, recursive=True)` weighs everything anew inside every group: what all members share fades, what tells them apart comes forward. Tested on 25 December 2026 against the normal way (1 is perfect, for the smallest known groups):

| Data | normal | recursive | |
|---|---|---|---|
| numbers, most columns are noise | .35 | **.48** | clearly better |
| numbers, clean | .53 | .54 | no difference |
| texts of words, three levels | **.71** | .61 | clearly worse |
| data without groups | 2 of 80 wrongly split | 2 of 80 | no more invented |

**So: try it on tables with many columns, not on texts.** It did not pass all marks, therefore it is off.

## Data in the order of time: the ladder (new in 1.1, 27 December 2026)
```python
tree = abstract(table, kind="series")    # rows = steps in time
print(tree)                              # groups inside groups, or "one whole"
tree.root.height                         # how clearly the first border pays for itself, above 1; None if nothing pays
```
**Do not use `numbers` for such data.** That test does not know time and sees groups in anything that moves slowly. The ladder asks with one equation, in bits:

> **decomposability = (differentiation - integration) / boundary cost**

*Differentiation:* how much tighter the parts are than the whole. *Integration:* what the past already tells about the next step. *Boundary cost:* naming the parts and saying where they lie. No copies made by luck, no settings, always the same answer.

| Tested on | `numbers` | `series` |
|---|---|---|
| 200 made-up series **without** groups (noise, slow signals, walks, waves, rises): groups invented in | 128 | **0** |
| made-up series with small and big groups | | small .06 to .07 better, big .03 to .08 better |
| 16 people moving, agreement with their activities (1 is perfect); an earlier version of the ladder | .40 | **.62** |

**What it cannot do**
| | |
|---|---|
| ❌ **bursts:** long calm with short storms | it takes them for two groups in 36 of 40 series; `numbers` in none |
| ❌ better than all others | a plain mixture model named the activities of those 16 people better (.81), but it also found groups in all 80 recordings that had none |
| 🟡 a state visited once or twice for a short time | can stay glued to another one |
| 🟡 not compared yet | a hidden Markov model, the old method made for such data |
| ❌ texts and tables without time | use the other kinds; on news the same idea lost against Sociality's own grouping |

It gives **blind** groups: it does not know what you are looking for. Steps must follow each other without holes; one row for one or two seconds of a sensor works well. About 1,500 rows take a few seconds.
**Explained in full, with a pulse calculated by hand: [THE-LADDER.md](THE-LADDER.md).** 

## Ask more than once
The luck copies are random. One unlucky draw can close a branch: on handwritten digits 2 of 12 seeds stopped early. Run a few seeds and look whether the tree stays:
```python
for seed in range(5):
    print(len(abstract(data, seed=seed).leaves))
```

## How good is it?
| | |
|---|---|
| ✅ | the same machine finds known groups in news titles, program code, pictures, movement and animals |
| ✅ | it says "nothing here" on data without groups (99 of 100 sets) |
| ✅ | two levels in texts of words: 40 of 40 sets |
| 🟡 | in measured numbers one level for sure, two only sometimes (14 of 40, in a second run 24 of 40) |
| ❌ | the smallest groups of three levels are lost |
| ❌ | it does not say which level is the one you want; it often cuts too fine at the bottom |
| ❌ | groupings that cross, such as subject and language, do not fit into a tree |

As one flat list of groups, k-means or HDBSCAN are often as good or better. Use Abstractor when you want the **levels**, or an honest "nothing".

## Read more
| | |
|---|---|
| [notebook/](notebook/) | **try it:** three notebooks for Kaggle or Colab, everything inside, with outputs: [animals](notebook/Abstractor-Animals.ipynb), [handwritten digits](notebook/Abstractor-Digits.ipynb), [all demos with the equation](notebook/Abstractor-Demo.ipynb) |
| [demo/](demo/WHAT-TO-SAY.md) | **to present:** open `DEMO.html`; digits, animals and the two trees, with the words to say and a live run |
| [study-guide/](study-guide/STUDY-GUIDE.md) | **for exam and viva, and to send to friends:** everything on 9 pages, sums by hand, questions; also as PDF |
| [THE-LADDER.md](THE-LADDER.md) | **the new part, `kind="series"`:** why, what, how, by hand, tests, limits, questions |
| [HOW-IT-WORKS.md](HOW-IT-WORKS.md) | the complete system, with an example you can do by hand |
| [tests-new/RESULTS.md](tests-new/RESULTS.md) | from easy to very hard |
| `abstractor/` | the library: `tree.py` (what you call), `machine.py` (tree, luck test, translators), `ladder.py` (data in the order of time) |
| `tests/` | `python -m unittest discover -s tests` |
| `code/` | the program as it was tested, and the scripts of the tests |

Made by Srikrishna Batkeeri with the help of an AI assistant (Claude), which wrote most of the code and drafted these texts.

## Who made it
The idea, the questions and the decisions: Srikrishna Batkeeri. An AI assistant (Claude) wrote most of the code, ran the tests and drafted the texts. Known methods used here: Ward's tree, TF-IDF, permutation tests, minimum description length, jump models. The animals are the Zoo data set (R. Forsyth, UCI repository, CC BY 4.0); the digits come with scikit-learn.
