"""The numbers of THE-LADDER.md, computed with the library itself.   python ladder_by_hand.py"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from abstractor import abstract
from abstractor.ladder import PAST, _entropy, decomposability

lg = np.log2


def forces(x, name):
    """one column, one common spread: every term of the equation on its own"""
    x = np.asarray(x, float); n, k, t = len(x), name.max() + 1, np.arange(PAST, len(x)); m = len(t); size = np.bincount(name)
    box = [(name[t] == i).astype(float) for i in range(1, k)]; past = [x[t - s] for s in range(1, PAST + 1)]
    def left(known): A = np.column_stack([np.ones(m), *known]); r = x[t] - A @ np.linalg.lstsq(A, x[t], rcond=None)[0]; return float((r ** 2).mean())
    T, W, TP, WP = left([]), left(box), left(past), left([*box, *past]); D = m / 2 * lg(T / W); G = m / 2 * lg(TP / WP); c = float((name[t] != name[t - 1]).mean())
    change, place = m * (_entropy(c) + c * lg(max(k - 1, 1))), .5 * (lg(size).sum() - lg(n))
    return dict(steps=m, T=T, W=W, T_given_past=TP, W_given_past=WP, differentiation=D, integration=D - G, changes=round(c * m), price_changes=change, price_place=place, decomposability=(D - (D - G)) / (change + place))


if __name__ == '__main__':
    g = np.random.default_rng(3); name = np.repeat([0, 1, 0, 1, 0], 24); pulse = np.where(name == 1, 140, 70) + g.normal(0, 6, len(name)); walk = 100 + np.cumsum(g.normal(0, 6, len(name))); high = (walk > np.median(walk)).astype(int)
    show = lambda d: '  '.join(f'{k} {v:.4g}' for k, v in d.items())
    print('A  pulse, rest and run:', show(forces(pulse, name))); print('   library, true names:', '%.2f' % decomposability((pulse[:, None] - pulse.mean()) / pulse.std(), name, np.arange(len(name)))[0])
    print('B  random walk, high and low:', show(forces(walk, high))); print('   library, same names: %.2f' % decomposability((walk[:, None] - walk.mean()) / walk.std(), high, np.arange(len(walk)))[0])
    for title, x in (('pulse', pulse), ('walk', walk)): tree = abstract(x[:, None], kind='series'); print(title, '->', tree, '| height', tree.root.height)
    print('pulse, first ten:', pulse[:10].round().astype(int).tolist(), 'and from 25:', pulse[24:30].round().astype(int).tolist())
    three = np.r_[[np.r_[g.normal(0, .3, 60), g.normal(2, .3, 60)] for _ in range(3)]].ravel(); t = np.r_[three, g.normal(12, .3, 200)]; print('two levels:\n', abstract(t[:, None], kind='series'))
