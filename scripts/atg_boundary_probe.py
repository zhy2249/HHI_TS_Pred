"""Read two luma planes per clip as arrays. No quantizer, bitstream or codec."""
import argparse
import hashlib
import json
from math import log2
from pathlib import Path

import numpy as np

import atg_sign_theory as ref


def boundary(x):
    return np.concatenate((x[0], x[:, 0])).reshape(8, 2).mean(axis=1)


def signs(prev, curr, y, x, dct):
    p = prev[y:y+8, x:x+8]
    block = curr[y:y+8, x:x+8] - p
    coeff = dct @ block @ dct.T
    # Suppress numerical tie noise before sorting the low-frequency square.
    order = np.argsort(-np.abs(np.round(coeff[:4, :4], 9)).ravel(), kind="stable")[:4]
    pos = [(j // 4, j % 4) for j in order]
    magnitudes = np.abs([coeff[i,j] for i,j in pos])
    if magnitudes[-1] < 2 - 1e-9:
        return None
    actual = sum(int(coeff[i,j] < 0) << (3-k) for k,(i,j) in enumerate(pos))
    for i,j in pos:
        coeff[i,j] = 0
    remain = boundary(dct.T @ coeff @ dct)
    templates = np.array([boundary(m * np.outer(dct[i], dct[j]))
                          for (i,j), m in zip(pos, magnitudes)])
    top = 2*curr[y-1, x:x+8] - curr[y-2, x:x+8] - p[0]
    left = 2*curr[y:y+8, x-1] - curr[y:y+8, x-2] - p[:,0]
    goal = np.concatenate((top, left)).reshape(8, 2).mean(axis=1)
    cost = []
    for s in ref.SPACE:
        sigma = [(-1)**((s >> i) & 1) for i in (3, 2, 1, 0)]
        distance = np.abs(goal - remain - sigma @ templates).sum()
        cost.append(int(np.floor(16 * distance + 0.5 + 1e-9)))
    return cost, actual


class OnlineModel:
    """Mix seven energy scales, uniform and two smoothed past error models."""

    def __init__(self):
        self.posterior = np.full(10, 0.1)
        self.count = [[0, 0], [0, 0]]
        self.nats = np.zeros(10)
        self.totals = {}

    def update(self, cost, actual, old, rankword):
        rows = [ref.weights(cost, 16 << k) for k in range(7)] + [[1]*16]
        for j, mapping in enumerate((old, rankword)):
            n0,n1 = self.count[j]
            p1 = (n1 + 0.5) / (n0+n1+1)
            rows.append([(p1**w.bit_count())*((1-p1)**(4-w.bit_count())) for w in mapping])
        matrix = np.array(rows, dtype=float)
        matrix /= matrix.sum(axis=1, keepdims=True)
        p = (self.posterior @ matrix).tolist()
        # Quantize the joint reference once, before the discrete decisions.
        masses = [1 + int(100000007*x) for x in p]
        k,d,e,q = ref.project(masses, tolerance=1e-12)
        cap,h,g,r = ref.project(masses, worst=True, tolerance=1e-12)
        axis,_,_,qa = ref.project(masses, coordinates=True, tolerance=1e-12)
        q12 = ref.finite_distribution(q,d,e)
        r12 = ref.finite_distribution(r,h,g)
        values = dict(joint=-log2(p[actual]), rounded=-log2(masses[actual]/sum(masses)),
                      axis=-log2(qa[actual]),
                      kl=-log2(q[actual]), kl12=-log2(q12[actual]),
                      cover=-log2(r[actual]), cover12=-log2(r12[actual]),
                      axis_model_loss=axis, kl_model_loss=k, cover_bound=cap)
        for name,val in values.items():
            self.totals[name] = self.totals.get(name,0) + val
        # Only here may the true sign word influence the next distribution.
        for j, mapping in enumerate((old,rankword)):
            ones = mapping[actual].bit_count()
            self.count[j][0] += 4-ones
            self.count[j][1] += ones
        self.nats -= np.log(matrix[:, actual])
        self.posterior = np.exp(self.nats.min() - self.nats)
        self.posterior /= self.posterior.sum()

    def result(self):
        all_bits = self.nats / np.log(2)
        assert self.totals['joint'] <= min(all_bits) + log2(10) + 1e-8
        return dict(ideal_bits=self.totals, expert_bits=all_bits.tolist())


def measure(cost, actual, model):
    w = ref.weights(cost, 128)
    old = ref.anchor(cost)
    _, rows = ref.plan(w)
    new = tuple(ref.encode(rows, x) for x in ref.SPACE)
    # Same order as the input signs, unlimited state, conditional majority.
    fixed = []
    for s in ref.SPACE:
        bit = 0
        for k in (8,4,2,1):
            start = (s // (2*k)) * (2*k)
            pred = sum(w[start:start+k]) < sum(w[start+k:start+2*k])
            bit += int(bool(s & k) != pred)
        fixed.append(bit)
    protected = ref.dominates(cost, old, new)
    order = sorted(ref.SPACE, key=cost.__getitem__)
    words = sorted(ref.SPACE, key=lambda x:x.bit_count())
    rankword = [words[order.index(s)] for s in ref.SPACE]
    sorter = rankword[actual].bit_count()
    model.update(cost, actual, old, rankword)
    return [old[actual].bit_count(), fixed[actual], new[actual].bit_count(),
            (new if protected else old)[actual].bit_count(), sorter, int(protected),
            int(protected and new != old)]


def run(path):
    n = 416*240
    with path.open("rb") as f:
        first = f.read(n)
        f.seek(3*n//2)
        second = f.read(n)
    prev, curr = (np.frombuffer(raw, np.uint8).astype(float).reshape(240,416)
                  for raw in (first, second))
    seq = np.arange(8)
    dct = .5*np.cos(np.pi*(2*seq+1)*seq[:, None]/16)
    dct[0] = np.sqrt(1/8)
    total = 0
    observations = []
    model = OnlineModel()
    for y in range(8, 233, 16):
        for x in range(8, 409, 16):
            total += 1
            item = signs(prev, curr, y, x, dct)
            if item is not None:
                observations.append(measure(*item, model))
    names = ["min_completion", "fixed_majority", "two_bit", "guarded", "sorted",
             "guard_pass", "guard_pass_and_remapped"]
    return dict(sequence=path.stem, luma_sha256=hashlib.sha256(first+second).hexdigest(),
                sampled=total, eligible=len(observations), **model.result(),
                **dict(zip(names, map(int, np.sum(observations, axis=0)))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--videos", type=Path, default=Path.home()/"videos"/"classD")
    args = parser.parse_args()
    files = ("BasketballPass_416x240_50", "BQSquare_416x240_60",
             "BlowingBubbles_416x240_50", "RaceHorses_416x240_30")
    print(json.dumps([run(args.videos / (name + ".yuv")) for name in files], indent=2))
