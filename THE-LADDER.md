# The ladder: groups in data that has an order in time

> **Guide.** *What:* The new part of Abstractor 1.1 explained in full: why, what, how, by hand, tests, limits, questions. *Use it when* you explain `kind="series"` or prepare a viva. *Watch out:* every number here comes from `code/ladder_by_hand.py` or the lab's records; run it again after a change.

**In one sentence:** the ladder cuts a recording into groups only where the difference between the parts is worth more than what the cut tears apart and costs.

| Part of this document | Question |
|---|---|
| 1, 2 | **Why** do we need it? |
| 3, 4 | **What** is it? |
| 5, 6, 7 | **How** does it work, step by step and by hand? |
| 8, 9 | **How well** does it work, and where does it fail? |
| 10, 11, 12 | how to use it, who found what, questions a teacher may ask |

## 1. Why: the old judge does not know time
Abstractor's first judge is the **luck test**: a split counts if it beats 19 copies of the data without groups. That works for texts, animals and pictures, where the order of the items means nothing.

In a recording the order means a lot. Your pulse now is almost your pulse one second ago. Such a signal drifts up, stays there for a while, drifts down. Cut it into "high" and "low" and the two halves look very different, **although nothing happened that deserves two names.** The copies jump around without memory, so they never look like that, and the real data always "beats luck".

*Tried again for this document:* ten **random walks** of 300 steps (each step = the last one plus a random bit; there are no groups by construction).
| Judge | invents groups in |
|---|---|
| luck test, `kind="numbers"` | **7 of 10** |
| ladder, `kind="series"` | **0 of 10** |

In the lab the luck test invented groups in 40 of 40 longer walks.

## 2. Where the idea comes from
The owner asked for **one equation instead of simulated luck**, and noticed that one force is not enough: there is order and disorder, a force that divides and a force that comes back. Research showed that both have names since long ago:

| Force | In plain words | Name used here |
|---|---|---|
| what makes the parts different | resting and running are not alike | **differentiation** |
| what ties the parts together | the next second follows from the last | **integration** |

A family is a picture for it: the members differ (differentiation), yet they know much about each other (integration). A border between two families is real only if they differ by **more** than they share.

## 3. What: the equation
> ### decomposability = ( differentiation − integration ) / boundary cost

| Value | Meaning | What the ladder does |
|---|---|---|
| above 1 | the border earns more than it costs | divide, then ask again inside every part |
| below 1 for every division tried | nothing pays | "one whole" |

**Everything is counted in bits.** A bit is one yes-or-no answer. The question behind it is always the same: *how many bits does it take to write the recording down?* If two groups make the description shorter, although we must also write down where the groups lie, the groups are real. This is the principle of the shortest description (*minimum description length*).

## 4. The three terms, one by one
### Differentiation: how much tighter are the parts?
> differentiation = (m / 2) · log₂( T / W )

- *m* = number of steps, *T* = spread (variance) of the whole, *W* = spread that is left inside the parts.
- **Why a logarithm?** Writing a number down costs about log₂(its spread) bits: the wider the values scatter, the more digits are needed. Half as much spread saves half a bit for each step, because variance is spread squared.
- *Alone it is not enough:* a random walk has large differentiation too.

### Integration: what would the cut tear apart?
> integration = differentiation − (m / 2) · log₂( T given the past / W given the past )

- We first predict every step from the **two steps before** it (a straight-line prediction). What is left over is the surprise.
- Then we ask again: does the name of the group still help, **when the past is already known?** What the past could have told us anyway is taken off.
- If a signal only drifts, the past explains almost everything, and the names of the groups add almost nothing.

### Boundary cost: what does it cost to say where the groups are?
> boundary cost = m · [ H(c) + c · log₂(k − 1) ] + (d / 2) · ( Σ log₂ nᵢ − log₂ n )

| Piece | Pays for |
|---|---|
| H(c) = −c log₂ c − (1 − c) log₂(1 − c) | saying at every step whether the group changes; *c* = share of steps with a change. Few changes are cheap, constant jumping is dear |
| c · log₂(k − 1) | saying **which** other group comes next, if there are more than two |
| (d / 2) · (Σ log₂ nᵢ − log₂ n) | saying where the middle of each part lies, in *d* columns. Every part pays by its **own** size *nᵢ* |

