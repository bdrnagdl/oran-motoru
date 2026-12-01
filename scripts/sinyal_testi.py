"""Sinyal testi (geçmişe dönük).
Kural (kullanıcının istediği gibi, harfi harfine):
  - Eşleştirme: 1, X, 2 kapanış oranları BİREBİR aynı; 2.5 üst kapanış oranı en fazla %10 aşağı/yukarı.
  - Sadece Bet365 kapanış oranları (veri/kapanis_maclar.csv, 2019/20'den beri).
  - En az 10 maç eşleşmeli; yoksa o maça sinyal yok.
  - Sinyal olabilecek bahisler: İlk yarı 1.5 üst, İkinci yarı 1.5 üst, Maç sonu 2.5 üst, Maç sonu 3.5 üst.
  - Eşleşen maçlarda bu 4 bahisten en çok tutanı sinyal olur (eşitlikte listedeki sırayla ilki).
  - Test: Temmuz 2022'den bugüne her maç, sadece kendisinden ÖNCE oynanmış maçlara bakılarak denenir.
Kullanım: python3 scripts/sinyal_testi.py veri/kapanis_maclar.csv test/sinyal_sonuc.md
"""
import sys, bisect, datetime as dt
from collections import defaultdict
import numpy as np
import pandas as pd

DB, CIKIS = sys.argv[1], sys.argv[2]
BAS = "2022-07-01"
EN_AZ = 10
SAPMA = 0.10

db = pd.read_csv(DB, low_memory=False)
db = db[(db.ou_u > 1) & (db.ou_a > 1) & db.hthg.notna() & db.htag.notna()].copy()
db = db.sort_values("date", kind="stable").reset_index(drop=True)
N = len(db)
D = db.date.astype(str).to_numpy()
K1, KX, K2 = (np.round(db[c].to_numpy(float) * 100).astype(int) for c in ("b365ch", "b365cd", "b365ca"))
OU = db.ou_u.to_numpy(float)
G1, G2 = db.fthg.to_numpy(float), db.ftag.to_numpy(float)
H1, H2 = db.hthg.to_numpy(float), db.htag.to_numpy(float)
IY, TOP = H1 + H2, G1 + G2
Y2 = TOP - IY
BAHIS = [("İlk yarı 1.5 üst", IY > 1.5), ("İkinci yarı 1.5 üst", Y2 > 1.5),
         ("Maç sonu 2.5 üst", TOP > 2.5), ("Maç sonu 3.5 üst", TOP > 3.5)]
AD = [b[0] for b in BAHIS]
S = np.stack([b[1] for b in BAHIS])

grup = defaultdict(list)
for i in range(N):
    grup[(K1[i], KX[i], K2[i])].append(i)

kayit = []   # (i, bahis, geçmiş yüzde, eşleşen maç sayısı, tuttu mu)
test_n = 0
for i in range(N):
    if D[i] < BAS: continue
    test_n += 1
    L = grup[(K1[i], KX[i], K2[i])]
    ilk = int(np.searchsorted(D, D[i], "left"))          # bu günden önceki maçlar: [0, ilk)
    onceki = np.array(L[:bisect.bisect_left(L, ilk)], dtype=int)
    if len(onceki) < EN_AZ: continue
    m = onceki[np.abs(OU[onceki] / OU[i] - 1) <= SAPMA + 1e-9]
    if len(m) < EN_AZ: continue
    yuzde = S[:, m].mean(axis=1)
    k = int(np.argmax(yuzde))
    kayit.append((i, k, float(yuzde[k]), len(m), bool(S[k, i])))

yz = lambda v: f"%{v * 100:.1f}".replace(".", ",")
sayi = lambda v: f"{int(v):,}".replace(",", ".")
R = pd.DataFrame(kayit, columns=["i", "k", "gecmis", "n", "tuttu"])
gun_sayisi = len(set(D[D >= BAS]))
L = ["# Sinyal testi", "",
     f"{dt.date.today():%d.%m.%Y} · Test dönemi: Temmuz 2022 – bugün ({sayi(test_n)} maç, {sayi(gun_sayisi)} maç günü). "
     f"Veri: sadece Bet365 kapanış oranları ({sayi(N)} maç, {D.min()} – {D.max()}).", "",
     "Kural: 1-X-2 kapanış oranı birebir aynı, 2.5 üst kapanış oranı en fazla %10 farklı, en az 10 eşleşen maç. "
     "Sinyal: İY 1.5 üst, 2Y 1.5 üst, MS 2.5 üst, MS 3.5 üst içinden eşleşen maçlarda en çok tutanı. "
     "Her maç için sadece kendisinden önce oynanmış maçlara bakıldı.", ""]
