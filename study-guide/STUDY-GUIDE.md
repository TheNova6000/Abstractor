# Abstractor: study guide for maths and data science

> **Guide.** *What:* The whole project on a few pages, with every sum worked out. *Use it when* you study for the exam or viva, or send the project to a friend. *Watch out:* complete on its own; it needs no other file.

**How to study it.** Read sections 1 to 3 for the idea, do section 4 with a pen, then answer section 10 without looking. To study with an AI, give it this file and the prompt in section 12.

## 1. The project in one minute
**Abstractor takes data without labels and returns groups inside groups, or says "nothing here".**

Example: give it 100 short texts. Nobody tells it the subjects. It answers:
```
100 texts
├─ 50 texts: vehicles
│  ├─ 25 trains
│  └─ 25 cars
└─ 50 texts: animals
   ├─ 25 dogs
   └─ 25 cats
```
*(These are the first two steps of its answer. The program shows typical words such as "engine, wheels"; the names are ours.)*

**Why is this hard?** A computer can build a tree from anything, even from random numbers. The real question is: *which groups are really there, and which are luck?*

**The four steps**
> data → **1. translator** → points → **2. tree** → **3. luck test** → **4. repeat inside** → answer

| Step | In plain words | Maths behind it |
|---|---|---|
| 1. Translator | turn every item into a row of numbers | vectors, TF-IDF, standardisation |
| 2. Tree | join the most alike groups, again and again | distance, Ward's hierarchical clustering |
| 3. Luck test | is this split better than in data without groups? | permutation test, simulation, SVD |
| 4. Repeat | the same inside each half | recursion |

## 2. Step 1: everything becomes numbers
One item = one row = one **vector** = one point in space. Similar items must get similar rows.

| Data | One item | What we measure |
|---|---|---|
| News | a headline | its words; its pieces of 3 to 5 letters |
| Program code | a function | words in names; functions it calls; letter pieces |
| **Pictures** | a handwritten digit | brightness of every pixel; sums; a blurred copy |
| Movement | some seconds from a phone sensor | values over time; frequencies |
| Animals | an animal | traits: fur, milk, feathers ... |

### What does "pictures" mean?
Not photos, and the project does **not make** pictures. It means: *a small picture can also be data, because a picture is only a table of numbers.*

We used 8 × 8 pictures of handwritten digits (they come with scikit-learn). Each cell is a pixel: 0 is empty, 16 is full ink. This is a real one, a handwritten **zero**:

<!-- figure: digit -->
```
 0  0  5 13  9  1  0  0
 0  0 13 15 10 15  5  0
 0  3 15  2  0 11  8  0
 0  4 12  0  0  8  8  0
 0  5  8  0  0  9  8  0
 0  4 11  0  1 12  7  0
 0  2 14  5 10 12  0  0
 0  0  6 13 10  0  0  0
```
See the ring of large numbers with zeros in the middle? That is the 0.

The picture becomes one row of 144 numbers:
| Measured | How many | Why |
|---|---|---|
| every pixel | 64 | where is ink? |
| sum of each row and each column | 8 + 8 = 16 | the rough shape |
| blurred pixels (mean of a pixel and its 4 neighbours) | 64 | a digit drawn slightly to the side still looks alike |

**Does it work?** On the pixels, two zeros have a likeness of .92, a zero and a one only .52. We gave the program 300 digits without telling it which is which. In one run it made a group of 28 pictures that were all sixes, one of 32 fours, one of 34 zeros and one of 27 fives. The other 179 pictures stayed together in one large group. So it finds *some* digits perfectly and does not separate the rest.

### Text: TF-IDF
A word counts more if it is **rare** in the other texts.
> weight = (1 + ln(times in this text)) × (ln((1 + n) / (1 + df)) + 1)

*n* = number of texts, *df* = number of texts that contain the word.

**Example,** n = 100, each word once in this text:
- "whiskers", in 2 texts: ln(101/3) + 1 = **4.52**
- "today", in 50 texts: ln(101/51) + 1 = **1.68**

So "whiskers" says much more about the subject.

### Measured numbers: standardise
> z = (x − mean) / standard deviation

Every column gets mean 0 and spread 1. Otherwise a column in grams would drown one in kilograms.

## 3. Likeness: the cosine
> cos(a, b) = (a · b) / (|a| |b|)

It measures the **angle** between two vectors, not their length. 1 = same direction, 0 = nothing in common.

**Length 1 makes it simple.** Divide every row by its length. Then:
- likeness = just the dot product a · b
- distance² = |a − b|² = |a|² + |b|² − 2 a·b = **2 − 2 cos**

