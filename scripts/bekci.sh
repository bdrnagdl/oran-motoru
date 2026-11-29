#!/usr/bin/env bash
# Kupon bekçisi: yaklaşık 5,5 saat boyunca 10 dakikada bir bugünün kuponlarını seçer, ilk maçına 1 saatten az kalanları
# yayınlar (bir kez, sonra değişmez), biten maçların sonuçlarını işler ve değişiklik olunca siteyi yeniden yayınlatır.
# GitHub'ın zamanlayıcısı gecikebildiği için yayın işi tek bir uzun çalışmanın içinde yapılır.
set -uo pipefail
export TZ=Europe/Istanbul
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"

BASLA=$(date +%s)
SON_VERI=0
while [ $(( $(date +%s) - BASLA )) -lt 19800 ]; do
  TUR=$(date +%s)
  git pull --rebase --autostash -q origin main || echo "uyarı: güncel hali çekilemedi"
  SIMDI=$(date +"%Y-%m-%d %H:%M"); ISO=$(date +%Y-%m-%d); GUN=$(date +%d/%m/%Y)
  echo "== $SIMDI"
  if [ $(( TUR - SON_VERI )) -ge 3600 ] || [ ! -f veri/fikstur.txt ]; then
    python3 scripts/veri_guncelle.py > /dev/null && SON_VERI=$TUR || echo "uyarı: veri güncellenemedi"
  fi
  if python3 scripts/kupon.py veri/kapanis_maclar.csv veri/fikstur.txt "$GUN" "veri/uygun_$ISO.json" "$SIMDI" > /dev/null \
     && python3 scripts/bulten_cek.py "veri/uygun_$ISO.json" "veri/bulten_$ISO.json" > /dev/null \
     && python3 scripts/kupon.py veri/kapanis_maclar.csv veri/fikstur.txt "$GUN" "veri/kupon_$ISO.json" "$SIMDI" \
          "veri/bulten_$ISO.json" "veri/havuz_$ISO.json" > /dev/null; then
    python3 scripts/yayinla.py "veri/kupon_$ISO.json" site/arsiv
  else
    echo "uyarı: kuponlar hazırlanamadı"
  fi
  python3 scripts/arsiv.py veri/kapanis_maclar.csv site/arsiv | tail -n 3 || true
  git add site/arsiv
  if ! git diff --cached --quiet; then
    git commit -qm "Kupon yayınlandı / sonuçlar işlendi" \
      && git pull --rebase --autostash -q origin main \
      && git push -q origin HEAD:main \
      && gh workflow run siteyi-yayinla.yml \
      && echo "arşiv kaydedildi, site yeniden yayınlanıyor"
  fi
  BEKLE=$(( 600 - ($(date +%s) - TUR) ))
  [ "$BEKLE" -gt 0 ] && sleep "$BEKLE"
done
echo "bekçi süresini doldurdu"
