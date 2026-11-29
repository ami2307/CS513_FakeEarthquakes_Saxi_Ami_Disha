"""One chart style for the notebooks and slides: large text readable on a projector,
and the same colours as the presentation deck.

    from plot_style import apply, CLASS_COLORS, C
    apply()
"""
import matplotlib as mpl

C = {
    "ink": "#15181D",
    "muted": "#565B63",
    "grid": "#E2DED5",
    "blue": "#2F5F8F",      # earthquakes / "from class"
    "orange": "#C2501E",    # blasts / "beyond class" / highlights
    "amber": "#D9962B",
    "purple": "#6B4C9A",
    "light_blue": "#9DB7D1",
}
CLASS_COLORS = {
    "earthquake": C["blue"],
    "quarry blast": C["orange"],
    "explosion": C["amber"],
    "mining explosion": C["purple"],
}
# Two-colour sequential map for confusion matrices (paper -> blue)
CMAP = mpl.colors.LinearSegmentedColormap.from_list("deck", ["#FFFFFF", "#C9D7E6", C["blue"]])


def apply():
    mpl.rcParams.update({
        "font.size": 18,
        "axes.titlesize": 20,
        "axes.titleweight": "bold",
        "axes.labelsize": 18,
        "xtick.labelsize": 16,
        "ytick.labelsize": 16,
        "legend.fontsize": 16,
        "legend.frameon": False,
        "axes.edgecolor": C["muted"],
        "axes.labelcolor": C["ink"],
        "text.color": C["ink"],
        "xtick.color": C["ink"],
        "ytick.color": C["ink"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": C["grid"],
        "grid.linewidth": 1,
        "axes.axisbelow": True,
        "axes.prop_cycle": mpl.cycler(color=[C["blue"], C["orange"], C["amber"], C["purple"], C["muted"]]),
        "lines.linewidth": 3,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
    })
