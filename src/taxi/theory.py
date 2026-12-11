"""Ilustraciones de leyes conocidas. Todas las abscisas temporales están en minutos."""
import numpy as np
from scipy.stats import norm
from .plot import panel, finish, orange, blue, green


def loss(r, tau):
    return np.maximum(tau*r, (tau-1)*r)


def q(u):
    return -10*np.log1p(-np.asarray(u))


def width(u):
    return q(u+.8)-q(u)


def draw():
    x = np.linspace(0, 50, 900)
    f = .1*np.exp(-x/10)
    fig, (a, b) = panel()
    for ax, y, label in [(a, f, "Densidad (1/min)"), (b, 1-10*f, "Probabilidad acumulada")]:
        ax.plot(x, y)
        ax.set(xlabel="Duración (min)", ylabel=label, ylim=(0, None))
        for p in [.1, .9]:
            ax.axvline(q(p), color=orange, ls="--")
    a.fill_between(x, 0, f, where=(x >= q(.1)) & (x <= q(.9)), alpha=.23)
    b.scatter(q([.1, .9]), [.1, .9], color=orange, zorder=3)
    b.set_yticks([0, .1, .5, .9, 1])
    finish(fig, "ley", "theory", "Exp(0.1)")
    fig, (a, b) = panel()
    a.plot(x, f)
    for u, y, c, name in [(0, -.01, green, "Mínimo"), (.1, -.024, orange, "Central")]:
        a.plot([q(u), q(u+.8)], [y]*2, color=c, lw=4, marker="|",
               label=f"{name} · {width(u):.2f} min")
    a.legend(fontsize=9)
    a.set(xlabel="Duración (min)", ylabel="Densidad (1/min)", yticks=[0, .05, .1])
    u = np.linspace(0, .199, 300)
    b.plot(u, width(u))
    b.scatter([0, .1], width(np.array([0, .1])), color=[green, orange], zorder=3)
    b.set(xlabel="Masa a la izquierda", ylabel="Anchura (min)", ylim=(0, None))
    finish(fig, "exp", "theory", "Exp(0.1)")
    fig, (a, b) = panel()
    x = np.linspace(0, 20, 2001)
    y = (norm.pdf(x, 5)+norm.pdf(x, 15))/2
    a.plot(x, y)
    a.fill_between(x, 0, y, where=y >= norm.pdf(norm.ppf(.9))/2, color=green, alpha=.5)
    a.plot([5+norm.ppf(.2), 15+norm.ppf(.8)], [-.014]*2, lw=4, color=orange)
    a.set(xlabel="Duración (min)", ylabel="Densidad (1/min)", yticks=[0, .1, .2])
    r = np.linspace(-5, 5, 201)
    for tau, style in zip([.1, .5, .9], ["-", "--", "-."]):
        b.plot(r, loss(r, tau), style, label=f"τ = {tau}")
    b.legend(fontsize=9, loc="upper center")
    b.set(xlabel="Error observado − predicho (min)", ylabel="Pérdida (min)")
    finish(fig, "modos", "theory", "0.5 N(5,1) + 0.5 N(15,1), pérdida cuantílica")


if __name__ == "__main__":
    draw()
