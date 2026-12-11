"""Dos ejemplos analíticos que distinguen composición de grupos y cambio de escala."""
import numpy as np
from scipy.stats import norm
from .plot import panel, finish, blue, orange
from .io import load, save


def draw():
    fig, (a, b) = panel(h=3.0)
    x = np.arange(3)
    a.bar(x-.17, [100, 60, 80], width=.34, label="Óptimo marginal")
    a.bar(x+.17, [80, 80, 80], width=.34, label="Por grupo")
    a.set_xticks(x, ["A", "B", "Total"])
    a.set(ylabel="Cobertura (%)", ylim=(0, 105))
    a.legend(fontsize=8, loc="lower center", bbox_to_anchor=(.5, 1), ncol=2)
    scale = np.linspace(1, 2.5, 200)
    c = lambda s: 100*(2*norm.cdf(norm.ppf(.9)/s)-1)
    b.plot(scale, c(scale))
    b.scatter([1, 2], [c(1), c(2)], color=orange, zorder=3)
    b.axhline(80, ls=":", color="k", lw=1)
    b.annotate("47,8 %", (2, c(2)), xytext=(-10, -20), textcoords="offset points")
    b.set(xlabel="Factor de escala", ylabel="Cobertura fija (%)", ylim=(0, 100),
          title="Cambio de dispersión")
    finish(fig, "riesgo", "insight", "Uniformes de soportes 10 y 50, normal con escala variable")
    manifest = load("results/figure_manifest.json")
    for title, file in [("idea", "summary"), ("pipeline", "appendix")]:
        manifest[title] = dict(source=f"paper/sections/{file}.tex", type="TikZ",
                               command="latexmk -cd -pdf paper/main.tex")
    save("results/figure_manifest.json", manifest)


if __name__ == "__main__":
    draw()
