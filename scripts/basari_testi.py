"""Sitenin başarı testi (geçmişe dönük). Her test maçı için, SADECE o maçtan önce oynanmış maçları kullanarak sitenin
"gerçekçi ihtimal" hesabı yapılır ve maçın gerçek sonucuyla karşılaştırılır.

İki yöntem karşılaştırılır:
  A) eski yöntem: sadece 1-X-2 oranı yakın maçlar
  B) yeni yöntem: 1-X-2 oranı VE 2.5 alt/üst oranı yakın maçlar
Ölçülenler:
  1) Kalibrasyon: site "%70" dediğinde gerçekte yüzde kaç tutmuş
  2) Büroyla kıyas: maç sonucu ve 2.5 alt/üst için sitenin ihtimali mi, büronun (payı çıkarılmış) oranı mı daha isabetli
  3) Günlük banko / orta / sürpriz kupon simülasyonu (uluslararası oranla ve iddaa payıyla)
Kullanım: python3 scripts/basari_testi.py veri/kapanis_maclar.csv test/sonuc.md
"""
import sys, json, random, math, datetime as dt
import numpy as np
import pandas as pd

DB, CIKIS = sys.argv[1], sys.argv[2]
GUN_SAYISI = int(sys.argv[3]) if len(sys.argv) > 3 else 300
random.seed(7)

db = pd.read_csv(DB, low_memory=False)
db = db[(db.ou_u > 1) & (db.ou_a > 1)].copy() if "ou_u" in db else db
db = db.sort_values("date").reset_index(drop=True)
D = db.date.to_numpy()
O1, OX, O2 = db.b365ch.to_numpy(float), db.b365cd.to_numpy(float), db.b365ca.to_numpy(float)
OU, OA = db.ou_u.to_numpy(float), db.ou_a.to_numpy(float)
G1, G2 = db.fthg.to_numpy(float), db.ftag.to_numpy(float)
HT = db.hthg.notna().to_numpy()
H1, H2 = db.hthg.fillna(0).to_numpy(float), db.htag.fillna(0).to_numpy(float)
TOP, HTOP = G1 + G2, H1 + H2

# pazarlar: (ad, sonuç dizisi, ilk yarı gerekir mi)
P = [("Maç sonucu 1", G1 > G2, 0), ("Maç sonucu X", G1 == G2, 0), ("Maç sonucu 2", G1 < G2, 0),
     ("Çifte şans 1-X", G1 >= G2, 0), ("Çifte şans X-2", G1 <= G2, 0), ("Çifte şans 1-2", G1 != G2, 0),
     ("1.5 üst", TOP > 1.5, 0), ("2.5 üst", TOP > 2.5, 0), ("3.5 üst", TOP > 3.5, 0),
     ("1.5 alt", TOP < 1.5, 0), ("2.5 alt", TOP < 2.5, 0), ("3.5 alt", TOP < 3.5, 0),
     ("KG var", (G1 > 0) & (G2 > 0), 0), ("KG yok", ~((G1 > 0) & (G2 > 0)), 0),
     ("İY 0.5 üst", HTOP > 0.5, 1), ("İY 1.5 alt", HTOP < 1.5, 1)]
AD = [p[0] for p in P]
SON = np.stack([p[1] for p in P]).astype(bool)
HTG = np.array([p[2] for p in P], bool)

# test günleri: 2022-07'den sonra rastgele seçilen günlerin bütün maçları
gunler = sorted(set(d for d in D if d >= "2022-07-01"))
secilen = sorted(random.sample(gunler, min(GUN_SAYISI, len(gunler))))
ilk = {d: int(np.searchsorted(D, d, "left")) for d in secilen}   # bu günden önceki maçlar = [0, ilk)


