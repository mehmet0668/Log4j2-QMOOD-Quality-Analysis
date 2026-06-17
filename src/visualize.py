#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QMOOD Görselleştirme — Apache Log4j2
=====================================
results/ altındaki CSV'lerden trend grafiklerini üretir ve figures/ altına yazar.
Önce src/qmood_analysis.py çalıştırılmalıdır.
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150,
    "font.size": 11,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

L4SHELL = "2.14.1"  # Log4Shell sınır çizgisi (öncesi son sürüm)


def _mark_log4shell(ax, x_values):
    if L4SHELL in list(x_values):
        ax.axvline(L4SHELL, color="#d62728", ls="--", alpha=0.6, lw=1.5)
        ax.text(L4SHELL, ax.get_ylim()[1], " Log4Shell", color="#d62728",
                va="top", ha="left", fontsize=9)


def fig_quality_trends(Q):
    fig, ax = plt.subplots(figsize=(11, 6))
    for col in Q.columns:
        ax.plot(Q.index, Q[col], marker="o", lw=2, label=col)
    ax.axhline(1.0, color="gray", ls=":", alpha=0.6)
    _mark_log4shell(ax, Q.index)
    ax.set_title("Log4j2 — Sürümlere Göre QMOOD Kalite Nitelikleri (normalize, baseline=2.0)")
    ax.set_xlabel("Sürüm"); ax.set_ylabel("Normalize Kalite İndeksi")
    ax.legend(ncol=3, frameon=False)
    plt.xticks(rotation=45); plt.tight_layout()
    fig.savefig(FIG / "qmood_trends.png"); plt.close(fig)


def fig_understandability(Q):
    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(Q.index, Q["Understandability"], marker="o", color="#d62728", lw=2.5)
    ax.fill_between(Q.index, Q["Understandability"], 1.0, color="#d62728", alpha=0.08)
    ax.axhline(1.0, color="gray", ls=":", alpha=0.6)
    _mark_log4shell(ax, Q.index)
    ax.set_title("Understandability — İstikrarlı Düşüş (Mimari Bozulmanın İmzası)")
    ax.set_xlabel("Sürüm"); ax.set_ylabel("Normalize İndeks")
    plt.xticks(rotation=45); plt.tight_layout()
    fig.savefig(FIG / "understandability_trend.png"); plt.close(fig)


def fig_size_coupling(M):
    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    ax1.bar(M.index, M["DSC"], color="#4c78a8", alpha=0.65, label="DSC (sınıf sayısı)")
    ax1.set_xlabel("Sürüm"); ax1.set_ylabel("DSC — Sınıf Sayısı", color="#4c78a8")
    ax1.tick_params(axis="y", labelcolor="#4c78a8")
    ax1.yaxis.set_major_locator(MaxNLocator(6))

    ax2 = ax1.twinx()
    ax2.plot(M.index, M["DCC"], marker="o", color="#e45756", lw=2.5, label="DCC (coupling)")
    ax2.plot(M.index, M["LCOM"], marker="s", color="#f58518", lw=2, label="LCOM (cohesion eksikliği)")
    ax2.set_ylabel("DCC / LCOM (ortalama)", color="#e45756")
    ax2.tick_params(axis="y", labelcolor="#e45756")
    ax2.grid(False)

    _mark_log4shell(ax1, M.index)
    fig.suptitle("Sistem Büyümesi vs. Coupling/Cohesion Bozulması", y=0.98)
    lines = ax1.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    labels = ax1.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax1.legend(lines, labels, loc="upper left", frameon=False)
    plt.xticks(rotation=45); plt.tight_layout()
    fig.savefig(FIG / "size_vs_coupling.png"); plt.close(fig)


def fig_log4shell_window(Q):
    window = ["2.13.0", "2.14.1", "2.15.0", "2.17.0", "2.20.0"]
    window = [v for v in window if v in Q.index]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    u = Q.loc[window, "Understandability"]
    ax.plot(window, u, marker="o", color="#d62728", lw=2.5)
    for x, y in zip(window, u):
        ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points",
                    xytext=(0, 10), ha="center", fontsize=9)
    ax.axvspan(1.5, 2.5, color="#d62728", alpha=0.06)
    ax.text(2.0, u.max(), "acil yama\npenceresi", ha="center", va="top",
            fontsize=9, color="#d62728")
    ax.set_title("Log4Shell Penceresi — Understandability: Önce Bozulma, Sonra Toparlanma")
    ax.set_xlabel("Sürüm"); ax.set_ylabel("Normalize İndeks")
    plt.tight_layout()
    fig.savefig(FIG / "log4shell_window.png"); plt.close(fig)


def fig_llm_comparison():
    crit = ["Sayısal kanıt", "Doğru nitelik", "Refactoring", "Tutarlılık"]
    data = {"Model A": [5, 5, 4, 5], "Model B": [4, 5, 4, 3], "Model C": [4, 3, 5, 4]}
    import numpy as np
    x = np.arange(len(crit)); w = 0.25
    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, (m, vals) in enumerate(data.items()):
        ax.bar(x + (i - 1) * w, vals, w, label=f"{m} ({sum(vals)}/20)")
    ax.set_xticks(x); ax.set_xticklabels(crit)
    ax.set_ylim(0, 6); ax.set_ylabel("Rubrik Puanı (1–5)")
    ax.set_title("LLM Karşılaştırması — Aynı QMOOD Verisi Üzerinde")
    ax.legend(frameon=False)
    plt.tight_layout()
    fig.savefig(FIG / "llm_comparison.png"); plt.close(fig)


def main():
    Q = pd.read_csv(RESULTS / "qmood_scores.csv", index_col=0)
    M = pd.read_csv(ROOT / "data" / "system_metrics_example.csv", index_col="version")
    fig_quality_trends(Q)
    fig_understandability(Q)
    fig_size_coupling(M)
    fig_log4shell_window(Q)
    fig_llm_comparison()
    print("Grafikler üretildi:", sorted(p.name for p in FIG.glob("*.png")))


if __name__ == "__main__":
    main()
