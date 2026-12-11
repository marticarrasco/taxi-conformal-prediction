"""Métricas sobre las bandas originales. El remuestreo opera sobre sumas diarias."""
import time
from pathlib import Path
import numpy as np
import pandas as pd
from .io import load, save, csv, sha, stamp, atomic
from .metrics import components, metrics
from .evaluate import MAIN, ABLATIONS
from .theory import loss
from .eda import flow
from .fit import LOCK, verify_lock

PAIRS = [("M2", "M1"), ("M6", "M2"), ("M6", "M4"), ("M6", "M5"), ("M7", "M2")]
GROUPS = ["Punta", "Resto laboral", "Fin de semana"]


def resamples(days, length, seed=2026, reps=1000):
    rng = np.random.default_rng([seed, length])
    starts = rng.integers(days, size=(reps, (days+length-1)//length))
    index = (starts[:, :, None]+np.arange(length)) % days
    return index.reshape(reps, -1)[:, :days]


def bootstrap(day, selected, values, idx):
    num = np.bincount(day[selected], weights=values[selected], minlength=idx.shape[1])
    den = np.bincount(day[selected], minlength=idx.shape[1])
    counts = den[idx].sum(1)
    if not np.all(counts > 0):
        raise ValueError("Réplica sin soporte")
    return np.quantile(num[idx].sum(1)/counts, [.025, .975])


def independent(y, l, u, alpha, stats):
    """Otra fórmula para IS y otra prueba de pertenencia, sin multiplicar por cero infinito."""
    gap = np.maximum(l-y, y-u)
    lengths = np.clip(u-l, 0, None)
    a = alpha/2
    checks = [np.count_nonzero(gap <= 0)/len(y), np.sum(lengths)/len(y),
              np.count_nonzero(l > u)/len(y), np.count_nonzero(np.isinf(lengths))/len(y)]
    np.testing.assert_allclose(checks, [stats[k] for k in ("coverage", "width", "empty", "infinite")])
    if (l > u).any():
        assert np.isnan(stats["interval_score"])
    else:
        alternative = np.mean((loss(y-l, a)+loss(y-u, 1-a))/a)
        np.testing.assert_allclose(alternative, stats["interval_score"], rtol=1e-11)


def load_test(p):
    path = f"results/predictions/test{p}.parquet"
    state = load(f"checkpoints/test{p}.json")
    assert state["spec"]["config"] == sha(LOCK) and state["digest"] == sha(path)
    z = pd.read_parquet(path)
    assert z.id.is_unique and z.t.is_monotonic_increasing and z.t.dt.month.isin([5, 6]).all()
    np.testing.assert_allclose(z.y, (z.end-z.t).dt.total_seconds()/60)
    return z


def aggregate(p, z, records):
    alpha = (100-p)/100
    day, dates = pd.factorize(z.t.dt.normalize())
    assert len(dates) == 61
    idx = {length: resamples(len(dates), length) for length in (1, 7)}
    y, group = z.y.to_numpy(), z.g.to_numpy()
    full = np.ones(len(z), bool)
    values = {}
    subsets = {"all": full, "May": z.t.dt.month.to_numpy() == 5,
               "June": z.t.dt.month.to_numpy() == 6, "1-180": (1 <= y) & (y <= 180)}
    for name in MAIN+ABLATIONS:
        key = dict(percent=p, method=name)
        l, u = z[name+"_l"].to_numpy(), z[name+"_u"].to_numpy()
        hit, width, value = components(y, l, u, alpha)
        values[name] = dict(coverage=hit.astype(float), width=width, interval_score=value)
        for label, ix in subsets.items():
            summary = metrics(y[ix], l[ix], u[ix], alpha, group[ix])
            independent(y[ix], l[ix], u[ix], alpha, summary)
            records["summary"].append(dict(**key, period=label, **summary))
        if name in MAIN:
            for field in ["g", "slot", "frequent", "borough_o", "borough_d"]:
                for val, ix in z.groupby(field).indices.items():
                    summary = metrics(y[ix], l[ix], u[ix], alpha) if len(ix) >= 5 else {"n": len(ix)}
                    if field == "g":
                        lo, hi = bootstrap(day, group == val, hit, idx[1])
                        summary.update(lo=lo, hi=hi)
                    records["groups"].append(dict(**key, group=field, category=val, **summary))
            for i, d in enumerate(dates):
                ix = day == i
                records["daily"].append(dict(**key, date=str(d.date()), **metrics(y[ix], l[ix], u[ix], alpha)))
        if name in ("B0", "B1"):
            med = z.histmed.to_numpy() if name == "B0" else z.med.to_numpy()
            records["point"].append(dict(**key, mae=np.mean(abs(y-med)), median_loss=loss(y-med, .5).mean(),
                lower_loss=loss(y-l, alpha/2).mean(), upper_loss=loss(y-u, 1-alpha/2).mean(),
                crossed=int(z.cross.sum()) if name == "B1" else 0, n=len(y)))
    for left, right in PAIRS:
        for metric in values[left]:
            a, b = values[left][metric], values[right][metric]
            finite = np.all(np.isfinite(a)) and np.all(np.isfinite(b))
            for length, draws in idx.items():
                lo, hi = bootstrap(day, full, a-b, draws) if finite else (np.nan, np.nan)
                records["paired"].append(dict(percent=p, pair=left+"-"+right, metric=metric,
                    block=length, estimate=a.mean()-b.mean(), lo=lo, hi=hi, finite=finite))


def fmt(v, digits):
    if np.isposinf(v):
        return r"$\infty$"
    if np.isneginf(v):
        return r"$-\infty$"
    if np.isnan(v):
        return "---"
    return f"{v:.{digits}f}"


def table(name, rows):
    content = "\n".join(" & ".join(row)+r" \\" for row in rows)+"\n"
    atomic(f"paper/tables/{name}.tex", lambda p: p.write_text(content, "utf8"))


def tables(data):
    s = data["summary"]
    main = s[(s.period == "all") & s.method.isin(MAIN)]
    table("real", [[str(r.percent), r.method, fmt(r.coverage, 4), fmt(r.worst, 4),
            fmt(r.width, 2), fmt(r.median, 2), fmt(r.interval_score, 2), fmt(100*r.infinite, 3)]
            for r in main.itertuples()])
    pairs = data["paired"].query("percent == 80")
    rows = []
    for (pair, metric), g in pairs.groupby(["pair", "metric"], sort=False):
        a, b = g.itertuples()
        if a.finite:
            rows.append([pair, dict(width="Anchura", coverage="Cobertura", interval_score="IS")[metric],
                         fmt(a.estimate, 4), f"[{a.lo:.4f}, {a.hi:.4f}]", f"[{b.lo:.4f}, {b.hi:.4f}]"])
    table("pairs", rows)
    sens = s[(s.percent == 80) & (((s.method.isin(["M6"]+ABLATIONS)) & (s.period == "all")) |
             (s.method.isin(["M1", "M2", "M6"]) & (s.period != "all")))]
    labels = {"May": "Mayo", "June": "Junio", "1-180": "1--180 min", "all": "Ambos"}
    table("sens", [[labels[r.period], r.method, str(r.n), fmt(r.coverage, 4),
                    fmt(r.width, 2), fmt(r.interval_score, 2), fmt(r.max_dev, 4)]
                   for r in sens.itertuples()])
    flow(6)


def main():
    start = time.perf_counter()
    verify_lock()
    meta = load("results/runs/evaluation.json")
    records = {k: [] for k in ["summary", "groups", "daily", "paired", "point"]}
    first = load_test(80)
    aggregate(80, first, records)
    ids = first.id
    del first
    second = load_test(90)
    assert ids.equals(second.id)
    aggregate(90, second, records)
    data = {k: pd.DataFrame(v) for k, v in records.items()}
    for name, frame in data.items():
        csv(name, frame)
    tables(data)
    print(data["summary"].query("period == 'all' and percent == 80").to_string(index=False))
    save("results/test.json", stamp("report", start, id="R2026", evaluation=meta, status="verified",
         bootstrap=dict(reps=1000, days=61, lengths=[1, 7]),
         files={n: sha(f"results/{n}.csv") for n in data}))


if __name__ == "__main__":
    main()
