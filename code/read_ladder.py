"""Tables of the ladder, by the rules of tests-new/PLAN.md.   read_ladder.py <ladder.json>"""
import json, sys
import numpy as np
R = json.load(open(sys.argv[1])); mean = lambda q: float(np.mean(q)); steps = list(dict.fromkeys(r['step'] for r in R if r['form'] != 'real'))
for form in ('numbers', 'words'):
    print(f'\n**{form.capitalize()}**\n\n| Step | Climbed | Passed (80%) | Fit of each level, coarse to fine | Full tree without the luck test | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |\n|---|---|---|---|---|---|---|---|---|')
    for s in steps:
        q = [r for r in R if r['form'] == form and r['step'] == s]; c = mean([r['climbed'] for r in q]); f = lambda k: ', '.join(f'{x:.2f}' for x in np.mean([r[k] for r in q], 0)) if 'fit' in q[0] else '-'; a = lambda m: f"{mean([r['rand'][m] for r in q]):.2f}" if 'rand' in q[0] else '-'
        print(f"| {s} | {sum(r['climbed'] for r in q)} of {len(q)} | {'**yes**' if c >= .8 else 'no'} | {f('fit')} | {f('fit_full_tree')} | " + (f"{mean([r['pieces'] for r in q]):.0%}" if 'pieces' in q[0] else '-') + f" | {a('abstractor')} | {a('kmeans')} | {a('hdbscan')} |")
print('\n**Real data**\n\n| Data | Items | Known groups | Fit of each level | Full tree | Nearest neighbour of the same group | Pieces | Rand, finest: Abstractor | k-means | HDBSCAN |\n|---|---|---|---|---|---|---|---|---|---|')
for r in R:
    if r['form'] == 'real': g = lambda k: ', '.join(f'{x:.2f}' for x in r[k]); print(f"| {r['name']} | {r['items']} | {', '.join(map(str, r['known']))} | {g('fit')} | {g('fit_full_tree')} | {r['neighbour']:.0%} | {r['pieces']:.0%} | {r['rand']['abstractor']:.2f} | {r['rand']['kmeans']:.2f} | {r['rand']['hdbscan']:.2f} |")
