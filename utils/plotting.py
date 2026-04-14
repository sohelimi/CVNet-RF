"""
Publication-quality visualisations for CVNet-RF results.

All functions return a ``matplotlib.figure.Figure`` and optionally save it.
Calling code (evaluate.py, notebooks) can pass ``save_path`` to write the
figure to disk without needing to manage matplotlib state.

Style notes
-----------
• Uses the ``seaborn-v0_8-paper`` (or ``seaborn-paper``) style for clean
  white background suitable for conference/paper submission.
• Colour palette is colour-blind friendly (Wong 2011).
• All figures are saved at 300 DPI by default.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib
matplotlib.use("Agg")  # non-interactive backend — safe in scripts and notebooks

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import seaborn as sns

# ---------------------------------------------------------------------------
# Global style
# ---------------------------------------------------------------------------

_WONG_COLORS = [
    "#0072B2",  # blue
    "#E69F00",  # orange
    "#009E73",  # green
    "#CC79A7",  # pink
    "#56B4E9",  # sky blue
    "#D55E00",  # vermilion
    "#F0E442",  # yellow
    "#000000",  # black
]

try:
    plt.style.use("seaborn-v0_8-paper")
except OSError:
    try:
        plt.style.use("seaborn-paper")
    except OSError:
        pass  # fall back to matplotlib defaults


def _set_style() -> None:
    """Apply consistent rcParams across all plots."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.labelsize": 12,
            "legend.fontsize": 10,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "figure.dpi": 100,
            "savefig.dpi": 300,
            "figure.constrained_layout.use": True,
        }
    )


_set_style()


def _save(fig: plt.Figure, save_path: Optional[Path | str]) -> None:
    if save_path is not None:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight")
        print(f"  Saved: {save_path}")


# ---------------------------------------------------------------------------
# Accuracy vs. SNR
# ---------------------------------------------------------------------------


def plot_accuracy_vs_snr(
    model_snr_accs: Dict[str, Dict[int, float]],
    *,
    title: str = "Accuracy vs. SNR",
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (8, 5),
) -> plt.Figure:
    """
    Plot classification accuracy as a function of SNR for one or more models.

    Parameters
    ----------
    model_snr_accs : dict
        Keys are model names; values are {snr_db: accuracy} dicts.
    title : str
        Figure title.
    save_path : path-like, optional
        If given, the figure is saved here.
    figsize : (w, h) in inches.

    Returns
    -------
    fig : matplotlib Figure
    """
    fig, ax = plt.subplots(figsize=figsize)

    for i, (model_name, snr_acc) in enumerate(model_snr_accs.items()):
        snrs = sorted(snr_acc.keys())
        accs = [snr_acc[s] for s in snrs]
        color = _WONG_COLORS[i % len(_WONG_COLORS)]
        ax.plot(
            snrs, accs,
            marker="o", markersize=5, linewidth=2,
            label=model_name, color=color,
        )

    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("Classification Accuracy")
    ax.set_title(title)
    ax.set_ylim(0, 1.05)
    ax.set_xticks(range(-20, 32, 4))
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0, decimals=0))
    ax.axhline(1.0 / 24, color="gray", linestyle="--", linewidth=1, label="Chance (4.2%)")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.4)

    _save(fig, save_path)
    return fig


# ---------------------------------------------------------------------------
# Confusion matrix
# ---------------------------------------------------------------------------


def plot_confusion_matrix(
    cm: np.ndarray,
    class_names: Sequence[str],
    *,
    title: str = "Confusion Matrix",
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (14, 12),
    normalise: bool = True,
    cmap: str = "Blues",
) -> plt.Figure:
    """
    Plot a (optionally row-normalised) confusion matrix as a heatmap.

    Parameters
    ----------
    cm : ndarray [C, C]   — raw confusion counts.
    class_names : sequence of C strings.
    normalise : bool      — if True, divide each row by its sum.
    """
    if normalise:
        row_sums = cm.sum(axis=1, keepdims=True).clip(min=1)
        cm_plot = cm.astype(float) / row_sums
        fmt = ".2f"
        vmax = 1.0
    else:
        cm_plot = cm.astype(float)
        fmt = "d"
        vmax = None

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(
        cm_plot,
        ax=ax,
        annot=True,
        fmt=fmt,
        cmap=cmap,
        xticklabels=class_names,
        yticklabels=class_names,
        vmin=0,
        vmax=vmax,
        linewidths=0.4,
        linecolor="lightgray",
        annot_kws={"size": 7},
    )
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("True label")
    ax.set_title(title)
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", fontsize=8)
    plt.setp(ax.get_yticklabels(), rotation=0, fontsize=8)

    _save(fig, save_path)
    return fig


