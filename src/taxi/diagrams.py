"""Esquemas independientes de los registros reales."""
import numpy as np
from .plot import panel, finish, orange, green, blue


def draw():
    fig, (a, b) = panel(h=2.7)
    v = [1, 1, 2, 2, 2, 3, 4, 6, 9]
    a.scatter(np.arange(1, 10), v)
    a.axvline(8, ls="--", color=orange)
    a.scatter([8], [6], color=orange, s=60)
    a.set(xlabel="Rango en calibración", ylabel="Error absoluto (min)", xticks=[1, 3, 5, 8, 9],
          ylim=(0, 10))
    for i, (l, u, c) in enumerate([(8, 14, blue), (10, 12, green), (5, 17, orange)]):
        b.plot([l, u], [i, i], lw=4, color=c, marker="|", ms=12)
    b.scatter([10, 17], [0, 0], color="black", marker="x", zorder=5)
    b.set(xlabel="Duración (min)", yticks=[0, 1, 2], yticklabels=["Base", "q = −2", "q = 3"],
          ylim=(-.6, 2.6))
    finish(fig, "rango", "diagrams", "Ejemplo de nueve residuos y corrección CQR")
    fig, (a, b) = panel(h=2.85)
    for i, (s, t) in enumerate([(0, 16), (4, 10)]):
        a.plot([s, t], [i, i], lw=4)
        a.scatter([s, t], [i, i], color=[blue, orange][i], zorder=4)
    a.axvline(12, ls=":", color="k")
    a.set(yticks=[0, 1], yticklabels=["A", "B"], xlabel="Minutos desde las 08:00",
          ylim=(-.5, 1.6), xticks=[0, 4, 10, 12, 16], title="Consulta a las 08:12")
    pool = np.array([1, 2, 3, 4, 5, 8])
    x = np.arange(10)
    p = (pool[:, None] <= x).mean(axis=0)
    g = (pool[-2:, None] <= x).mean(axis=0)
    for y, label, style in [(p, "Global", "-"), (g, "Grupo", "--"), ((p+g)/2, "Mezcla", "-.")]:
        b.step(x, y, where="post", label=label, ls=style)
    b.axhline(.8, color="k", ls=":", lw=1)
    b.legend(fontsize=8, loc="upper left")
    b.set(xlabel="Puntuación (min)", ylabel="Masa acumulada", xticks=[1, 3, 5, 8])
    finish(fig, "reloj", "diagrams", "Cronología y CDF con kappa=2")


if __name__ == "__main__":
    draw()
