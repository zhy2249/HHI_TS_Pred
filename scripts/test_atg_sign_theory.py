"""Independent finite checks for the ATG sign note. Python 3.10+, standard library."""
from functools import lru_cache
from itertools import combinations, product
from math import exp, log, log2
from random import Random
import unittest

import atg_sign_theory as ref


def grow(space, a):
    return space.union(b ^ a for b in space)


@lru_cache(None)
def subspaces(v, bound):
    found = {frozenset({0})}
    for _ in range(bound):
        found |= {grow(u, a) for u in found for a in v}
    return tuple(found)


@lru_cache(None)
def cells(u):
    labels = {}
    for x in range(16):
        key = tuple((x & b).bit_count() % 2 for b in sorted(u))
        labels.setdefault(key, []).append(x)
    return tuple(labels.values())


def exhaustive(w, b, prices=(1, 1, 1, 1), ideal=False):
    """General (seen, retained) recursion. No last-step reduction or parity rule."""
    @lru_cache(None)
    def local(u, a):
        out = 0
        for group in cells(u):
            one = sum(w[x] for x in group if (x & a).bit_count() % 2)
            total = sum(w[x] for x in group)
            zero = total - one
            if ideal:
                out += sum(z * log2(total / z) for z in (one, zero) if z)
            else:
                out += min(one, zero)
        return out

    @lru_cache(None)
    def cost(v, u):
        i = len(v).bit_length() - 1
        return min(prices[i] * local(u, a) + (
            0 if i == 3 else min(cost(grow(v, a), t)
                                 for t in subspaces(grow(u, a), b)))
                   for a in range(1, 16) if a not in v)
    start = frozenset({0})
    return cost(start, start)


def independent_ones(w):
    # All invertible 4x4 binary bases modulo row permutation.
    err = []
    for a in range(1, 16):
        z = sum(w[s] for s in range(16) if (s & a).bit_count() % 2)
        err.append(min(z, sum(w)-z))
    def full(rows):
        v = frozenset({0})
        for a in rows:
            v = grow(v, a)
        return len(v) == 16
    return min(sum(err[a-1] for a in rows) for rows in combinations(range(1, 16), 4) if full(rows))


def assigned_cost(w, words, prices):
    return sum(w[s] * sum(c for i, c in enumerate(prices) if words[s] & (8 >> i))
               for s in range(16))


def witness():
    # 4 independent biased errors, a nonlinear shear, then a dense sign basis.
    def to_errors(s):
        u = 0
        for a in (3, 6, 12, 8):
            u = 2 * u + ((s & a).bit_count() & 1)
        return u ^ (3 if u & 12 == 12 else 0)
    return [3 ** (4-to_errors(x).bit_count()) for x in range(16)]


