"""Experimento sintético con calibración independiente y evaluación apareada."""
import math
import time
import numpy as np
import pandas as pd
from scipy.stats import norm
from scipy.optimize import brentq, minimize_scalar
from .conformal import quant, adaptive, score
from .io import csv, save, stamp, atomic, sha
from .plot import panel, finish, orange

SCENARIOS = ["Normal", "Exponencial", "Lognormal", "Dos escalas", "Bimodal", "Salto", "Gradual"]
N = 1000
REPS = 12
Z = norm.ppf(.9)
R = brentq(lambda r: (norm.cdf((r-6)/2)+norm.cdf((r+6)/2))/2-.9, 0, 20)


def logq(u):
    return 12*np.exp(.7*norm.ppf(u))


U = minimize_scalar(lambda u: logq(u+.8)-logq(u), bounds=(0, .1999999), method="bounded").x


def data(s, rng):
    n = 3*N
    g = rng.integers(0, 2, n)
    if s == 1:
        y = rng.exponential(10, n)
        return y, g, -10*np.log([.9, .1]), [0., 10*np.log(5)]
    if s == 2:
        return 12*rng.lognormal(0, .7, n), g, logq([.1, .9]), logq([U, U+.8])
    if s == 4:
        y = rng.normal(20+6*rng.choice([-1, 1], n), 2)
        return y, g, [20-R, 20+R], None
    scale = np.full(n, 2.)
    if s == 3:
        scale += g*4.
    if s == 5:
        scale[-N//2:] *= 2
    if s == 6:
        scale[-N:] *= np.linspace(1., 2., N)
    y = rng.normal(20, scale)
    limits = [20-Z*scale[-N:], 20+Z*scale[-N:]]
    return y, g, limits, limits


def aci(l, u, y, scores, delay):
    a = .2
    errors, corrections = [], []
    for j in range(len(y)):
        if j > delay:
            a += .005*(.2-errors[j-delay-1])
        q = adaptive(scores, a)
        corrections.append(q)
        errors.append(int(y[j] < l[j]-q or y[j] > u[j]+q))
    q = np.asarray(corrections)
    return l-q, u+q


def run(seed=2026, reps=REPS):
    rng = np.random.default_rng(seed)
    rows = []
    for s, name in enumerate(SCENARIOS):
        for rep in range(reps):
            y, g, oracle, shortest = data(s, rng)
            estimates = np.array([np.quantile(y[:N][g[:N] == i], [.1, .5, .9])
                                  for i in range(2)])
            l, m, u = estimates[g[N:]].T
            scores = sorted(score(l[:N], u[:N], y[N:2*N]))
            r = quant(sorted(abs(y[N:2*N]-m[:N])), .2)
            q = quant(scores, .2)
            l, m, u, y = [z[-N:] for z in [l, m, u, y]]
            methods = {"Central": oracle, "Simétrico": [m-r, m+r], "CQR": [l-q, u+q],
                       "ACI": aci(l, u, y, scores, 0), "ACI12": aci(l, u, y, scores, 12)}
            if shortest is not None:
                methods["Mínimo"] = shortest
            for method, (a, b) in methods.items():
                hit = (a <= y) & (y <= b)
                w = np.broadcast_to(np.maximum(0, b-a), y.shape)
                rows.append(dict(scenario=name, rep=rep, method=method, coverage=hit.mean(),
                                 width=w.mean(), infinite=np.isinf(w).mean(),
                                 empty=np.mean(np.asarray(a) > b), late=hit[N//2:].mean()))
    return pd.DataFrame(rows)


def main():
    start = time.perf_counter()
    df = run()
    assert df["empty"].max() == 0 and df.coverage.between(0, 1).all()
    csv("synthetic", df)
    means = df.groupby(["scenario", "method"])[["coverage", "width", "late", "infinite"]].mean()
    print(means[means.infinite > 0])
    fig, axes = panel(h=3.25)
    for i, method in enumerate(["Central", "Simétrico", "CQR", "ACI", "ACI12"]):
        z = means.xs(method, level=1).loc[SCENARIOS]
        for ax, col in zip(axes, ["coverage", "width"]):
            ax.scatter(z[col], np.arange(7)+(i-2)*.13, marker="os^x+"[i], label=method, s=24)
    for ax in axes:
        ax.set_yticks(range(7), SCENARIOS if ax == axes[0] else [])
        ax.invert_yaxis()
    axes[0].axvline(.8, color="k", ls=":", lw=1)
    axes[0].set(xlabel="Cobertura", xlim=(.5, 1))
    axes[1].set(xlabel="Anchura media (min)", xlim=(0, None))
    axes[1].legend(fontsize=7, loc="lower center", bbox_to_anchor=(.5, 1), ncol=3)
    finish(fig, "sintesis", "sim", "results/synthetic.csv")
    lines = []
    for s in SCENARIOS:
        lines.append(s+" & "+" & ".join(f"{r.coverage:.3f} / {r.width:.2f}"
                     for r in [means.loc[s, m] for m in ["Central", "Simétrico", "CQR", "ACI", "ACI12"]])+r" \\")
    atomic("paper/tables/sim.tex", lambda p: p.write_text("\n".join(lines).replace("inf", r"$\infty$")+"\n", "utf8"))
    save("results/simulation.json", stamp("sim", start, id="S2026", repetitions=REPS,
         per_split=N, config=dict(alpha=.2, gamma=.005, lag=12), sha256=sha("results/synthetic.csv"),
         status="verified"))
    print(means.loc[["Salto", "Exponencial", "Lognormal"]])


if __name__ == "__main__":
    main()
