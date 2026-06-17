#!/usr/bin/env bash
# 01_prepare_versions.sh
# Log4j2 deposunu klonlar ve incelenecek 11 sürümü ayrı klasörlere çıkarır.
set -euo pipefail

git clone https://github.com/apache/logging-log4j2.git
cd logging-log4j2

VERSIONS="rel/2.0 rel/2.3 rel/2.6 rel/2.9.0 rel/2.11.0 rel/2.13.0 \
          rel/2.14.1 rel/2.15.0 rel/2.17.0 rel/2.20.0 rel/2.24.0"

mkdir -p ../snapshots
for V in $VERSIONS; do
    NAME=$(echo "$V" | sed 's#rel/##')
    mkdir -p "../snapshots/$NAME"
    git --work-tree="../snapshots/$NAME" checkout "$V" -- .
    echo "Hazırlandı: $NAME"
done
git checkout master   # çalışma ağacını geri al
echo "Tüm sürümler ../snapshots/ altına çıkarıldı."