The last line was a discovery on the way: at first every part paid for the size of the whole, so small real groups were too expensive and got lost (experiments EX43 and EX44).

## 5. By hand: the pulse of a runner
A watch measures the pulse 120 times: **rest, run, rest, run, rest**, 24 values each. At rest about 70, running about 140, always ±6. Two columns of a table would work the same way; here it is one.

| Step | Calculation | Result |
|---|---|---|
| steps with two steps before them | 120 − 2 | m = 118 |
| spread of the whole; inside the two groups | | T = 1226, W = 39.8 |
| **differentiation** | 118/2 · log₂(1226 / 39.8) = 59 · 4.94 | **291.7 bits** |
| the same when the past is known | T = 239.1, W = 39.0 | |
| what remains of the gain | 59 · log₂(239.1 / 39.0) = 59 · 2.62 | 154.4 bits |
| **integration** (what the past knew already) | 291.7 − 154.4 | **137.3 bits** |
| 4 changes in 118 steps | c = .034, H(c) = .214; 118 · .214 | 25.2 bits |
| places of two groups, 48 and 72 steps | ½ · (log₂ 48 + log₂ 72 − log₂ 120) | 2.4 bits |
| **boundary cost** | 25.2 + 2.4 | **27.6 bits** |
| **decomposability** | 154.4 / 27.6 | **5.59 → divide** |

**The same with a random walk** of 120 steps, cut into its high and its low half (also 4 changes):
| | pulse | random walk |
|---|---|---|
| differentiation | 291.7 | 119.9 |
| integration | 137.3 | **113.2** |
| left | 154.4 | 6.7 |
| boundary cost | 27.6 | 27.7 |
| **decomposability** | **5.59** | **.24 → one whole** |

This is the whole point in one table: **both look divided, but in the walk nearly all of the difference is only the past going on.** One force alone would have cut both.

## 6. How: the steps of the program
| Step | What happens | Why |
|---|---|---|
| **0. Same scale** | every column gets mean 0 and spread 1 | a column in grams must not drown one in kilograms |
| **1. A first guess** | Ward's tree offers a division into 2 parts | it is quick and needs no start value |
| **2. Pull back** | stray items get the name of their neighbours, if that is cheaper (section 7) | one wrong name in the middle costs two changes and destroys a true border |
| **3. Judge** | the equation. If above 1, take this division | |
| **4. Else try more** | 3, 4, … up to 9 parts. The **smallest** number that pays is taken | sometimes three groups pay and two do not |
| **5. Again inside** | the same in every part, until nothing pays | this gives the levels: groups inside groups |

Parts with fewer than 6 items are given to their nearest neighbour group. Nothing is drawn by lot: the same table always gives the same tree.

**Two details that made it work**
- **Two ways to pull back, the shorter description wins.** High up in the tree a group still holds several states and looks very wide, so it draws in items that do not belong to it. One way therefore gives all groups the same width, the other lets every group have its own. The program tries both and keeps the one that saves more bits (EX48).
- **Every part may have its own spread.** Resting is calm, running is wild. A group may be written with its own width; that costs one more number and one bit to say so (EX46).

## 7. By hand: pulling a stray value back
At rest (70 ± 6) the watch once shows **108**. Which name is cheaper?
- *Distance* costs (value − middle)² / (2 · spread · ln 2) bits, with spread 36: divide by 49.9.
- *Changing the name* costs −log₂(c) = −log₂(.034) = **4.9 bits**. Going there and back: 9.8. Keeping the name costs .05.

| Name for this one value | Distance | Changes | Sum |
|---|---|---|---|
| rest | (108 − 70)² / 49.9 = 28.9 | 0 | **28.9** |
| run | (108 − 140)² / 49.9 = 20.5 | 9.8 | 30.3 |

