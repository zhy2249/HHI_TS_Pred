"""Four-sign mathematical reference. No codec, file I/O or training.

Patterns 0..15 use the first sign as the most significant bit.
All Hamming decisions, including tie breaks, use integer arithmetic.
"""
from functools import lru_cache
from itertools import combinations
from math import log2

SPACE = tuple(range(16))
ZERO = (0,)


def parity(x):
    return x.bit_count() & 1


def extend(u, a):
    return tuple(sorted(set(u).union(x ^ a for x in u)))


def orthogonal(*vectors):
    return tuple(x for x in SPACE if not any(parity(x & v) for v in vectors))


def dot_table(rows):
    return tuple(sum(parity(x & a) << i for i, a in enumerate(rows)) for x in SPACE)


def basis(u):
    rows, span = [], ZERO
    for a in u:
        if a not in span:
            rows.append(a)
            span = extend(span, a)
    return tuple(rows)


@lru_cache(None)
def parents(v):
    return sorted({tuple(a for a in v if not parity(a & x)) for x in SPACE} - {v})


@lru_cache(None)
def pairs(u, v):
    """The two children of each U-label, in order of U's canonical basis."""
    a = min(set(v) - set(u))
    z = dot_table(basis(u))
    return tuple(tuple(tuple(x for x in SPACE if z[x] == t and parity(a & x) == bit)
                       for bit in (0, 1)) for t in range(len(u)))


def split(w, u, v, repair=False):
    ds = [sum(w[x] for x in left) - sum(w[x] for x in right)
          for left, right in pairs(u, v)]
    predictors = [int(d < 0) for d in ds]
    penalty = 0
    if repair and sum(predictors) % 2:
        j = min(range(len(ds)), key=lambda i: abs(ds[i]))
        predictors[j] ^= 1
        penalty = abs(ds[j])
    return sum(abs(d) for d in ds) - 2 * penalty, predictors


def check_weights(w):
    if len(w) != 16 or min(w) < 0 or sum(w) == 0:
        raise ValueError("expected 16 nonnegative weights with positive total")