# ---------------------------------------------------------------------------
# Per-class F1 table / bar chart
# ---------------------------------------------------------------------------


def plot_f1_table(
    f1_dict: Dict[str, float],
    *,
    title: str = "Per-class F1 Score",
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (10, 6),
    color: str = _WONG_COLORS[0],
) -> plt.Figure:
    """
    Horizontal bar chart of per-class F1 scores, sorted by score.
    """
    names = list(f1_dict.keys())
    scores = [f1_dict[n] for n in names]
    order = np.argsort(scores)

    fig, ax = plt.subplots(figsize=figsize)
    y_pos = np.arange(len(names))
    ax.barh(y_pos, [scores[i] for i in order], color=color, alpha=0.85)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([names[i] for i in order], fontsize=9)
    ax.set_xlabel("F1 Score")
    ax.set_xlim(0, 1.05)
    ax.set_title(title)
    ax.axvline(1.0, color="gray", linestyle="--", linewidth=0.8)

    # Annotate values
    for j, i in enumerate(order):
        ax.text(scores[i] + 0.01, j, f"{scores[i]:.3f}", va="center", fontsize=8)

    ax.grid(axis="x", alpha=0.3)
    _save(fig, save_path)
    return fig


# ---------------------------------------------------------------------------
# Training history curves
# ---------------------------------------------------------------------------


def plot_training_history(
    history: List[Dict],
    *,
    model_name: str = "model",
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (12, 4),
) -> plt.Figure:
    """
    Plot training and validation loss + accuracy over epochs.

    Parameters
    ----------
    history : list of dicts from training/train.py (one dict per epoch).
    """
    epochs = [h["epoch"] for h in history]
    train_loss = [h.get("train_loss", float("nan")) for h in history]
    val_loss = [h.get("val_loss", float("nan")) for h in history]
    train_acc = [h.get("train_acc", float("nan")) for h in history]
    val_acc = [h.get("val_acc", float("nan")) for h in history]

    fig, axes = plt.subplots(1, 2, figsize=figsize)

    # Loss
    ax = axes[0]
    ax.plot(epochs, train_loss, label="Train", color=_WONG_COLORS[0])
    ax.plot(epochs, val_loss, label="Val", color=_WONG_COLORS[1], linestyle="--")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Cross-entropy loss")
    ax.set_title(f"{model_name} — Loss")
    ax.legend()
    ax.grid(True, alpha=0.4)

    # Accuracy
    ax = axes[1]
    ax.plot(epochs, train_acc, label="Train", color=_WONG_COLORS[0])
    ax.plot(epochs, val_acc, label="Val", color=_WONG_COLORS[1], linestyle="--")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Accuracy")
    ax.set_title(f"{model_name} — Accuracy")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0))
    ax.legend()
    ax.grid(True, alpha=0.4)

    _save(fig, save_path)
    return fig


# ---------------------------------------------------------------------------
# Parameter efficiency comparison
# ---------------------------------------------------------------------------


def plot_parameter_efficiency(
    model_metrics: Dict[str, Dict],
    *,
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (7, 5),
) -> plt.Figure:
    """
    Bar chart comparing overall accuracy vs parameter count for each model.

    Parameters
    ----------
    model_metrics : dict
        Keys are model names; values have 'n_params' and 'overall_accuracy'.
    """
    names = list(model_metrics.keys())
    params = [model_metrics[n]["n_params"] / 1e6 for n in names]  # in millions
    accs = [model_metrics[n]["overall_accuracy"] * 100 for n in names]  # percent

    fig, ax1 = plt.subplots(figsize=figsize)
    x = np.arange(len(names))
    width = 0.35

    bars1 = ax1.bar(x - width / 2, accs, width, label="Accuracy (%)",
                    color=[_WONG_COLORS[i] for i in range(len(names))], alpha=0.85)
    ax1.set_ylabel("Overall Accuracy (%)")
    ax1.set_ylim(0, max(accs) * 1.25)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names)
    ax1.set_title("Accuracy vs. Parameter Count")

    ax2 = ax1.twinx()
    bars2 = ax2.bar(x + width / 2, params, width, label="Parameters (M)",
                    color=[_WONG_COLORS[i] for i in range(len(names))],
                    alpha=0.4, hatch="//")
    ax2.set_ylabel("Parameters (millions)")
    ax2.set_ylim(0, max(params) * 2.5)

    # Annotate bars
    for bar, acc in zip(bars1, accs):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                 f"{acc:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold")
    for bar, p in zip(bars2, params):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                 f"{p:.2f}M", ha="center", va="bottom", fontsize=10)

    # Efficiency ratio annotation
    if len(names) == 2:
        n0, n1 = names
        ratio = (accs[0] / params[0]) / (accs[1] / params[1])
        ax1.text(0.5, 0.92, f"{n0} is {ratio:.1f}× more parameter-efficient",
                 transform=ax1.transAxes, ha="center", fontsize=9,
                 color="dimgray", style="italic")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=9)
    ax1.grid(axis="y", alpha=0.3)

    _save(fig, save_path)
    return fig


