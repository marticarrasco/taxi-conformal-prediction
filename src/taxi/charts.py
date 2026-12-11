"""Figuras de evaluación basadas solo en tablas agregadas."""
import numpy as np
import pandas as pd
from .plot import panel, finish, plt, blue, green, orange, purple
from .report import GROUPS
from .evaluate import MAIN, ABLATIONS


def compare(s):
    z = s.loc[MAIN]
    fig, axes = plt.subplots(1, 3, figsize=(7.1, 3.6), layout="constrained", sharey=True)
    for i, (a, col, label) in enumerate(zip(axes, ["coverage", "width", "interval_score"],
                                           ["Cobertura (%)", "Anchura (min)", "IS (min)"])):
        for j, r in enumerate(z.itertuples()):
            value = getattr(r, col)
            passed = r.coverage >= .78 and r.max_dev <= .05
            if np.isfinite(value):
                a.scatter(value*100 if i == 0 else value, j, s=43, color=green if passed else orange,
                          marker="o" if passed else "x")
            else:
                a.text(.87, j, "∞", transform=a.get_yaxis_transform(), va="center", fontsize=15)
        a.set(xlabel=label, yticks=range(9), yticklabels=MAIN)
    axes[0].invert_yaxis()
    axes[0].axvline(80, color="k", ls=":", lw=1)
    axes[0].set_xlim(68, 82)
    axes[1].set_xlim(11.9, 15.4)
    axes[2].set_xlim(29, 40)
    finish(fig, "metodos", "charts", "results/summary.csv")


def timeline():
    data = pd.read_csv("results/daily.csv")
    fig, axes = plt.subplots(2, 1, figsize=(7.1, 4.3), layout="constrained", sharex=True)
    for m, style in zip(["M2", "M6", "M7"], ["-", "--", "-."]):
        z = data[(data.percent == 80) & (data.method == m)].sort_values("date")
        for a, col, k in zip(axes, ["coverage", "width"], [100, 1]):
            rolling = (z.n*z[col]).rolling(7).sum()/z.n.rolling(7).sum()
            a.plot(range(61), rolling*k, style, label=m, lw=1.8)
    axes[0].axhline(80, color="k", ls=":", lw=1)
    axes[0].set_ylabel("Cobertura (%)")
    axes[1].set_ylabel("Anchura (min)")
    axes[0].legend(ncol=3, loc="lower right", fontsize=9)
    for ax in axes:
        ax.axvline(31, color="grey", ls=":")
        ax.set_xlim(6, 60)
    axes[1].set_xticks([6, 13, 20, 30, 37, 44, 51, 60],
                       ["7 may", "14", "21", "31", "7 jun", "14", "21", "30"])
    finish(fig, "tiempo", "charts", "results/daily.csv")


def groups():
    g = pd.read_csv("results/groups.csv")
    g = g[(g.percent == 80) & (g.group == "g")]
    fig, (a, b) = panel(h=3.45)
    methods = ["M1", "M2", "M4", "M6", "M7"]
    for i, m in enumerate(methods):
        v = g[g.method == m].sort_values("category")
        y = np.arange(3)+(i-2)*.14
        c = [blue, orange, purple, green, "#333333"][i]
        marker = "os^DX"[i]
        a.hlines(y, 100*v.lo, 100*v.hi, color=c)
        a.scatter(100*v.coverage, y, marker=marker, color=c, s=25)
        b.scatter(v.width, y, marker=marker, color=c, label=m, s=25)
    a.set_yticks(range(3), [f"{name}\n(n = {n})" for name, n in zip(GROUPS, v.n)])
    a.axvline(80, color="k", ls=":")
    a.set_xlabel("Cobertura (%)")
    b.set(yticks=range(3), yticklabels=[], xlabel="Anchura media (min)")
    b.legend(ncol=3, fontsize=8, loc="lower center", bbox_to_anchor=(.5, 1))
    a.invert_yaxis()
    b.invert_yaxis()
    finish(fig, "grupos", "charts", "results/groups.csv")


def sensitivity(s):
    fig, (a, b) = panel(h=3.15)
    for m, pos in zip(["M6"]+ABLATIONS, [(5, 4), (5, 4), (5, -12), (-24, -15), (-22, -13)]):
        r = s.loc[m]
        a.scatter(r.width, 100*r.coverage, s=35)
        a.annotate(m, (r.width, 100*r.coverage), xytext=pos, textcoords="offset points", fontsize=9)
    a.axhline(80, color="k", ls=":")
    a.set(xlabel="Anchura media (min)", ylabel="Cobertura (%)", xlim=(14.31, 14.58), ylim=(79.21, 80.07))
    z = s.loc[["M1", "M2", "M4", "M5", "M6", "M7"]]
    b.barh(z.index, z.below*100, label="Por debajo")
    b.barh(z.index, z.above*100, left=z.below*100, label="Por encima")
    b.invert_yaxis()
    b.set_xlabel("Fallos (% de todos los viajes)")
    b.legend(fontsize=8, ncol=2, loc="lower center", bbox_to_anchor=(.5, 1))
    finish(fig, "variantes", "charts", "results/summary.csv")


def main():
    s = pd.read_csv("results/summary.csv")
    s = s[(s.percent == 80) & (s.period == "all")].set_index("method")
    compare(s)
    timeline()
    groups()
    sensitivity(s)


if __name__ == "__main__":
    main()
