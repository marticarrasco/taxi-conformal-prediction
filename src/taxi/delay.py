"""Comprobación de la trayectoria de control a partir de bandas ya emitidas."""
import numpy as np
from .report import load_test, table
from .data import before, read
from .models import base
from .fit import verify_lock
from .io import save


def trajectory(s, end, ids, errors, alpha, gamma):
    order = np.lexsort((ids, end))
    arrived = np.searchsorted(end[order], s, side="left")
    pending = np.arange(1, len(s)+1)-arrived
    a = [alpha]
    for j in order:
        a.append(a[-1]+gamma*(alpha-int(errors[j])))
    a = np.array(a)
    peak = int(max(pending))
    assert a.min() >= -gamma*peak-1e-10
    assert a.max() <= 1+gamma*peak+1e-10
    n = len(s)
    r = arrived[-1]
    h = int(sum(errors[order[r:]]))
    correction = (a[0]-a[r])/(gamma*n)+(h-alpha*(n-r))/n
    np.testing.assert_allclose(errors.mean()-alpha, correction, atol=1e-11)
    return a[arrived], dict(peak=peak, outstanding=int(n-r), pending_errors=h,
             state=float(a[r]), final=float(a[-1]), error_rate=float(errors.mean()),
             conservative_bound=float((1+2*gamma*peak)/(gamma*n)))


def check(p):
    cfg = verify_lock()
    gamma = cfg["gamma"]
    z = load_test(p)
    cal = base(before(read(4), "2024-05-01"), p)
    e = np.sort(np.maximum(cal.l-cal.y, cal.y-cal.h))
    errors = ((z.y < z.M7_l) | (z.y > z.M7_u)).to_numpy()
    a, result = trajectory(z.t.to_numpy(), z.end.to_numpy(), z.id.to_numpy(), errors, (100-p)/100, gamma)
    rank = np.ceil((len(e)+1)*(1-a)).astype(int)
    q = np.r_[-np.inf, e, np.inf][np.clip(rank, 0, len(e)+1)]
    np.testing.assert_array_equal(np.maximum(0, z.l-q), z.M7_l)
    np.testing.assert_array_equal(z.h+q, z.M7_u)
    # Contraste directo de la inversión ponderada sobre 101 posiciones equiespaciadas.
    cutoff = np.timedelta64(cfg["window"], "D")
    ends = np.concatenate((cal.end.to_numpy(), z.end.to_numpy()))
    scores = np.concatenate([np.maximum(x.l-x.y, x.y-x.h) for x in (cal, z)])
    groups = np.r_[cal.g, z.g]
    for i in np.linspace(0, len(z)-1, 101).astype(int):
        t = z.t.to_numpy()[i]
        active = (ends < t) & (ends >= t-cutoff)
        local = groups[active] == z.g.iloc[i]
        n, m = int(active.sum()), int(local.sum())
        k = cfg["kappa"]
        weights = k+n*local.astype(np.int64)
        values = scores[active]
        order = np.argsort(values)
        cdf = np.cumsum(weights[order])*100
        value = values[order][np.searchsorted(cdf, p*n*(m+k))]
        assert z.M6_u.iloc[i] == z.h.iloc[i]+value
        assert z.M6_l.iloc[i] == max(0, z.l.iloc[i]-value)
    return result


def main():
    stats = {str(p): check(p) for p in (80, 90)}
    print(stats)
    save("results/delay.json", stats)
    table("delay", [[p, str(s["peak"]), str(s["outstanding"]), str(s["pending_errors"]),
          f'{s["state"]:.4f}', f'{s["error_rate"]:.5f}', f'{s["conservative_bound"]:.5f}']
          for p, s in stats.items()])


if __name__ == "__main__":
    main()