So a high likeness always means a small distance. All likenesses at once are one matrix product: **S = Z Zᵀ**, where every row of Z is one item.

**Several measurements** (words *and* letter pieces) are laid side by side with equal weight. The likeness is then their average.

## 4. The whole method by hand
| | fur | milk | feathers | hunts | length |
|---|---|---|---|---|---|
| dog | 1 | 1 | 0 | 0 | √2 |
| cat | 1 | 1 | 0 | 1 | √3 |
| sparrow | 0 | 0 | 1 | 0 | 1 |
| eagle | 0 | 0 | 1 | 1 | √2 |

**a) Likeness.** Dog and cat share 2 traits: 2 / (√2 × √3) = **.816**. Sparrow and eagle: 1 / (1 × √2) = **.707**. Cat and eagle: 1 / (√3 × √2) = **.408**. Dog and sparrow: **0**.

**b) Distance** = √(2 − 2 cos). Dog–cat: **.606**. Sparrow–eagle: **.765**.

**c) Tree with Ward's method.** Always join the two groups whose union increases the inner spread least.
*Spread* = sum of squared distances of the points to their group's mean.

| Join | Height h | Spread added = h² / 2 |
|---|---|---|
| dog + cat | .606 | .184 |
| sparrow + eagle | .765 | .293 |
| (dog, cat) + (sparrow, eagle) | 1.765 | 1.558 |
| **total spread** | | **2.034** |

<!-- figure: tree -->
**d) How strong is the top split?** Its share of the total spread: 1.558 / 2.034 = **.77**. Mammals against birds explains 77% of all differences.

**e) Is that luck?** That is step 3. *(With only 4 animals the program would not test; it needs at least 6 items.)*

## 5. Step 3: the luck test
**Idea:** destroy the groups, keep everything else, and look how strong a split luck gives.

1. Measure the share of the top split in the real data.
2. Make **19 copies without groups**.
3. Build a tree for each copy and measure its top split.
4. The real split counts only if it beats **all 19**.

<!-- figure: luck -->
| Data | How a copy without groups is made |
|---|---|
| words, traits | put all of them in a bag, mix, deal them out again (*permutation*) |
| measured numbers, pictures | draw new points from **one bell curve** with the same spread and directions |

**Real numbers from the digits:** the top split explained **11.2%**. The best of the 19 copies reached 9.9%. So the split is real.

**Why 19?** If there were no groups, the real data would be just one of 20 equal data sets. The chance that it is the best is 1/20 = **5%**. That is the usual p ≤ .05.

**In exam words**
- *Null hypothesis H₀:* there are no groups.
- *Test statistic:* the share of the spread that the top split explains.
- *Decision:* reject H₀ if the real share beats all 19 copies (p = 1/20).
- *Type I error:* finding a group that is not there.
- *Type II error:* missing a group that is there.

**Step 4** repeats this in each half. A branch ends when luck does as well, or when fewer than 6 items are left.

## 6. Where linear algebra appears
| Idea | Where in the project |
|---|---|
| vector, length, dot product | every item; likeness |
| matrix product Z Zᵀ | all likenesses at once |
| orthogonal vectors (cos = 0) | two items with nothing in common |
| mean and centring | before measuring spread |
| covariance, eigenvectors, **SVD** | the bell-curve copies need the same *directions* and *spreads* as the real data |

**SVD in the luck test.** Centre the data and write X = U Σ Vᵀ.
- The rows of Vᵀ are the main directions of the data.
- σᵢ / √(n − 1) is the standard deviation along direction i.
- New points = random bell-curve numbers × these spreads, turned into these directions, plus the mean.

**This is the same maths as PCA.** PCA keeps only the strongest directions, to make data smaller. We keep all of them, to make copies.

**Small example.** Points (1,2), (2,3), (3,5), (4,6). Covariance matrix [[1.667, 2.333], [2.333, 3.333]]. Eigenvalues **4.978** and **.022**, sum 5.000.
- The first direction holds 4.978 / 5 = **99.6%** of the variance: the points lie almost on a line.
- Check with SVD: σ₁ = 3.864, and σ₁² / (n − 1) = 14.93 / 3 = **4.98**. The same.

## 7. How do we know if it is good?
Hide the right answer, run the program, then compare.

**Precision, recall, F1** (on pairs of items)
- *Precision:* of the pairs we joined, how many are right?
- *Recall:* of the pairs that belong together, how many did we join?
- *F1* = 2PR / (P + R)

**Example:** we joined 62 pairs, 51 are right, 101 would be right in total.
P = 51/62 = **.82**, R = 51/101 = **.50**, F1 = **.63** (with the rounded .82 and .50 you get .62).