It stays *rest*, although 108 is nearer to 140. With two such values in a row the distances count twice (57.8 against 41.0 + 9.8 = 50.8), and it becomes *run*. **One odd value is noise, several are news.** The program finds the cheapest names for the whole recording at once (Viterbi's method: keep, for every step, only the cheapest way that leads there).

## 8. How well does it work?
Every test had its pass marks written down **before** the run.

| Test | Data | Result |
|---|---|---|
| EX41 | the old luck test on time data | groups invented in 40 of 40 random walks: the reason for all this |
| EX42 | first equation | dropped after its trial |
| EX43 | with pulling back | 3 of 4 marks: small groups lost |
| **EX44** | every part pays by its own size | **passed, 4 of 4** |
| EX45 | **16 real people** with a movement sensor | 3 of 4 marks, not passed. Agreement with what they did: **.62**, luck test .40 |
| **EX46** | own spread for every part | **passed, 4 of 4**; cost a little for big groups |
| EX47 | news, instead of Sociality's way | not passed: .333 against .447 |
| **EX48** | two ways of pulling back | **passed, 4 of 4: this version is in the library** |
| EX49 | count the first moment after a gap | dropped, no gain |

**The version in the library,** 200 made-up series without groups: invented in **0**, the luck test in 128.

## 9. Where it fails
| ❌ | Why |
|---|---|
| **Bursts:** long calm with short storms. Groups in 36 of 40 such series that should be one whole | the equation thinks in bell curves. Calm and storm look like two groups with different widths. One may even say they are two; we had called them one |
| **Naming what people do:** a plain mixture model (BIC) reached .81 on the same 16 people, the ladder .62 | but BIC found groups in all 80 recordings that had none, the ladder in none |
| **A state visited once, briefly** | its first moment after a jump has no past and is not counted |
| **Not compared yet:** hidden Markov model | the old, well-known method for such data. The test is written (EX50) and was not run |
| **Texts, tables without order** | there is no past, so only one force is left. Use the other kinds |

## 10. Use it
```python
import numpy as np
from abstractor import abstract

tree = abstract(table, kind="series")     # rows = steps in time, columns = what was measured
print(tree)
tree.found                                # False: one whole
tree.root.height                          # decomposability of the first border; None if there is none
tree.labels()                             # number of the finest group for every step
```
- **Say `kind="series"` yourself.** A table does not show that its rows follow each other, so it is never guessed.
- Steps must follow each other without holes. One row for one or two seconds of a sensor works well.
- All pairs are compared: about 1,500 rows take a few seconds.
- The groups have **no names**. The program says "these steps belong together", not "this is running".

| File | What |
|---|---|
| `abstractor/ladder.py` | the ladder: `climb` (all levels), `divide` (one box), `decomposability` (the equation), `_pull_back` (section 7) |
| `abstractor/tree.py` | `abstract()`, makes the tree you print |
| `code/ladder_by_hand.py` | the numbers of sections 5 and 6 |
| `tests/test_abstractor.py`, class `Series` | 5 tests: finds states; walk, wave and noise stay whole; same groups as in the lab |

## 11. Who found what
| Piece | From |
|---|---|
| differentiation and integration | Lawrence and Lorsch 1967; Tononi 1994 |
| wholes whose parts are nearly independent | Simon and Ando 1961 |
| shortest description | Rissanen 1978 |
| pulling back by the price of a change | jump models, Bemporad and others 2018 |
| **the owner's part** | one equation instead of simulated luck; both forces in it; asking at every level where a system breaks |
| **the joining** of both forces over one cost, on every level of a tree | **not found** in about 25 searches. Say "we did not find it", never "we discovered it" |

All equations with their proofs and doubts: `../Abstractions/docs/LADDER-EQUATIONS.md`.

## 12. Questions a teacher may ask
**What is a bit here?** The unit of description length. If a description gets 10 bits shorter, a program that wrote the data down would need 10 fewer yes-or-no answers.

**Why divide by the cost and not subtract it?** Both say the same about "pays or not": above 1 is the same as gain minus cost above 0. The quotient can be compared between large and small boxes.

**Why two steps of the past?** One step tells where the signal is, two also tell in which direction it goes. More steps need more data in every group. We did not test which number is best.

**Is it supervised?** No. It gets no labels and no number of groups. Labels are used only afterwards, to measure how good it is.

**Did you tune it?** Its form was changed after failed tests, on made-up data with new random numbers for every test. It has no setting for the user. The limits 6 (smallest group), 9 (most parts at once) and 2 (past steps) are fixed.

**Is it better than what exists?** Better than our own luck test on time data. On naming activities a mixture model is better. A hidden Markov model was not compared.

**What is the difference between a level and a cluster?** A cluster is one group. A level is a whole way of cutting: first *rest* and *movement*, inside movement *walking* and *running*.

## 13. Three sentences to remember
1. **Different is not enough; the difference must be more than what the past already explains.**
2. **A border must pay for itself, in bits.**
3. **"One whole" is a good answer.**
