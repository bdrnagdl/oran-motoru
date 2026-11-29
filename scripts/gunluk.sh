#!/usr/bin/env bash
# Düzenli olarak: veriyi güncelle, yaklaşan maç listelerini ve "kupon oluştur" havuzunu yenile, siteyi yayınla.
set -euo pipefail
export TZ=Europe/Istanbul
SIMDI=$(date +"%Y-%m-%d %H:%M")
BUGUN_ISO=$(date +%Y-%m-%d)
YARIN_ISO=$(date -d tomorrow +%Y-%m-%d)
echo "Bugün: $BUGUN_ISO  Yarın: $YARIN_ISO  Şimdi: $SIMDI"
python3 scripts/veri_guncelle.py

for ISO in "$BUGUN_ISO" "$YARIN_ISO"; do
  GUN=$(date -d "$ISO" +%d/%m/%Y)
  echo "== $GUN"
  python3 scripts/kupon.py veri/kapanis_maclar.csv veri/fikstur.txt "$GUN" "veri/uygun_$ISO.json" "$SIMDI"
  python3 scripts/bulten_cek.py "veri/uygun_$ISO.json" "veri/bulten_$ISO.json"
  python3 scripts/kupon.py veri/kapanis_maclar.csv veri/fikstur.txt "$GUN" "veri/kupon_$ISO.json" "$SIMDI" \
    "veri/bulten_$ISO.json" "veri/havuz_$ISO.json"
done

# Kuponların yayını ve sonuçları "Kupon bekçisi" (scripts/bekci.sh) tarafından 10 dakikada bir yapılır.

# Kupon oluşturma havuzu (bugün + yarın)
python3 - "$SIMDI" "veri/havuz_$BUGUN_ISO.json" "veri/havuz_$YARIN_ISO.json" <<'EOF'
import sys, json
gunler = [json.load(open(p, encoding="utf-8")) for p in sys.argv[2:]]
json.dump(dict(guncelleme=sys.argv[1], gunler=gunler), open("site/havuz.json", "w", encoding="utf-8"),
          ensure_ascii=False, separators=(",", ":"))
print("site/havuz.json:", sum(len(g["maclar"]) for g in gunler), "maç")
EOF
