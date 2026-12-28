# How Abstractor works, from start to end

> **Guide.** *What:* The machine explained with an example by hand. *Use it when* you explain the library. *Watch out:* describes recursive=False; time data has its own document, THE-LADDER.md.

> any data → **translator** → points in one space → **tree** → **luck test** → a tree of groups, or "nothing here"

## The problem
Copies of a text form one report, reports of one happening form an event, events form a story. Every step forgets detail and keeps what is shared. That is *abstraction*. A computer can build such a tree from anything, even from random numbers. The question is which groups are really there.

## Step 1. The translator: every item becomes a point
A computer cannot compare a headline with a headline directly. So a small translator turns every item into a row of numbers. Similar items get similar rows and lie close together. We call this the *space*.

| Data | One item | What is measured |
|---|---|---|
| News | a headline | words; pieces of 3 to 5 letters |
| Program code | a function | words in names; functions it calls; pieces of letters |
| Pictures | a handwritten digit | pixels; rows and columns; blurred pixels |
| Movement | a few seconds of sensor data | values over time; frequencies |
| Animals | an animal | its traits |

- Rare words count more than common ones (TF-IDF).
- Every row is stretched to length 1. Then the likeness of two items is simply their dot product: 1 = same direction, 0 = nothing in common.
- If there are several measurements, their rows are laid side by side. The likeness is then the plain average.

After this step the machine no longer knows what kind of data it has.

## Step 2. The tree: join what is most alike
At first every item is its own group. Then the two groups are joined whose union increases the inner spread least (*Ward's method*). This is repeated until one group is left. Read from the top, the tree shows the largest split first.

## Step 3. The luck test: is this split real?
Start at the top split.
1. Measure how much of the whole spread this one split explains.
2. Make 19 copies of the data **without groups**:
   - *words, names, traits:* put all of them into one bag and deal them out again;
   - *measured numbers:* draw new points from one bell curve with the same spread and directions.
3. Build a tree for every copy and measure its top split too.
4. The real split counts only if it beats **all 19**. By luck alone that happens about once in 20 times.

## Step 4. Go on inside
If the split is real, do the same in both halves, and in their halves. A branch ends where luck does as well, or where fewer than 6 items are left. If already the first split fails, the answer is *"no levels: nothing here beats luck"*.

## An example by hand
| Animal | fur | milk | feathers | hunts |
|---|---|---|---|---|
| dog | 1 | 1 | 0 | 0 |
| cat | 1 | 1 | 0 | 1 |
| sparrow | 0 | 0 | 1 | 0 |
| eagle | 0 | 0 | 1 | 1 |

*(Simplified: only traits that are present.)*

1. **Likeness** = shared traits ÷ √(traits of one × traits of the other).
   Dog and cat: 2 ÷ √(2 × 3) = **.82**. Sparrow and eagle: 1 ÷ √(1 × 2) = **.71**. Cat and eagle share only "hunts": 1 ÷ √(3 × 2) = **.41**. Dog and sparrow: **0**.
2. **Tree:** dog joins cat, sparrow joins eagle. The top split is mammals against birds.
3. **Luck:** mix the traits among the animals. Now a "sparrow" may have fur and feathers. Fur and milk no longer come together, so the top split explains less.
4. With many animals, the real split beats the mixed copies. With only four, as here, the program would not even test: it needs at least 6 items.

## A variant: the recursive ladder
Between step 3 and 4 the translator may start anew inside every group (`recursive=True`). In a group of cats every text says *fur*, so the word stops counting there. In tables with many noisy columns this finds more small groups; in texts it finds fewer, because rarity cannot be learned from 20 texts. So it is off unless you ask for it ([numbers](README.md#the-recursive-ladder)).

## Data in the order of time: another judge (new in 1.1)
**Why.** In a slow signal neighbours are alike by themselves. The luck copies have no such memory, so the real data always "beats luck": on ten random walks without any group the luck test invents groups in seven.

**What.** `kind="series"` asks one equation instead, in bits:
> decomposability = (differentiation - integration) / boundary cost

*Differentiation:* how much tighter the parts are than the whole. *Integration:* what the two steps before already tell about the next one. *Boundary cost:* saying where the parts lie. Above 1: divide.

**How.** Ward's tree offers two parts; stray items are pulled back to their neighbours; the equation judges; if two parts do not pay, three to nine are tried; then the same inside every part.

| Example, 120 steps | differentiation | integration | cost | result |
|---|---|---|---|---|
| pulse: rest and running in turn | 291.7 | 137.3 | 27.6 | **5.59: two groups** |
| random walk: its high and low half | 119.9 | 113.2 | 27.7 | **.24: one whole** |

Both look divided. In the walk nearly all of the difference is only the past going on. **The full explanation, calculated step by step: [THE-LADDER.md](THE-LADDER.md).**

## What comes out
A tree of groups with their depth, and the finest group of every item. `python example.py` shows it for 100 short texts: animals against vehicles, below them cats, dogs, trains and cars. With the same words mixed at random it says that nothing is there.

## What it does not do
- **It does not say which level you want.** That depends on your question.
- **It cannot show two groupings that cross,** such as subject and language. A tree has room for one.
- **It loses very small groups,** above all in measured numbers. We built a sharper luck test; it found them, but cut real data into too many pieces, so we did not take it over (see [results](tests-new/RESULTS.md), part 5).
- **It knows nothing about meaning,** and about time only if you say `kind="series"`. Two words with the same meaning are two different words for it.

## Three sentences to remember
The translator decides what **can** be found. The luck test decides what we **believe**. The user decides what they **want**.
