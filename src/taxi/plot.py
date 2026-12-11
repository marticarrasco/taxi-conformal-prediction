from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .io import atomic, save, load, sha

blue, orange, green, purple = "#11577B", "#BF4B12", "#007969", "#734490"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                     "axes.prop_cycle": plt.cycler(color=[blue, orange, green, purple]),
                     "font.size": 10, "axes.titleweight": "bold", "legend.frameon": False,
                     "pdf.fonttype": 42, "axes.grid": True, "grid.alpha": .18,
                     "axes.axisbelow": True})


def panel(n=2, h=2.9):
    return plt.subplots(1, n, figsize=(7.1, h), layout="constrained")


def finish(fig, name, script, data, level=.8):
    target = Path("paper/figures") / (name + ".pdf")
    atomic(target, lambda p: fig.savefig(p, format="pdf", metadata={"CreationDate": None}))
    atomic("results/runs/" + name + ".png", lambda p: fig.savefig(p, format="png", dpi=210))
    plt.close(fig)
    path = Path("results/figure_manifest.json")
    record = load(path) if path.exists() else {}
    record[name] = dict(command="python -m taxi." + script, source=data,
                        seed=2026, nominal=level, pdf_sha256=sha(target))
    save(path, record)
