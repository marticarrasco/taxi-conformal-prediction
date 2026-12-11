"""El reloj entrega al calibrador solo eventos previos a la siguiente salida."""
from collections import defaultdict, deque
from heapq import heappush, heappop
from pathlib import Path
from math import inf
import pickle
import hashlib
import numpy as np
import pandas as pd
from sortedcontainers import SortedList
from .conformal import mixture, adaptive, score, interval, quant
from .io import atomic

DAY = 86400_000000


class Window:
    def __init__(self, days, slot=False, half=False):
        self.days = days
        self.slot = slot
        self.half = half
        self.times = deque()
        self.pool = SortedList()
        self.local = defaultdict(SortedList)

    def push(self, end, key, g, slot, e):
        if self.half and key % 2:
            return
        group = slot if self.slot else g
        self.times.append((end, group, e))
        self.pool.add(e)
        self.local[group].add(e)

    def advance(self, t):
        while self.times and self.times[0][0] < t-self.days*DAY:
            _, group, e = self.times.popleft()
            self.pool.remove(e)
            self.local[group].remove(e)


def clock(x, col):
    return x[col].to_numpy(dtype="datetime64[us]").astype(np.int64).tolist()


def online(cal, x, percent, windows, kappas, gammas, extra=None, checkpoint=None,
           interrupt=None):
    """Una fila de correcciones por salida. Instantánea diaria indivisible, sin azar."""
    assert x.t.min() > cal.end.max()
    assert x.equals(x.sort_values(["t", "id"]))
    alpha = (100-percent)/100
    events = cal.sort_values(["end", "id"])
    initial = score(events.l, events.h, events.y)
    static = sorted(initial)
    bank = {str(w): Window(w) for w in windows}
    if extra:
        bank["slot"] = Window(extra[0], slot=True)
        bank["half"] = Window(extra[0], half=True)
    for row in zip(clock(events, "end"), events.id, events.g, events.slot, initial):
        for win in bank.values():
            win.push(*row)
    names = []
    for key in bank:
        if key.isdigit():
            names.extend(["G"+key, "L"+key] + [f"M{key}_{k}" for k in kappas])
        else:
            names.append(key)
    names.extend(f"A{gamma}" for gamma in gammas)
    out = np.empty((len(x), len(names)), dtype=float)
    a = [alpha]*len(gammas)
    pending = []
    start = 0
    if checkpoint:
        path = Path(checkpoint)
        h = hashlib.sha256(repr((names, percent, extra)).encode())
        for frame in [cal, x]:
            h.update(pd.util.hash_pandas_object(frame, index=False).to_numpy().tobytes())
        fingerprint = h.hexdigest()
        if path.exists():
            with path.open("rb") as f:
                saved, start, bank, pending, a, prefix = pickle.load(f)
            if saved != fingerprint:
                raise ValueError("Instantánea incompatible")
            out[:start] = prefix
    times, ends = clock(x, "t"), clock(x, "end")
    ids, groups, slots = x.id.tolist(), x.g.tolist(), x.slot.tolist()
    low, high, y = x.l.to_numpy(), x.h.to_numpy(), x.y.to_numpy()
    for i in range(start, len(x)):
        t = times[i]
        while pending and pending[0][0] < t:
            end, key, j = heappop(pending)
            e = max(low[j]-y[j], y[j]-high[j])
            for win in bank.values():
                win.push(end, key, groups[j], slots[j], e)
            for u, gamma in enumerate(gammas):
                q = out[j, u-len(gammas)]
                missed = int(y[j] < max(0., low[j]-q) or y[j] > high[j]+q)
                a[u] += gamma*(alpha-missed)
        row = []
        for key, win in bank.items():
            win.advance(t)
            pool, local = win.pool, win.local[slots[i] if win.slot else groups[i]]
            if key.isdigit():
                for sample in [pool, local]:
                    k = ((len(sample)+1)*percent+99)//100
                    row.append(sample[k-1] if k <= len(sample) else inf)
                row.extend(mixture(pool, local, kappa, percent) for kappa in kappas)
            else:
                row.append(mixture(pool, local, extra[1], percent))
        row.extend(adaptive(static, value) for value in a)
        out[i] = row
        heappush(pending, (ends[i], ids[i], i))
        if checkpoint and (i+1 == len(x) or times[i+1]//DAY != t//DAY or interrupt == i+1):
            state = (fingerprint, i+1, bank, pending, a, out[:i+1])
            atomic(path, lambda p: p.write_bytes(pickle.dumps(state, protocol=5)))
            if interrupt == i+1:
                raise InterruptedError
    return dict(zip(names, out.T))


def bands(cal, x, percent, **options):
    alpha = (100-percent)/100
    e = score(cal.l, cal.h, cal.y)
    q = quant(sorted(e), alpha)
    r = quant(sorted(abs(cal.med-cal.y)), alpha)
    group = {g: quant(sorted(v), alpha) for g, v in e.groupby(cal.g)}
    l, h, m = x.l.to_numpy(), x.h.to_numpy(), x.med.to_numpy()
    values = {"B1": interval(l, h, 0), "M1": interval(m, m, r),
              "M2": interval(l, h, q), "M3": interval(l, h, x.g.map(group).fillna(inf).to_numpy())}
    for key, correction in online(cal, x, percent, **options).items():
        values[key] = interval(l, h, correction)
    return values
