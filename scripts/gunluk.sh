#!/usr/bin/env bash
# Günde bir kez: geçmiş maç verisini (sadece Bet365 kapanış oranları) güncelle, siteyi yayınla.
# Otomatik kuponlar ve günlük maç listesi Aralık 2026'da kaldırıldı; site sadece oran analizi yapar.
set -euo pipefail
export TZ=Europe/Istanbul
echo "Şimdi: $(date +"%Y-%m-%d %H:%M")"
python3 scripts/veri_guncelle.py
