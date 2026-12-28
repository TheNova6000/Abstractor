# The ladder: how hard can it get?

> **Guide.** *What:* The test plan, written before the run. *Use it when* you check whether a mark was moved. *Watch out:* locked: never change it.

Written on 2026-12-25 **before** any of these tests was run. Everything in this folder is new; results from before are in [older-results](../older-results/README.md).

## What makes data hard?
Research on test data for clustering changes these things: how much groups overlap, how unequal and how small they are, their shape ([repliclust](https://arxiv.org/abs/2303.14301), [HAWKS](https://arxiv.org/abs/2102.06940)), and how many levels lie above each other ([Peel and Schaub](https://arxiv.org/abs/2009.07525)). Read as summaries. We put them on one ladder.

## The steps
Every step has two forms: **numbers** (20 measured columns) and **words** (texts of 12 words). 40 data sets for each form and step. *Distance* is the distance between the centres of neighbouring groups, in units of the noise.

| Step | Name | Levels | Groups | Numbers: distance | Words: of 12 words |
|---|---|---|---|---|---|
| 0 | **Nothing** | 0 | none, 180 items | one cloud | all from one common list |
| 1 | **Easy** | 1 | 4 groups of 45 | 10 | 8 own, 4 common |
| 2 | **Medium** | 2 | 3 large, each with 3 small of 20 | 16 and 8 | 4 of the large group, 5 of the small, 3 common |
| 3 | **Hard** | 3 | 2, each with 3, each with 3 of 12 | 24, 12 and 6 | 3, 3 and 3, 3 common |
| 4 | **Very hard** | 3 | as step 3, sizes 5 to 30 | 16, 8 and 4, and 40 columns of pure noise | 2, 2 and 2, 6 common |
| 5 | **Not a tree** | 2 that cross | every item has a kind A (of 4) and a kind B (of 4) | 10 in each | 4 of A, 4 of B, 4 common |

**Real data, new for this program:** iris (3 kinds of flowers), wine (3 growers), breast cancer cells (2 kinds), and the code of Python's own library (functions: package and file). All come with Python or scikit-learn.

## How we judge, fixed now
- **Found:** a data set is climbed if *every* known group level is in the tree with F of at least .90 (F: how well the best group of the tree fits each known group; 1 is perfect). On step 0 it is climbed if the program says "no levels".
- **A step is passed** if at least 80% of its 40 data sets are climbed, for numbers and for words separately.
- **Pieces:** the share of groups in the tree that cut a true group instead of holding whole ones. Reported, no mark.
- **Beside it:** the full Ward tree without the luck test (did the tree or the test lose it?), and k-means with silhouette and HDBSCAN by the Rand index at the finest level.

## Predictions
| Step | Numbers climbed | Words climbed |
|---|---|---|
| 0 Nothing | 95% | 90% |
| 1 Easy | 100% | 95% |
| 2 Medium | 95% | 85% |
| 3 Hard | 75% | 50% |
| 4 Very hard | 5% | 0% |
| 5 Not a tree | 0% | 0% |

So the program should sit on **medium**, perhaps on hard. *What could go wrong:* made-up texts are cleaner than real ones; one group size per step; the smallest groups are close to the size at which the program stops.

---
**Added after the first run (the plan above is unchanged).** The first run used a program with a mistake: for words, code and traits the luck copies were dealt wrongly. The steps in *numbers* are not touched by it. The steps in *words* were run again with the repaired program on fresh data. The result for Python's library is not used. See [RESULTS.md](RESULTS.md).