if R.empty:
    L += ["**Hiç sinyal çıkmadı.** Bu kuralla en az 10 maçlık eşleşme bulunamadı.", ""]
else:
    t = R.tuttu.mean()
    L += ["## Genel sonuç", "",
          f"- Sinyal çıkan maç: **{sayi(len(R))}** (test edilen maçların {yz(len(R) / test_n)}'i, günde ortalama {len(R) / gun_sayisi:.1f} sinyal)",
          f"- Tutan sinyal: **{sayi(R.tuttu.sum())}**",
          f"- **Başarı: {yz(t)}**",
          f"- Sinyallerin geçmişte ortalama tutma yüzdesi (sitenin göstereceği yüzde): {yz(R.gecmis.mean())}", ""]
    L += ["## Bahis türüne göre", "",
          "| Bahis | Sinyal | Tutan | Başarı | Geçmişte görünen ortalama | Bu bahis bütün test maçlarında |",
          "|---|---:|---:|---:|---:|---:|"]
    TEST = D >= BAS
    for k, ad in enumerate(AD):
        r = R[R.k == k]
        genel = S[k, TEST].mean()
        if r.empty:
            L.append(f"| {ad} | 0 | 0 | – | – | {yz(genel)} |"); continue
        L.append(f"| {ad} | {sayi(len(r))} | {sayi(r.tuttu.sum())} | {yz(r.tuttu.mean())} | {yz(r.gecmis.mean())} | {yz(genel)} |")
    L += ["", "Son sütun: aynı bahis, sinyal olsun olmasın test dönemindeki bütün maçlarda ne sıklıkla tuttu (karşılaştırma için).", ""]
    L += ["## Geçmişteki yüzdeye göre (\"en az yüzde kaç olursa sinyal versin\" sorusu için)", "",
          "| Geçmişte tutma yüzdesi | Sinyal | Tutan | Gerçek başarı |", "|---|---:|---:|---:|"]
    for a, b, ad in ((0, .6, "%60'ın altı"), (.6, .7, "%60–70"), (.7, .8, "%70–80"), (.8, .9, "%80–90"), (.9, 1.0, "%90–99"), (1.0, 1.01, "%100")):
        r = R[(R.gecmis >= a - 1e-9) & (R.gecmis < b - 1e-9)] if b <= 1 else R[R.gecmis >= 1 - 1e-9]
        if r.empty: continue
        L.append(f"| {ad} | {sayi(len(r))} | {sayi(r.tuttu.sum())} | {yz(r.tuttu.mean())} |")
    L += ["", "## Eşleşen maç sayısına göre", "", "| Eşleşen geçmiş maç | Sinyal | Tutan | Gerçek başarı |", "|---|---:|---:|---:|"]
    for a, b, ad in ((10, 15, "10–14"), (15, 25, "15–24"), (25, 50, "25–49"), (50, 10**9, "50 ve üstü")):
        r = R[(R.n >= a) & (R.n < b)]
        if r.empty: continue
        L.append(f"| {ad} | {sayi(len(r))} | {sayi(r.tuttu.sum())} | {yz(r.tuttu.mean())} |")
    L += ["", "## Bahis türü × geçmişteki yüzde", "", "| Bahis | Geçmişte %80+ sinyal | Gerçek başarı | Geçmişte %90+ sinyal | Gerçek başarı |",
          "|---|---:|---:|---:|---:|"]
    for k, ad in enumerate(AD):
        r8, r9 = R[(R.k == k) & (R.gecmis >= .8 - 1e-9)], R[(R.k == k) & (R.gecmis >= .9 - 1e-9)]
        L.append(f"| {ad} | {sayi(len(r8))} | {yz(r8.tuttu.mean()) if len(r8) else '–'} | {sayi(len(r9))} | {yz(r9.tuttu.mean()) if len(r9) else '–'} |")
    L += [""]
open(CIKIS, "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