**Adjusted Rand index:** agreement of two groupings, corrected for chance. 1 = the same, about 0 = no better than luck.

### Results
*Fit:* how well the best group in the tree matches each known group (an F-score; 1 is perfect).

| Data | Known groups | Fit | By chance |
|---|---|---|---|
| News titles | 211 events | **.76** | .22 |
| Program code | 95 files | **.59** | .16 |
| Digit pictures | 10 digits | **.85** | .19 |
| Movement of one person | 6 activities | **.83** | .32 |
| Animals | 7 classes | **.93** | .43 |

*Fit uses the known answer to choose the group. It says "the right groups are in the tree", not "the program knows which ones you want". Chance got the same help.*

| Made-up data, 40 sets each | Numbers | Words |
|---|---|---|
| no groups: says "nothing here" | 40 ✅ | 39 ✅ |
| one level | 40 ✅ | 40 ✅ |
| two levels | 14 ❌ | 40 ✅ |
| three levels | 0 ❌ | 0 ❌ |

## 8. Limits: say them before you are asked
1. **Three levels are too hard.** It finds the large groups and loses the smallest.
2. **It does not know which level you want.** Animals, or dogs and cats? That depends on your question.
3. **Luck plays a part.** The 19 copies are random. With 300 digits, 3 of 12 runs found nothing at all. So run it several times.
4. **As one flat list, k-means or HDBSCAN is often better** (in 3 of 5 kinds of data). Our strength is the levels and an honest "nothing".
5. **It knows no meaning.** "Car" and "automobile" are two different words for it.
6. **Crossing groups do not fit.** Subject *and* language cannot both be in one tree.
7. **Slow for large data.** It compares all pairs, n(n − 1)/2: 1,000 items make 499,500 pairs.

**A mistake we found.** First we shuffled the letter pieces of words one by one. But pieces of one word always come together, so every real text looked "better than luck". The program invented groups in **59 of 60** empty sets. Now we deal whole words: **1 of 60**. *Lesson: check the test, not only the method.*

## 9. How Sociality uses the idea
Sociality is our news archive. It puts reports of one happening together. It uses the same first step, but **not** the same program, because news has time.

| | Abstractor | Sociality |
|---|---|---|
| Joining | Ward: smallest growth of spread | average linkage: highest mean likeness |
| Time | not used here; a judge of its own for time data in section 15 | likeness × e^(−hours/48) |
| Stops | when luck does as well | when the mean likeness is under .22 |
| Result | a tree | events, and messages inside them |

**Example.** Two articles have a mean likeness of .45.
- 24 hours apart: .45 × e^(−0.5) = .45 × .61 = **.27** → over .22, joined
- 72 hours apart: .45 × e^(−1.5) = .45 × .22 = **.10** → not joined

**New: "What ties it together".** Under each story of 3 or more articles the site shows the words that hold it, for example *Christmas truce, in 17 of 18*. A word ties strongly if it is **rare in the archive but common in the story.**
*Calculated:* a word stands in 4 of 4 articles of a story. If every article followed the archive, a word with share .002 would cost 4 · log₂(1/.002) = 35.9 bits. If the story has a habit of its own, it costs 9.7 bits. **Saved: 26.2 bits.** For a common word with share .2 it is 9.3 − 2.9 = only **6.4 bits**.

**Weak point:** after 48 × ln(1/.22) = **73 hours** even two equal articles cannot be joined directly.

**How good?** F1 **.448** against .372 for our first method, on 4,009 Olympics headlines grouped by people. Most of our own news was labelled by an AI, and no person checked those labels.

## 10. Questions a teacher may ask
**Is this supervised or unsupervised?** Unsupervised. It gets no labels. Labels are used only afterwards, to measure how good it is.

**Why cosine and not plain distance?** A long and a short text on one subject point the same way but lie far apart. After making every row length 1, both give the same order.

**Why not k-means?** You must tell k-means the number of groups. It also always gives groups, even in random data, and it gives no levels.

**Why hierarchical clustering?** It gives groups inside groups, and the number need not be known.

**Ward or average linkage?** Ward joins where the inner spread grows least and likes compact groups. Average linkage joins where the mean likeness is highest.

**What does p = .05 mean here?** If there were no groups, a split would pass this test about 1 time in 20. It does *not* mean "95% sure that the group is right".

**Why not 99 copies?** Stricter (p = .01) but slower, and small groups get lost more often.

**You test many splits. Is that a problem?** Yes, each test can be fooled. It helps that a branch is tested only if the split above it was real, and we checked it: 99 of 100 empty sets gave "nothing".

**Is it machine learning?** Yes, unsupervised learning. It has no neural network and no training on labelled examples.