def grup(i, yontem):
    n = ilk[D[i]]
    o1, ox, o2 = O1[:n], OX[:n], O2[:n]
    if yontem == "B":
        for t in (0.05, 0.08, 0.12, 0.20, 0.30):
            m = (np.abs(o1 / O1[i] - 1) <= t) & (np.abs(ox / OX[i] - 1) <= t) & (np.abs(o2 / O2[i] - 1) <= t) & \
                (np.abs(OU[:n] - OU[i]) <= t) & (np.abs(OA[:n] - OA[i]) <= t)
            if m.sum() >= 150: return m
    for t in (0.03, 0.05, 0.08, 0.12, 0.20):
        m = (np.abs(o1 / O1[i] - 1) <= t) & (np.abs(ox / OX[i] - 1) <= t) & (np.abs(o2 / O2[i] - 1) <= t)
        if m.sum() >= 150: return m
    return m


def ihtimaller(i, yontem):
    m = grup(i, yontem); n = ilk[D[i]]
    out = np.full(len(P), np.nan)
    for k in range(len(P)):
        mm = m & HT[:n] if HTG[k] else m
        if mm.sum() >= 50: out[k] = SON[k, :n][mm].mean()
    return out


test = [i for d in secilen for i in range(ilk[d], int(np.searchsorted(D, d, "right")))]
print(f"test: {len(secilen)} gün, {len(test)} maç; veri {len(db)} maç", flush=True)
PA, PB = {}, {}
for j, i in enumerate(test):
    PA[i], PB[i] = ihtimaller(i, "A"), ihtimaller(i, "B")
    if j % 500 == 0: print(f"  {j}/{len(test)}", flush=True)

# ---- 1) kalibrasyon
BANT = [(0, .3), (.3, .5), (.5, .6), (.6, .7), (.7, .8), (.8, .9), (.9, 1.01)]
def kalibrasyon(PX):
    rows = []
    for a, b in BANT:
        p, t = [], []
        for i in test:
            for k in range(len(P)):
                v = PX[i][k]
                if np.isnan(v) or not (a <= v < b) or (HTG[k] and not HT[i]): continue
                p.append(v); t.append(SON[k, i])
        if p: rows.append((f"%{int(a*100)}–{min(100, int(b*100))}", len(p), np.mean(p), np.mean(t)))
    return rows

# ---- 2) büroyla kıyas (Brier: küçük olan daha isabetli)
def adil1x2(i):
    q = np.array([1 / O1[i], 1 / OX[i], 1 / O2[i]]); return q / q.sum()
def brier(pairs): return float(np.mean([(p - y) ** 2 for p, y in pairs])) if pairs else float("nan")
ms_b, ms_a, ms_n, ou_b, ou_a, ou_n = [], [], [], [], [], []
for i in test:
    f = adil1x2(i); y = [G1[i] > G2[i], G1[i] == G2[i], G1[i] < G2[i]]
    for k in range(3):
        if not np.isnan(PB[i][k]): ms_n.append((PB[i][k], y[k])); ms_a.append((PA[i][k], y[k])); ms_b.append((f[k], y[k]))
    pu = (1 / OU[i]) / (1 / OU[i] + 1 / OA[i]); yu = TOP[i] > 2.5
    if not np.isnan(PB[i][7]): ou_n.append((PB[i][7], yu)); ou_a.append((PA[i][7], yu)); ou_b.append((pu, yu))

# ---- 3) kupon simülasyonu: sadece gerçek oranı olan bahisler (MS 1/X/2, 2.5 üst/alt)
IDDAA_PAY = 1.157 / 1.06   # iddaa'nın payı uluslararası büroya göre ~%9 daha yüksek: oranlar bu kadar düşük
def adaylar(i, PX, iddaa):
    f = adil1x2(i); pu = (1 / OU[i]) / (1 / OU[i] + 1 / OA[i])
    oranlar = [(0, O1[i]), (1, OX[i]), (2, O2[i]), (7, OU[i]), (10, OA[i])]
    out = []
    for k, o in oranlar:
        p = PX[i][k]
        if np.isnan(p): continue
        o2 = o / IDDAA_PAY if iddaa else o
        if 1.15 <= o2 <= 30: out.append((i, k, round(o2, 2), p))
    return out

