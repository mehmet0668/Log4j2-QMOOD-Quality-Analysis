#!/usr/bin/env bash
# 02_extract_metrics.sh
# CK Tool ile her sürüm için sınıf-seviyesi OO metriklerini çıkarır.
# CK Tool: https://github.com/mauricioaniche/ck  (ck.jar olarak derlenir)
set -euo pipefail

mkdir -p metrics
for DIR in ../snapshots/*/; do
    NAME=$(basename "$DIR")
    echo "Ölçülüyor: $NAME"
    java -jar ck.jar "$DIR" true 0 false "metrics/${NAME}_"
    # Çıktı: metrics/<sürüm>_class.csv (sınıf-seviyesi: cbo, wmc, dit, noc, rfc, lcom, ...)
done
echo "Sınıf-seviyesi metrikler metrics/ altına yazıldı."
echo "Sonraki adım: bu CSV'leri sistem-seviyesine toplayıp data/system_metrics.csv üretin,"
echo "ardından: python3 src/qmood_analysis.py && python3 src/visualize.py"