**Feature extraction or feature selection?** Extraction: we compute new numbers (TF-IDF, blurred pixels). Only constant columns are removed, which is a simple selection.

**What is PCA, and do you use it?** PCA finds the directions of largest variance. We use the same maths (SVD), not to shrink the data but to make copies without groups.

**What is new, and what is known?** TF-IDF, cosine, Ward and permutation tests are all known. Our work is putting them together for five kinds of data and testing honestly.

**Who wrote it?** An AI assistant (Claude) wrote most of the code and drafted these texts. Say so if asked, and be able to explain every step.

## 11. Where it fits in the data science course
| Module | In this project |
|---|---|
| I, II Basics, pre-processing | cleaning, normalisation, NumPy matrices |
| III Analysis | mean, spread, covariance, bell curve |
| IV Dimensionality reduction, features | feature extraction; SVD and PCA |
| V Data models | hierarchical clustering against k-means |
| VI Evaluation | precision, recall, F1, adjusted Rand, tests on fresh data |
| X Ethics | naming limits, who made the labels, and the help of an AI |

*Not in this project, so study it elsewhere:* regression, decision trees, LDA, t-SNE, cross-validation, recommendation systems, Tableau and Power BI.

## 12. Study with an AI
Give the AI this file and this text:
```
I am a second-year student. Teach me the attached study guide for my maths and data science exam.
Use simple, short words. Go one section at a time.
For each section: explain it with one small example, then ask me one question and wait for my answer.
If I am wrong, give a hint first, not the answer.
Use only the numbers in the guide. If something is not in it, say so.
At the end, ask me ten viva questions, one by one, and tell me what to repeat.
```

## 13. Words to know
| Word | Meaning |
|---|---|
| vector | a row of numbers; a point in space |
| feature | one measured number of an item |
| clustering | finding groups without labels |
| dendrogram | the drawing of the tree |
| spread | sum of squared distances to the mean |
| permutation | the same things in a new, random order |
| null hypothesis | "there is nothing here"; what we try to disprove |
| seed | the starting number for random choices; same seed, same result |

## 14. Run it yourself (you need the folder `Abstractor`)
```
python -m pip install .
```
```python
from abstractor import abstract
from sklearn.datasets import load_digits

pictures = load_digits().images[:300]
for seed in range(5):
    print(len(abstract(pictures, seed=seed).leaves), "groups")   # 1 means: nothing found
```

## 15. New: data that has an order in time
**Why a second judge?** Your pulse now is almost your pulse a second ago. Such a signal drifts up and down by itself. The luck copies of section 5 have no memory, so real time data always "beats luck". On 10 random walks **without any group** the luck test invented groups in **7**.

**What instead?** One equation, in bits:
> decomposability = (differentiation − integration) / boundary cost

| Term | Question | Formula |
|---|---|---|
| differentiation | how much tighter are the parts than the whole? | (m/2) · log₂(T / W) |
| integration | how much of that did the past already tell? | what is lost when the two steps before are known |
| boundary cost | what does it cost to say where the parts are? | bits for the changes + bits for the places |

*T* = variance of the whole, *W* = variance inside the parts, *m* = number of steps. **Above 1: divide. Below 1: one whole.**

<!-- figure: ladder -->
**By hand,** 120 steps each, 4 changes each:
| | pulse, rest and running in turn | random walk, high and low half |
|---|---|---|
| T and W | 1226 and 39.8 | 762 and 186 |
| differentiation = 59 · log₂(T/W) | 59 · 4.94 = 291.7 | 59 · 2.03 = 119.9 |
| integration | 137.3 | 113.2 |
| boundary cost | 27.6 | 27.7 |
| **decomposability** | 154.4 / 27.6 = **5.59** | 6.7 / 27.7 = **.24** |

**Read it like this:** both look divided. In the walk nearly all of the difference is only the past going on, so there is nothing to divide.

**How the program climbs:** guess two parts (Ward) → pull stray items back to their neighbours → judge → if it does not pay, try 3 to 9 parts → the same inside each part.

**How good?** 200 made-up series without groups: groups invented in **0**, the luck test in 128. On 16 people with a movement sensor the groups fit their activities at **.62** (luck test .40; a plain mixture model .81, but that one also found groups in all 80 empty recordings).

**Limits:** long calm with short storms looks like two groups to it (36 of 40). It was not compared with a hidden Markov model. It is only for data in the order of time.

**Exam words:** *entropy* H(p) = −p log₂ p − (1−p) log₂(1−p), the bits for one yes-or-no answer · *minimum description length*, the shortest description wins · *autoregression*, predicting a value from the values before it.

```python
tree = abstract(table, kind="series")    # rows = steps in time
```
