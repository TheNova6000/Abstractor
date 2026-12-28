# Results of the new tests

> **Guide.** *What:* Results of the ladder and the five kinds. *Use it when* you need a number. *Watch out:* add new tests below, do not mix them with old ones.

25 December 2026. The rules were written down before: [PLAN.md](PLAN.md). One example of every step is in [cases/](cases/) as a table you can open; the known groups stand in its first columns.

## 1. From easy to very hard
A data set counts only if **every** known level was found. A step is passed with 32 of 40.

| Step | | Numbers | Words |
|---|---|---|---|
| 0 | **Nothing** | 40 of 40 ✅ | 39 of 40 ✅ |
| 1 | **Easy** | 40 of 40 ✅ | 40 of 40 ✅ |
| 2 | **Medium** | 14 of 40 ❌ | 40 of 40 ✅ |
| 3 | **Hard** | 0 of 40 ❌ | 0 of 40 ❌ |
| 4 | **Very hard** | 0 of 40 ❌ | 0 of 40 ❌ |
| 5 | **Not a tree** | 0 of 40 ❌ | 0 of 40 ❌ |

**It sits on medium:** two levels in words, one in numbers. How well each level was found (1 is perfect), from the largest groups to the smallest:

| Step | Numbers | Words |
|---|---|---|
| Medium | 1.00, 0.84 | 1.00, 1.00 |
| Hard | 1.00, 1.00, 0.54 | 1.00, 1.00, 0.71 |
| Very hard | 1.00, 0.72, 0.36 | 1.00, 0.97, 0.54 |

So on *hard* it finds the two upper levels perfectly and loses only the smallest one. In numbers the full tree still contains it (.94); the luck test is too strict there. That is the next thing to improve.

Our guesses before the test were too high: we expected 95% for medium numbers (it was 35%) and 75% and 50% for hard (0%).

## 2. Five kinds of real data, one machine
| Data | Known groups | Found | By chance | Levels invented in empty data |
|---|---|---|---|---|
| News titles | 211 events | .76 | .22 | 0 of 20 |
| Program code | 95 files | .59 | .16 | 1 of 20 |
| Pictures of digits | 10 digits | .85 | .19 | 0 of 20 |
| Movement of one person | 6 activities | .83 | .32 | 0 of 20 |
| Animals | 7 classes | .93 | .43 | 0 of 20 |

*Found:* for each known group we take the group of the tree that fits it best (F, 1 is perfect). This uses the known answer, so it says "the right groups are in the tree", not "the program knows which ones you want". Chance got the same help.
As one flat list of groups, standard methods (k-means, HDBSCAN) were better in three of the five.

## 3. Three small tables of numbers
| Data | Known groups | Found | Rand index: Abstractor | k-means | HDBSCAN |
|---|---|---|---|---|---|
| Iris flowers | 3 | .77 | .54 | .55 | .54 |
| Wine | 3 | .92 | .77 | .88 | .57 |
| Breast cancer cells | 2 | .90 | .60 | .69 | .37 |

On iris the result depends on the random copies: with some it finds two groups, with others none.

## 4. A mistake we found and repaired
The first version shuffled the letter pieces of words one by one. But the pieces of one word always come together. So any real text looked "better than luck", and the program invented levels in **59 of 60** empty sets of news, code and animals. Now whole words are dealt out: **1 of 60**. The real groups are still found.

## 5. A repair that was not taken over
The luck test loses small groups in measured numbers. We built a less strict one that looks at the first three cuts together, and also along the strongest directions. Four marks were fixed before the test on fresh data:

| Mark | Result | |
|---|---|---|
| Numbers, medium: at least 32 of 40 sets solved | 39 of 40 (old test on the same sets: 24) | ✅ |
| Smallest groups found better on hard and very hard | .53 to .80, and .39 to .47 | ✅ |
| Does not start to invent groups | 5 of 120 shapes, 2 of 100 empty sets | ✅ |
| Does not cut real data into more pieces | movement 25% to 84% pieces, pictures 41% to 69%, animals 29% to 45% | ❌ |

All four were needed, so **the old test stays**. The reason: our luck copy for numbers is one bell curve. Real data is never exactly a bell curve, and a sharper test sees every small difference and calls it a group. The luck copy has to become more realistic first.

*(On these fresh sets the old test solved 24 of 40 at medium, in the first run 14 of 40. Such differences between runs are normal; both are under the mark of 32.)*

## Files
| File | Content |
|---|---|
| `cases/*.csv` | one example data set for every step |
| `ladder-first-run.json` | every set of the first run; use the rows with `"form": "numbers"` |
| `five-kinds-and-words.json` | the repaired program (`new`) beside the first one (`old`) |
| `../code/ladder.py`, `../code/read_ladder.py` | make the data and the tables again |

News titles and the other real data are not copied here; they belong to their authors: news titles [OG2021](https://arxiv.org/abs/2502.06648), movement and animals from the UCI repository, digits from scikit-learn.