class SignTests(unittest.TestCase):
    def test_truth_tables(self):
        # All functions of at most 2 linear labels plus any absorbed affine term.
        possible = set()
        for a, b in combinations(range(1, 8), 2):
            for c in range(8):
                for f in range(16):
                    mask = 0
                    for x in range(8):
                        z = (2*((a & x).bit_count() & 1) + ((b & x).bit_count() & 1))
                        bit = ((f >> z) ^ (c & x).bit_count()) & 1
                        mask |= bit << x
                    possible.add(mask)
        self.assertEqual(possible, {m for m in range(256) if m.bit_count() % 2 == 0})
        u = tuple(range(8))
        for m in range(256):
            w = [0]*16
            for j in range(8):
                w[j+8*((m >> j) & 1)] = j + 1
            corr, t = ref.split(w, u, ref.SPACE, True)
            self.assertEqual((sum(w)-corr)//2, m.bit_count() % 2)
            a, mem, tab = ref.make_row(u, ref.SPACE, t, True)
            for x in range(16):
                self.assertEqual(ref.parity(x & a) ^ tab[ref.dot_table(mem)[x]],
                                 (x >> 3) ^ t[x % 8])

    def test_reductions(self):
        rng = Random(20261214)
        for w in [witness(), [1]*16, [1]+[0]*15, list(range(1,17))] + [
                [rng.randrange(1, 100) for _ in range(16)] for _ in range(8)]:
            for prices in [(1,1,1,1), (5,3,2,1)]:
                for budget in (2, 3):
                    cost, rows = ref.plan(w, budget, prices)
                    self.assertEqual(cost, exhaustive(w, budget, prices))
                    words = [ref.encode(rows, x) for x in range(16)]
                    self.assertEqual(sorted(words), list(range(16)))
                    self.assertEqual([ref.decode(rows, x) for x in words], list(range(16)))
                    self.assertEqual(assigned_cost(w, words, prices), cost)
                    self.assertLessEqual(max(len(r[1]) for r in rows), budget)
            loss, _, _ = ref.information_loss(w)
            self.assertAlmostEqual(exhaustive(w, 2, ideal=True)/sum(w) - ref.entropy(w), loss)
            self.assertEqual(exhaustive(w, 1), independent_ones(w))

    def test_nonlinearity(self):
        w = witness()
        self.assertEqual(sum(w), 256)
        self.assertEqual(independent_ones(w), 272)
        self.assertEqual(ref.plan(w)[0], 256)
        self.assertAlmostEqual(ref.information_loss(w)[0], 0)
        self.assertEqual(assigned_cost(w, ref.anchor([-x for x in w]), (1,)*4), 266)

    def test_strict_gaps(self):
        w = [6,4,8,1,5,6,5,6,7,8,6,4,2,5,3,5]
        self.assertEqual(ref.plan(w, 2)[0], 136)
        self.assertEqual(ref.plan(w, 3)[0], 135)
        self.assertEqual(sum(x*y for x,y in zip(sorted(w,reverse=True),
                             sorted(i.bit_count() for i in range(16)))), 134)
        self.assertEqual(ref.project(w)[1:3], (8,15))
        self.assertEqual(ref.project(w,worst=True)[1:3], (11,15))

    def test_cover_and_projection(self):
        rng = Random(2026)
        for w in [witness(), [1]*16, [10**7]+[1]*15] + [
                    [rng.randint(1,500) for _ in range(16)] for _ in range(12)]:
            p = [x/sum(w) for x in w]
            self.assertAlmostEqual(ref.project(w)[0], ref.information_loss(w)[0])
            for worst in (False,True):
                score,d,e,q = ref.project(w,worst=worst)
                self.assertAlmostEqual(sum(q), 1)
                self.assertLessEqual(score, 1+1e-12)
                if worst:
                    self.assertAlmostEqual(score,max(log2(x/y) for x,y in zip(p,q)))
                grid = ref.finite_distribution(q,d,e)
                self.assertEqual(sum(grid),1)
                for x,y in zip(q,grid):
                    self.assertGreaterEqual(y+1e-14,x*(1-1/4096)**4)
                for i,j,k,l in ref.rectangles(d,e):
                    for dist in (q, grid):
                        self.assertAlmostEqual(dist[i]*dist[l],dist[j]*dist[k])
            for d,e in combinations(range(1,16),2):
                cover = ref.rectangle_fit(p,d,e,True)
                for x,y in zip(p,cover):
                    self.assertGreaterEqual(y+1e-14,x)
                for i,j,k,l in ref.rectangles(d,e):
                    mass = cover[i]+cover[j]+cover[k]+cover[l]
                    # Independent search on a log grid for the row ratio.
                    for power in range(-40,41):
                        t = 2**(power/4)
                        trial = (1+t)*(max(p[i],p[k]/t)+max(p[j],p[l]/t))
                        self.assertLessEqual(mass,trial+1e-13)

    def test_guard(self):
        rng = Random(99)
        for _ in range(32):
            costs = [rng.randint(0, 90) for _ in range(16)]
            for gt1 in range(5):
                table, inv = ref.sign_table(costs, gt1=gt1)
                self.assertEqual(tuple(inv[w] for w in table), ref.SPACE)
                old = ref.anchor(costs)
                low = (1 << (4-gt1)) - 1
                for k in range(1,17):
                    prefix = sorted(ref.SPACE, key=costs.__getitem__)[:k]
                    for mask in (low, 15 ^ low):
                        self.assertLessEqual(sum((table[s] & mask).bit_count() for s in prefix),
                                             sum((old[s] & mask).bit_count() for s in prefix))

    def test_small_signal_limit(self):
        f = [(x**3 % 23) - 10 for x in range(16)]
        coeff = [sum((-1)**((x & a).bit_count()) * f[x] for x in range(16))/16
                 for a in range(16)]
        missed = min(sum(c*c for a,c in enumerate(coeff)
                         if (a & d).bit_count()%2 and (a & e).bit_count()%2)
                     for d,e in combinations(range(1,16), 2))
        self.assertGreater(missed, 0)
        t = 1e-4
        val = ref.information_loss([exp(t*x) for x in f])[0]
        self.assertAlmostEqual(val * 2*log(2)/t**2 / missed, 1, delta=.002)

    def test_cut_ranks(self):
        # All 2^6 strictly causal linear maps with one output per step.
        for rows in product(range(1), range(2), range(4), range(8)):
            for k in (1,2,3):
                points = [(x, ref.dot_table(rows)[x]) for x in range(16)]
                m = (1 << k) - 1
                left = {(x & m,y & m) for x,y in points}
                right = {(x >> k,y >> k) for x,y in points}
                outputs = {ref.dot_table(rows[k:])[x] for x in range(1 << k)}
                self.assertEqual(len(left) * len(right), 16*len(outputs))


if __name__ == '__main__':
    unittest.main()