# ---------------------------------------------------------------------------
# Portfolio summary — 4-panel interview figure
# ---------------------------------------------------------------------------


def plot_portfolio_summary(
    model_snr_accs: Dict[str, Dict[int, float]],
    model_metrics: Dict[str, Dict],
    history_dict: Dict[str, List[Dict]],
    cm_complex: np.ndarray,
    cm_real: np.ndarray,
    class_names: Sequence[str],
    *,
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (16, 10),
) -> plt.Figure:
    """
    Publication-quality 4-panel summary figure:
      [A] Accuracy vs SNR (both models + chance baseline)
      [B] Training convergence (val accuracy over epochs)
      [C] Confusion matrix at high SNR (+18 dB), ComplexCNN
      [D] Parameter efficiency bar chart

    Intended for portfolio/interview presentation.
    """
    fig = plt.figure(figsize=(figsize[0], figsize[1] + 1.2), constrained_layout=False)
    gs = fig.add_gridspec(2, 3, hspace=0.45, wspace=0.35, top=0.82, bottom=0.08, left=0.07, right=0.97)
    ax_snr  = fig.add_subplot(gs[0, :2])   # top-left wide
    ax_conv = fig.add_subplot(gs[1, :2])   # bottom-left wide
    ax_cm   = fig.add_subplot(gs[0, 2])    # top-right
    ax_eff  = fig.add_subplot(gs[1, 2])    # bottom-right

    # ---- Panel A: Accuracy vs SNR ----------------------------------------
    for i, (name, snr_acc) in enumerate(model_snr_accs.items()):
        snrs = sorted(snr_acc.keys())
        accs = [snr_acc[s] for s in snrs]
        ax_snr.plot(snrs, accs, marker="o", markersize=4, linewidth=2,
                    label=name, color=_WONG_COLORS[i])
    ax_snr.axhline(1.0 / 24, color="gray", linestyle="--", linewidth=1, label="Chance (4.2%)")
    ax_snr.set_xlabel("SNR (dB)")
    ax_snr.set_ylabel("Classification Accuracy")
    ax_snr.set_title("(A)  Accuracy vs. SNR")
    ax_snr.set_ylim(0, 1.05)
    ax_snr.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0, decimals=0))
    ax_snr.set_xticks(range(-20, 32, 4))
    ax_snr.legend(loc="upper left")
    ax_snr.grid(True, alpha=0.3)

    # ---- Panel B: Training convergence ------------------------------------
    for i, (name, history) in enumerate(history_dict.items()):
        if not history:
            continue
        epochs = [h["epoch"] for h in history]
        val_acc = [h.get("val_acc", float("nan")) for h in history]
        ax_conv.plot(epochs, val_acc, marker=".", markersize=3, linewidth=2,
                     label=f"{name} val acc", color=_WONG_COLORS[i])
    ax_conv.axhline(1.0 / 24, color="gray", linestyle="--", linewidth=1)
    ax_conv.set_xlabel("Epoch")
    ax_conv.set_ylabel("Validation Accuracy")
    ax_conv.set_title("(B)  Training Convergence")
    ax_conv.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0, decimals=0))
    ax_conv.legend(loc="upper left")
    ax_conv.grid(True, alpha=0.3)

    # ---- Panel C: Confusion matrix (ComplexCNN @ +18 dB) -----------------
    row_sums = cm_complex.sum(axis=1, keepdims=True).clip(min=1)
    cm_norm = cm_complex.astype(float) / row_sums
    sns.heatmap(cm_norm, ax=ax_cm, cmap="Blues", vmin=0, vmax=1,
                xticklabels=class_names, yticklabels=class_names,
                linewidths=0.3, linecolor="lightgray",
                cbar=True, annot=False)
    ax_cm.set_title("(C)  ComplexCNN @ +18 dB")
    ax_cm.set_xlabel("Predicted")
    ax_cm.set_ylabel("True")
    plt.setp(ax_cm.get_xticklabels(), rotation=45, ha="right", fontsize=6)
    plt.setp(ax_cm.get_yticklabels(), rotation=0, fontsize=6)

    # ---- Panel D: Parameter efficiency ------------------------------------
    names = list(model_metrics.keys())
    params_m = [model_metrics[n]["n_params"] / 1e6 for n in names]
    accs_pct = [model_metrics[n]["overall_accuracy"] * 100 for n in names]
    x = np.arange(len(names))
    width = 0.35
    b1 = ax_eff.bar(x - width / 2, accs_pct, width,
                    color=[_WONG_COLORS[i] for i in range(len(names))], alpha=0.85, label="Accuracy (%)")
    ax_eff2 = ax_eff.twinx()
    b2 = ax_eff2.bar(x + width / 2, params_m, width,
                     color=[_WONG_COLORS[i] for i in range(len(names))], alpha=0.4,
                     hatch="//", label="Params (M)")
    for bar, v in zip(b1, accs_pct):
        ax_eff.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                    f"{v:.1f}%", ha="center", va="bottom", fontsize=8, fontweight="bold")
    for bar, v in zip(b2, params_m):
        ax_eff2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.005,
                     f"{v:.2f}M", ha="center", va="bottom", fontsize=8)
    ax_eff.set_xticks(x)
    ax_eff.set_xticklabels(names, fontsize=9)
    ax_eff.set_ylabel("Accuracy (%)")
    ax_eff2.set_ylabel("Parameters (M)")
    ax_eff.set_title("(D)  Parameter Efficiency")
    ax_eff.set_ylim(0, max(accs_pct) * 1.35)
    ax_eff2.set_ylim(0, max(params_m) * 2.5)
    ax_eff.grid(axis="y", alpha=0.3)

    fig.suptitle("CVNet-RF: Complex-Valued vs. Real-Valued CNN on RadioML 2018.01A",
                 fontsize=14, fontweight="bold", y=0.95)

    _save(fig, save_path)
    return fig


