# Demo: what to say

> **Guide.** *What:* The words for the demo, slide by slide. *Use it when* you present. *Watch out:* the numbers belong to the pictures in this folder (seed 0).

**Before you start:** plug in the laptop. Double-click `DEMO.html`. Press **f** for full screen, **→** for the next slide, **←** to go back.

| Slide | Say |
|---|---|
| 1. Start | "Abstractor gets data without labels. It finds groups inside groups. If there are none, it says so. A computer can always draw a tree, even from random numbers. So we test every split against luck." |
| 2. Digits in | "These are 300 handwritten digits. For the computer each one is only a table of 64 brightness values. It does not know what a digit is." |
| 3. Digits out | "It made five groups. Four are perfect: only 5s, 6s, 4s and 0s. The other 179 stayed together, because no split there was clearly better than luck. It stops instead of guessing." |
| 4. Animals | "The same program, now with 16 traits of 101 animals. The colours are the real classes; we added them afterwards. Look at the dolphin: it is with the mammals, not with the fish." |
| 5. Two trees | "Left is biology, right is our result. The first split separates all 41 mammals from the rest. Fish are exact too. The tortoise landed with the birds: no teeth, lays eggs, has a tail. Frogs and snakes are mixed." |
| 6. Limits | "It does not name the groups. Small groups are hard. And the luck copies are random, so we run it more than once." |

**Live run:** double-click `RUN-LIVE.bat`. No internet needed. If it does not start, stay with the slides; they show the same result.

## Likely questions
- **Is this object detection?** "No. It is clustering. It says which items are alike, not what they are."
- **How does the luck test work?** "We make 19 copies of the data without groups. A split counts only if it beats all 19. By luck that happens about 1 time in 20."
- **Why is your tree not the same as biology?** "Biology sorts by ancestors. We sort by likeness in 16 traits. The backbone is only one of them."
- **Why 9 groups and not 7?** "Some are finer levels, like the sea mammals. Some are mistakes, like frogs with snakes."
- **Is it always this good?** "No. For animals it is steady. For digits, 3 of 12 runs found nothing."
- **Where is the data from?** "Digits come with scikit-learn. Animals are the Zoo data set of the UCI repository. The level *backbone or not* in the left tree we added from school biology."
- **Did you write it yourself?** "An AI assistant wrote most of the code. I can explain every step."
- **What is new in version 1.1?** "Data in the order of time, like a pulse or a movement sensor. There a slow drift looks like two groups. So I use one equation instead of luck: what makes the parts different, minus what the past already explains, divided by what the border costs. Above 1 it divides. A pulse with rest and running gives 5.59, a random walk .24." *(More: `../THE-LADDER.md`.)*
- **Is the new part better?** "On 200 recordings without groups it invents none; the old test invented some in 128. It fails on short storms in a long calm, and I have not compared it with a hidden Markov model."