def weights(costs, step=8):
    """Integer piecewise-linear approximation of 2**(-cost/step), floor at 2**-12."""
    if (len(costs) != 16 or not isinstance(step, int) or step <= 0 or
            not all(isinstance(c, int) for c in costs)):
        raise ValueError("expected 16 integer costs and a positive integer step")
    lo = min(costs)
    out = []
    for c in costs:
        q, r = divmod(min(12 * step, int(c) - int(lo)), step)
        out.append((32 - 16 * r // step) << (12 - q))
    return tuple(out)


def make_row(u, v, pred, repair):
    """Return (new linear query, remembered masks, truth table)."""
    a = min(set(v) - set(u))
    if not repair:
        return a, basis(u), tuple(pred)
    # A constant derivative can be absorbed into the query. Find the first
    # such realization directly, without arithmetic over a polynomial ring.
    z = dot_table(basis(u))
    target = [parity(a & s) ^ pred[z[s]] for s in SPACE]
    for t in parents(u):
        label = dot_table(basis(t))
        for b in sorted(set(v) - set(u)):
            table = [-1] * len(t)
            for s in SPACE:
                bit = target[s] ^ parity(b & s)
                if table[label[s]] not in (-1, bit):
                    break
                table[label[s]] = bit
            else:
                return b, basis(t), tuple(table)
    raise AssertionError("even truth table lacks a two-bit realization")


def plan(w, budget=2, prices=(1, 1, 1, 1)):
    """Minimize expected weighted residual ones for four independent queries.

    budget=2 uses the parity theorem. budget=3 allows full prefixes.
    Weights and slot prices are nonnegative integers, fixed during the four steps.
    """
    check_weights(w)
    if (budget not in (2, 3) or len(prices) != 4 or min(prices) < 0 or
            not all(isinstance(x, int) for x in (*w, *prices))):
        raise ValueError("invalid budget or prices")

    @lru_cache(None)
    def best(v):
        if v == ZERO:
            return 0, ()
        opt = None
        for u in parents(v):
            gain, path = best(u)
            corr, _ = split(w, u, v, v == SPACE and budget == 2)
            gain += prices[len(path)] * corr
            if opt is None or gain > opt[0]:
                opt = gain, path + ((u, v),)
        return opt

    gain, path = best(SPACE)
    rows = []
    for u, v in path:
        repair = v == SPACE and budget == 2
        _, pred = split(w, u, v, repair)
        rows.append(make_row(u, v, pred, repair))
    return (sum(prices) * sum(w) - gain) // 2, tuple(rows)


def encode(rows, s):
    word = 0
    for a, mem, pred in rows:
        z = sum(parity(s & b) << i for i, b in enumerate(mem))
        word = 2 * word + (parity(a & s) ^ pred[z])
    return word


@lru_cache(None)
def transitions(rows):
    tables = []
    for i, (a, mem, _) in enumerate(rows[:-1]):
        old = dot_table((a,) + mem)
        new = dot_table(rows[i+1][1])
        step = [-1] * (2 << len(mem))
        for s in SPACE:
            j = old[s]
            if step[j] not in (-1, new[s]):
                raise ValueError("next memory needs a forgotten bit")
            step[j] = new[s]
        tables.append(tuple(step))
    labels = dot_table(tuple(r[0] for r in rows))
    return tables, tuple(labels.index(x) for x in SPACE)


def decode(rows, word):
    tables, inverse = transitions(rows)
    state = output = 0
    for i, (_, _, pred) in enumerate(rows):
        bit = ((word >> (3 - i)) & 1) ^ pred[state]
        output |= bit << i  # write-only until the final inversion
        if i < 3:
            state = tables[i][2 * state + bit]
    return inverse[output]


def anchor(costs):
    """Minimum-cost completion at each prefix with numeric ties, as in TrQuant."""
    def emit(s):
        word = base = 0
        for i in (8, 4, 2, 1):
            best = min(range(base, base + 2*i), key=costs.__getitem__)
            word = 2 * word + int(bool((s ^ best) & i))
            base |= s & i
        return word
    return tuple(map(emit, SPACE))


def dominates(costs, old, new, groups=(15,)):
    """Test every prefix in stable cost order, for every bit-mask group."""
    order = sorted(SPACE, key=costs.__getitem__)
    for g in groups:
        margin = 0
        for s in order:
            margin += (old[s] & g).bit_count() - (new[s] & g).bit_count()
            if margin < 0:
                return False
    return True


def sign_table(costs, step=8, gt1=4):
    """Compile a decoder-shared, guarded 16-entry permutation and its inverse."""
    if not 0 <= gt1 <= 4:
        raise ValueError("gt1 must be 0..4")
    old = anchor(costs)
    _, rows = plan(weights(costs, step))
    new = tuple(encode(rows, s) for s in SPACE)
    low = (1 << (4 - gt1)) - 1
    selected = new if dominates(costs, old, new, (15 ^ low, low)) else old
    return selected, tuple(selected.index(r) for r in SPACE)


def entropy(w):
    total = sum(w)
    return -sum(p * log2(p) for a in w if a and (p := a / total))


def marginal(w, u):
    z = dot_table(basis(u))
    return tuple(sum(w[x] for x in SPACE if z[x] == k) for k in range(len(u)))


def information_loss(w):
    """Minimum extra ideal bits at budget 2. 105 unordered pairs of directions."""
    check_weights(w)
    @lru_cache(None)
    def h(u):
        return entropy(marginal(w, u))
    return min((h(orthogonal(d)) + h(orthogonal(e)) - h(orthogonal(d, e)) - h(SPACE), d, e)
               for d, e in combinations(SPACE[1:], 2))


@lru_cache(None)
def rectangles(d, e):
    """Indices ordered as 00,01,10,11. d toggles A and e toggles B."""
    if not 0 < d < e < 16:
        raise ValueError("directions must satisfy 0 < d < e < 16")
    return tuple((x, x ^ e, x ^ d, x ^ d ^ e) for x in SPACE
                 if x == min(x, x ^ e, x ^ d, x ^ d ^ e))


def rectangle_fit(p, d, e, worst=False):
    """Positive product projection. In worst mode return the UNnormalized cover."""
    q = [0.0]*16
    for i,j,k,l in rectangles(d,e):
        a,b,c,f = p[i],p[j],p[k],p[l]
        if worst:
            lo, hi = c/a, f/b
            if lo > hi:
                a,b,c,f = b,a,f,c
                i,j,k,l = j,i,l,k
                lo, hi = hi, lo
            t = min(hi, max(lo, (f/a)**0.5))
            x,y = max(a, c/t), max(b, f/t)
            q[i],q[j],q[k],q[l] = x, y, t*x, t*y
        else:
            mass = a+b+c+f
            x,y = (a+c)/mass, (b+f)/mass
            q[i],q[j],q[k],q[l] = (a+b)*x, (a+b)*y, (c+f)*x, (c+f)*y
    return q


def project(w, *, worst=False, coordinates=False, tolerance=0.0):
    """Use first lexicographic direction pair within tolerance of the optimum."""
    if len(w) != 16 or min(w) <= 0 or tolerance < 0:
        raise ValueError("positive weights and nonnegative tolerance required")
    total = sum(w)
    p = [x/total for x in w]
    candidates = []
    pool = (1, 2, 4, 8) if coordinates else SPACE[1:]
    for d,e in combinations(pool, 2):
        q = rectangle_fit(p, d, e, worst)
        if worst:
            scale = sum(q)
            score = log2(scale)
            q = [x/scale for x in q]
        else:
            score = sum(x*log2(x/y) for x,y in zip(p,q))
        candidates.append((score, d, e, q))
    limit = min(x[0] for x in candidates) + tolerance
    return next(x for x in candidates if x[0] <= limit)


def finite_distribution(q, d, e, precision=12):
    """Four binary decisions. Dyadic probability for each outcome of the parallel rule."""
    if not 1 <= precision <= 24:
        raise ValueError("invalid probability precision")
    den = 1 << precision

    def split_prob(x, y):
        n = min(den-1, 1 + int((den-1) * x / (x + y)))
        return n/den, 1-n/den

    cells = rectangles(d,e)
    masses = [sum(q[i] for i in cell) for cell in cells]
    # The four minimum representatives of the cosets of span(d,e)
    # form a linear coordinate section, in increasing binary order.
    first = split_prob(sum(masses[:2]), sum(masses[2:]))
    out = [0.0]*16
    for r, (i,j,k,l) in enumerate(cells):
        start = r & 2
        second = split_prob(*masses[start:start+2])
        base = first[r >> 1] * second[r & 1]
        row = split_prob(q[i]+q[j], q[k]+q[l])
        col = split_prob(q[i]+q[k], q[j]+q[l])
        out[i], out[j] = base*row[0]*col[0], base*row[0]*col[1]
        out[k], out[l] = base*row[1]*col[0], base*row[1]*col[1]
    return out
