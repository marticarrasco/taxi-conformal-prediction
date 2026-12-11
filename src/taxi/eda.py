from pathlib import Path
import numpy as np
import pandas as pd
from .data import read
from .io import atomic, csv, load
from .plot import panel, finish

MONTH = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio"]


def flow(n):
    rows = []
    for m in range(1, n+1):
        info = load(f"results/data{m}.json")
        d = info["flow"]
        assert d["sample"] == sum(d[k] for k in ("time", "month", "positive", "zones", "dst", "valid"))
        values = [d[k] for k in ("sample", "time", "month", "positive", "zones", "dst",
                                  "valid", "over180", "repeated")]
        rows.append(MONTH[m-1]+" & "+" & ".join(map(str, values))+r" \\")
    atomic("paper/tables/flujo.tex", lambda p: p.write_text("\n".join(rows)+"\n", "utf8"))


def draw():
    x = read(1, 2, 3)
    flow(3)
    train = x[x.t.dt.month < 3]
    counts = train.groupby(["o", "d"]).size().nlargest(10).reset_index(name="n")
    csv("routes", counts)
    z = train.groupby(["dow", "hour"]).y.quantile([.1, .5, .9]).unstack()
    csv("hours", z.reset_index())
    fig, axes = panel(h=2.6)
    for a, v, title in zip(axes, [z[.5], z[.9]-z[.1]], ["Mediana (min)", "Decil 9 − decil 1 (min)"]):
        im = a.imshow(v.unstack(), aspect="auto", vmin=0, cmap="viridis")
        a.set(title=title, xlabel="Hora local", yticks=range(7), yticklabels=list("LMXJVSD"),
              xticks=[0, 6, 12, 18, 23])
        a.grid(False)
        fig.colorbar(im, ax=a, shrink=.8)
    finish(fig, "horas", "eda", "results/hours.csv", None)
    fig, (a, b) = panel()
    for m, g in x.groupby(x.t.dt.month):
        y = np.sort(g.y)
        a.plot(y, np.arange(1, len(y)+1)/len(y), label=MONTH[m-1], ls=["-", "--", ":"][m-1])
    a.set(xlim=(0, 70), ylim=(0, 1), xlabel="Duración (min)", ylabel="Fracción acumulada")
    a.legend(fontsize=9)
    b.barh([f"{r.o} → {r.d}" for r in counts.itertuples()], counts.n)
    b.invert_yaxis()
    b.set(xlabel="Viajes (enero y febrero)")
    finish(fig, "rutas", "eda", "results/data1..3.json, results/routes.csv", None)
    print(x.groupby(x.t.dt.month).y.quantile([.5, .9]), counts.head())


if __name__ == "__main__":
    draw()