# ---------------------------------------------------------------------------
# Combined SNR comparison  (for notebooks)
# ---------------------------------------------------------------------------


def plot_snr_comparison_grid(
    results_dict: Dict[str, Dict],
    snr_bins: Optional[List[int]] = None,
    *,
    save_path: Optional[Path | str] = None,
    figsize: Tuple[float, float] = (14, 5),
) -> plt.Figure:
    """
    Three-panel figure: accuracy vs SNR + confusion matrices at two SNR points.

    Parameters
    ----------
    results_dict : dict
        Keys are model names; values are the dicts returned by ``evaluate_full``.
    snr_bins : list of SNR breakpoints for the x-axis labels.
    """
    from training.evaluate import accuracy_vs_snr, confusion_matrix_at_snr

    if snr_bins is None:
        snr_bins = list(range(-20, 32, 4))

    fig, axes = plt.subplots(1, 3, figsize=figsize)

    # Panel 1: accuracy vs SNR
    ax = axes[0]
    for i, (name, res) in enumerate(results_dict.items()):
        snr_acc = accuracy_vs_snr(res)
        snrs = sorted(snr_acc.keys())
        ax.plot(snrs, [snr_acc[s] for s in snrs], marker="o", markersize=4,
                label=name, color=_WONG_COLORS[i])
    ax.axhline(1.0 / 24, color="gray", ls="--", lw=1, label="Chance")
    ax.set_xlabel("SNR (dB)")
    ax.set_ylabel("Accuracy")
    ax.set_title("Accuracy vs. SNR")
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0))
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.4)

    # Panels 2 & 3: confusion matrices at −4 dB and +18 dB for first model
    first_name, first_res = next(iter(results_dict.items()))
    for ax, snr_target, snr_label in zip(axes[1:], [-4, 18], ["−4 dB", "+18 dB"]):
        cm = confusion_matrix_at_snr(first_res, snr_target)
        row_sums = cm.sum(axis=1, keepdims=True).clip(min=1)
        cm_norm = cm.astype(float) / row_sums
        from utils.dataset import MODULATION_CLASSES
        sns.heatmap(
            cm_norm, ax=ax, cmap="Blues", vmin=0, vmax=1,
            xticklabels=False, yticklabels=False,
            linewidths=0, cbar=False,
        )
        ax.set_title(f"{first_name} @ {snr_label}")
        ax.set_xlabel("Predicted")
        ax.set_ylabel("True")

    _save(fig, save_path)
    return fig