def en_iyi(C, hedef, adet=3):
    grp = {}
    for c in C: grp.setdefault(c[0], []).append(c)
    H = int(math.ceil(math.log(hedef) / 0.01)); NEG = -1e18
    dp = np.full((adet + 1, H + 1), NEG); dp[0, 0] = 0; yol = {(0, 0): ()}
    for L in grp.values():
        nd = dp.copy(); ny = dict(yol)
        for c in L:
            b = min(int(math.floor(math.log(c[2]) / 0.01 + 1e-9)), H); lp = math.log(max(c[3], 1e-9))
            for k in range(adet, 0, -1):
                for j in np.nonzero(dp[k - 1] > NEG / 2)[0]:
                    jj = min(j + b, H); v = dp[k - 1, j] + lp
                    if v > nd[k, jj]: nd[k, jj] = v; ny[(k, jj)] = yol[(k - 1, j)] + (c,)
        dp, yol = nd, ny
    return list(yol[(adet, H)]) if dp[adet, H] > NEG / 2 else None

def simulasyon(PX, iddaa):
    R = {}
    for ad, hedef in (("Banko (≥1,70)", 1.70), ("Orta (≥3,00)", 3.0), ("Sürpriz (≥15,00)", 15.0)):
        n = tut = 0; don = 0.0; tahmin = []
        for d in secilen:
            idx = [i for i in test if D[i] == d]
            C = [c for i in idx for c in adaylar(i, PX, iddaa)]
            K = en_iyi(C, hedef)
            if not K: continue
            n += 1; oran = float(np.prod([c[2] for c in K])); tahmin.append(float(np.prod([c[3] for c in K])))
            if all(SON[c[1], c[0]] for c in K): tut += 1; don += oran
        R[ad] = (n, tut, don, float(np.mean(tahmin)) if tahmin else 0)
    return R

simB_int, simB_idd, simA_idd = simulasyon(PB, False), simulasyon(PB, True), simulasyon(PA, True)

# ---- rapor
yz = lambda v: f"%{v * 100:.1f}".replace(".", ",")
L = [f"# Başarı testi", "", f"{dt.date.today():%d.%m.%Y} · {len(secilen)} rastgele gün, {len(test)} maç (2022/23 sezonundan bugüne). "
     f"Her maç için sadece o maçtan önce oynanmış {len(db):,} maçlık veriden hesaplandı.".replace(",", "."), ""]
for baslik, PX in (("Yeni yöntem: 1-X-2 + 2.5 alt/üst eşleşmesi", PB), ("Eski yöntem: sadece 1-X-2", PA)):
    L += [f"## Kalibrasyon — {baslik}", "", "| Sitenin dediği | Seçim | Ortalama tahmin | Gerçekte tutan |", "|---|---:|---:|---:|"]
    L += [f"| {b} | {n:,} | {yz(p)} | {yz(t)} |".replace(",", ".") for b, n, p, t in kalibrasyon(PX)]
    L += [""]
L += ["## Büroyla kıyas (Brier puanı: küçük olan daha isabetli)", "", "| Bahis | Yeni yöntem | Eski yöntem | Büronun oranı |", "|---|---:|---:|---:|",
      f"| Maç sonucu 1/X/2 | {brier(ms_n):.4f} | {brier(ms_a):.4f} | {brier(ms_b):.4f} |",
      f"| 2.5 üst | {brier(ou_n):.4f} | {brier(ou_a):.4f} | {brier(ou_b):.4f} |", ""]
for baslik, S in (("Yeni yöntem, uluslararası oranla", simB_int), ("Yeni yöntem, iddaa payıyla", simB_idd), ("Eski yöntem, iddaa payıyla", simA_idd)):
    L += [f"## Kupon simülasyonu — {baslik}", "", "Her gün 1 birim yatırıldı. Sadece maç sonucu ve 2.5 alt/üst bahisleri kullanıldı (geçmişte oranı bilinen bahisler).", "",
          "| Kupon | Gün | Tutan | Tutma oranı | Sitenin beklediği | Yatırılan | Geri dönen | Kâr / zarar |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for ad, (n, t, don, th) in S.items():
        L.append(f"| {ad} | {n} | {t} | {yz(t / n if n else 0)} | {yz(th)} | {n} | {don:.1f} | {yz((don - n) / n if n else 0)} |")
    L += [""]
open(CIKIS, "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
