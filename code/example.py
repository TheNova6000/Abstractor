"""A first try: texts about animals and machines, then the same words dealt out at random.   python example.py"""
import numpy as np
from collections import Counter
from abstractor import find_levels, translate_texts

SUBJECTS = {'cats':   'cat kitten purr whiskers meow litter claws fur paws',
            'dogs':   'dog puppy bark leash wag kennel bone fur paws',
            'trains': 'train rails station platform carriage conductor whistle engine wheels',
            'cars':   'car road petrol bonnet gearbox driver clutch engine wheels'}
random = np.random.default_rng(1)
texts = [(name, ' '.join(random.choice(words.split(), 6, False))) for name, words in SUBJECTS.items() for _ in range(25)]


def show(title, texts):
    result = find_levels(*translate_texts([t for _, t in texts]))
    print(title, result)
    for items, depth in result.nodes:
        if depth <= 2: print('   ' * depth, len(items), 'texts:', dict(Counter(texts[i][0] for i in items)))


show('Texts on four subjects:', texts)
every = ' '.join(t for _, t in texts).split()
show('The same words, mixed:', [('mixed', ' '.join(random.choice(every, 6))) for _ in range(100)])
