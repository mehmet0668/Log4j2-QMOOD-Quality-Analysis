#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QMOOD Tabanlı Yazılım Kalitesi Analizi — Apache Log4j2
=======================================================
Sistem-seviyesi tasarım metriklerinden QMOOD kalite niteliklerini hesaplar.

Akış:
  1) data/system_metrics_example.csv  ->  sistem-seviyesi ham metrikler
  2) Baseline (2.0) sürümüne göre metrik normalizasyonu
  3) QMOOD kalite niteliği formülleri (Bansiya & Davis, 2002)
  4) Baseline-göreli kalite indeksi (1.0 = baseline)
  5) results/ altına CSV çıktıları

Not: Örnek veriyle çalışır. Gerçek teslimde data/ altındaki CSV,
CK Tool / Designite ölçümlerinizle üretilmiş sistem-seviyesi tablo ile
değiştirilir; kod aynen çalışır.
"""

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "system_metrics_example.csv"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

BASELINE = "2.0"

# QMOOD tasarım metrikleri (kalite formüllerinde kullanılanlar)
QMOOD_METRICS = ["DSC", "NOM", "CIS", "DCC", "ANA", "NOP", "DAM", "CAM", "MOA", "MFA", "NOH"]


def load_metrics() -> pd.DataFrame:
    """Sistem-seviyesi metrik tablosunu yükler (satır=sürüm)."""
    df = pd.read_csv(DATA)
    df = df.set_index("version")
    # Sürüm sırasını dosyadaki sırayla koru
    return df


def normalize_to_baseline(M: pd.DataFrame) -> pd.DataFrame:
    """Her metriği baseline sürüm değerine bölerek normalize eder (2.0 -> 1.0)."""
    return M[QMOOD_METRICS] / M.loc[BASELINE, QMOOD_METRICS]


def qmood(r: pd.Series) -> pd.Series:
    """Normalize metriklerden QMOOD kalite niteliklerini hesaplar."""
    return pd.Series({
        "Reusability":       -0.25 * r.DCC + 0.25 * r.CAM + 0.50 * r.CIS + 0.50 * r.DSC,
        "Flexibility":        0.25 * r.DAM - 0.25 * r.DCC + 0.50 * r.MOA + 0.50 * r.NOP,
        "Understandability": -0.33 * r.ANA + 0.33 * r.DAM - 0.33 * r.DCC + 0.33 * r.CAM
                             - 0.33 * r.NOP - 0.33 * r.NOM - 0.33 * r.DSC,
        "Functionality":      0.12 * r.CAM + 0.22 * r.NOP + 0.22 * r.CIS + 0.22 * r.DSC + 0.22 * r.NOH,
        "Extendibility":      0.50 * r.ANA - 0.50 * r.DCC + 0.50 * r.MFA + 0.50 * r.NOP,
        "Effectiveness":      0.20 * r.ANA + 0.20 * r.DAM + 0.20 * r.MOA + 0.20 * r.MFA + 0.20 * r.NOP,
    })


def baseline_relative_index(Q: pd.DataFrame) -> pd.DataFrame:
    """
    Kalite skorlarını baseline'a göre 1.0 olacak şekilde indeksler.

    Pozitif baseline'lı nitelikler:  index = Q_v / Q_baseline
    Negatif baseline'lı nitelikler (Understandability — maliyet tipi bileşik):
        index = Q_baseline / Q_v  (resiprokal)
        Böylece 1.0 = baseline, <1.0 = bozulma, >1.0 = iyileşme yorumu korunur.
    """
    base = Q.loc[BASELINE]
    Qn = pd.DataFrame(index=Q.index, columns=Q.columns, dtype=float)
    for col in Q.columns:
        b = base[col]
        if b >= 0:
            Qn[col] = Q[col] / b
        else:
            Qn[col] = b / Q[col]
    return Qn


def main():
    M = load_metrics()
    print("== Ham sistem-seviyesi metrikler ==")
    print(M[QMOOD_METRICS].round(3).to_string())

    Mn = normalize_to_baseline(M)
    Mn.to_csv(RESULTS / "metrics_normalized.csv")

    Q_raw = Mn.apply(qmood, axis=1)
    Q_raw.to_csv(RESULTS / "qmood_raw.csv")

    Q = baseline_relative_index(Q_raw)
    Q.to_csv(RESULTS / "qmood_scores.csv")

    print("\n== QMOOD kalite indeksleri (baseline=1.0) ==")
    print(Q.round(3).to_string())

    # Log4Shell penceresi özeti
    window = ["2.14.1", "2.15.0", "2.17.0"]
    print("\n== Log4Shell penceresi (Understandability) ==")
    print(Q.loc[window, "Understandability"].round(3).to_string())

    # Baseline'a göre toplam değişim
    delta = (Q.iloc[-1] - Q.iloc[0]).round(3)
    print("\n== 2.0 -> 2.24.0 toplam değişim ==")
    print(delta.to_string())

    print(f"\nÇıktılar yazıldı: {RESULTS}")


if __name__ == "__main__":
    main()
