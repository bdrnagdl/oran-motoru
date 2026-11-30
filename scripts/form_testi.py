"""Form testi (geçmişe dönük): takımların son 5 maçı, oranın söylediğinin üstüne bir şey katıyor mu?

Her maç için SADECE o maçtan önce oynanmış maçlardan hesaplanır:
  FE = ev sahibinin EVİNDEKİ son 5 maçta maç başına puan (galibiyet 3, beraberlik 1)
  FD = deplasmanın DEPLASMANDAKİ son 5 maçta maç başına puan
  TE / TD = iki takımın her yerdeki son 5 maçında maç başına puan
  GE = ev sahibinin evindeki son 5 maçta maç başına toplam gol
  GD = deplasmanın deplasmandaki son 5 maçta maç başına toplam gol
Üç ölçüm:
  1) Form gruplarında büronun beklediği ile gerçekte olan
  2) Sitenin yöntemi (1-X-2 + 2.5 üst oranı yakın maçlar) ile aynı yönteme form elemesi eklenmiş hali; büroyla kıyas
  3) Oran + form ile kurulan bir model, 2022'den önceki maçlarla öğrenip sonraki maçlarda denenir; kâr/zarar
Kullanım: python3 scripts/form_testi.py veri/kapanis_maclar.csv test/form_sonuc.md 300
"""
import sys, random, datetime as dt
from collections import defaultdict, deque
import numpy as np
import pandas as pd

DB, CIKIS = sys.argv[1], sys.argv[2]
GUN_SAYISI = int(sys.argv[3]) if len(sys.argv) > 3 else 300
random.seed(11)
AYIR = "2022-07-01"
IDDAA_PAY = 1.157 / 1.06

db = pd.read_csv(DB, low_memory=False)
db = db[(db.ou_u > 1) & (db.ou_a > 1)].copy()
db = db.sort_values("date").reset_index(drop=True)
N = len(db)
D = db.date.astype(str).to_numpy()
EV, DEP = db.home.astype(str).to_numpy(), db.away.astype(str).to_numpy()
O1, OX, O2 = db.b365ch.to_numpy(float), db.b365cd.to_numpy(float), db.b365ca.to_numpy(float)
OU, OA = db.ou_u.to_numpy(float), db.ou_a.to_numpy(float)
G1, G2 = db.fthg.to_numpy(float), db.ftag.to_numpy(float)
TOP = G1 + G2
Y1, YX, Y2, YU = G1 > G2, G1 == G2, G1 < G2, TOP > 2.5
_s = 1 / O1 + 1 / OX + 1 / O2
PH, PX_, PA = (1 / O1) / _s, (1 / OX) / _s, (1 / O2) / _s          # büronun payı çıkarılmış ihtimali
PU = (1 / OU) / (1 / OU + 1 / OA)

# ---- form değerleri (sadece geçmiş maçlardan)
evde, depte, her = (defaultdict(lambda: deque(maxlen=5)) for _ in range(3))
FE, FD, TE, TD, GE, GD = (np.full(N, np.nan) for _ in range(6))
ort = lambda q, k: float(np.mean([x[k] for x in q])) if len(q) == 5 else np.nan
basla = 0
while basla < N:
    bit = basla
    while bit < N and D[bit] == D[basla]: bit += 1
    for i in range(basla, bit):                       # önce o günün maçları için hesapla
        FE[i], GE[i] = ort(evde[EV[i]], 0), ort(evde[EV[i]], 1)
        FD[i], GD[i] = ort(depte[DEP[i]], 0), ort(depte[DEP[i]], 1)
        TE[i], TD[i] = ort(her[EV[i]], 0), ort(her[DEP[i]], 0)
    for i in range(basla, bit):                       # sonra sonucu kaydet
        pe = 3 if G1[i] > G2[i] else 1 if G1[i] == G2[i] else 0
        pd_ = 3 if G2[i] > G1[i] else 1 if G1[i] == G2[i] else 0
        evde[EV[i]].append((pe, TOP[i])); depte[DEP[i]].append((pd_, TOP[i]))
        her[EV[i]].append((pe, TOP[i])); her[DEP[i]].append((pd_, TOP[i]))
    basla = bit
VAR = np.isfinite(FE) & np.isfinite(FD) & np.isfinite(TE) & np.isfinite(TD)
print(f"veri {N} maç, formu hesaplanabilen {VAR.sum()} maç", flush=True)

yz = lambda v: f"%{v * 100:.1f}".replace(".", ",")
sayi = lambda v: f"{v:,}".replace(",", ".")
L = ["# Form testi: son 5 maç başarıyı artırır mı?", "",
     f"{dt.date.today():%d.%m.%Y} · {sayi(N)} maçlık veri. Her maçın formu sadece o maçtan önceki maçlardan hesaplandı. "
     f"Formu hesaplanabilen (iki takımın da en az 5 iç saha / deplasman maçı olan) maç: {sayi(int(VAR.sum()))}.", ""]

# ---- 1) form gruplarında büro beklentisi ve gerçek
def tablo(baslik, aciklama, gruplar, bek, ger):
    L.extend([f"## {baslik}", "", aciklama, "", "| Grup | Maç | Büronun beklediği | Gerçekte olan | Fark |", "|---|---:|---:|---:|---:|"])
    for ad, m in gruplar:
        m = m & VAR
        if m.sum() < 30: continue
        b, g = bek[m].mean(), ger[m].mean()
        L.append(f"| {ad} | {sayi(int(m.sum()))} | {yz(b)} | {yz(g)} | {('+' if g >= b else '')}{yz(g - b)} |")
    L.append("")

S = FE - FD
tablo("1a) Ev sahibinin kazanması: form farkına göre",
      "Form farkı = ev sahibinin evindeki son 5 maçta maç başına puan eksi deplasmanın deplasmandaki son 5 maçta maç başına puan.",
      [("Deplasman formda çok iyi (≤ −1,5)", S <= -1.5), ("Deplasman iyi (−1,5 … −0,5)", (S > -1.5) & (S <= -0.5)),
       ("Denk (−0,5 … +0,5)", (S > -0.5) & (S < 0.5)), ("Ev sahibi iyi (+0,5 … +1,5)", (S >= 0.5) & (S < 1.5)),
       ("Ev sahibi formda çok iyi (≥ +1,5)", S >= 1.5),
       ("Ev sahibi evde 5'te 5, deplasman dışarıda 5'te 0", (FE == 3) & (FD == 0)),
       ("Ev sahibi evde 5'te 0 puan", FE == 0)], PH, Y1)
GG = (GE + GD) / 2
tablo("1b) 2.5 üst: iki takımın son maçlarındaki gol ortalamasına göre",
      "Gol ortalaması = ev sahibinin evindeki ve deplasmanın deplasmandaki son 5 maçta maç başına toplam gol, ikisinin ortalaması.",
      [("Çok az gollü (< 2,0)", GG < 2.0), ("Az gollü (2,0 … 2,5)", (GG >= 2.0) & (GG < 2.5)), ("Orta (2,5 … 3,0)", (GG >= 2.5) & (GG < 3.0)),
       ("Gollü (3,0 … 3,5)", (GG >= 3.0) & (GG < 3.5)), ("Çok gollü (≥ 3,5)", GG >= 3.5)], PU, YU)

# ---- 2) sitenin yöntemi + form elemesi
gunler = sorted(set(d for d in D if d >= AYIR))
secilen = sorted(random.sample(gunler, min(GUN_SAYISI, len(gunler))))
test = [i for d in secilen for i in range(int(np.searchsorted(D, d, "left")), int(np.searchsorted(D, d, "right"))) if VAR[i]]
print(f"site testi: {len(secilen)} gün, {len(test)} maç", flush=True)


def grup(i, n):
    for t in (0.05, 0.08, 0.12, 0.20, 0.30):
        m = (np.abs(O1[:n] / O1[i] - 1) <= t) & (np.abs(OX[:n] / OX[i] - 1) <= t) & (np.abs(O2[:n] / O2[i] - 1) <= t) & (np.abs(OU[:n] - OU[i]) <= t)
        if m.sum() >= 150: return m
    return m


SB = {k: [] for k in ("ms_site", "ms_form", "ms_buro", "u_site", "u_form", "u_buro")}
boy_site, boy_form, dustu = [], [], 0
for j, i in enumerate(test):
    n = int(np.searchsorted(D, D[i], "left"))
    m = grup(i, n)
    mf = m & (np.abs(FE[:n] - FE[i]) <= 0.6) & (np.abs(FD[:n] - FD[i]) <= 0.6)
    mg = m & (np.abs(GE[:n] - GE[i]) <= 0.6) & (np.abs(GD[:n] - GD[i]) <= 0.6)
    if m.sum() < 50: continue
    boy_site.append(int(m.sum())); boy_form.append(int(mf.sum()))
    if mf.sum() < 30 or mg.sum() < 30: dustu += 1; continue
    for k, yy, pb in ((0, (Y1[i], YX[i], Y2[i]), (PH[i], PX_[i], PA[i])),):
        ps = (Y1[:n][m].mean(), YX[:n][m].mean(), Y2[:n][m].mean())
        pf = (Y1[:n][mf].mean(), YX[:n][mf].mean(), Y2[:n][mf].mean())
        for a, b_, c, y in zip(ps, pf, pb, yy):
            SB["ms_site"].append((a - y) ** 2); SB["ms_form"].append((b_ - y) ** 2); SB["ms_buro"].append((c - y) ** 2)
    SB["u_site"].append((YU[:n][m].mean() - YU[i]) ** 2)
    SB["u_form"].append((YU[:n][mg].mean() - YU[i]) ** 2)
    SB["u_buro"].append((PU[i] - YU[i]) ** 2)
    if j % 500 == 0: print(f"  {j}/{len(test)}", flush=True)
br = {k: float(np.mean(v)) for k, v in SB.items()}
L += ["## 2) Sitenin yöntemine form elemesi eklense", "",
      f"{len(secilen)} rastgele gün (2022/23'ten bugüne). Site yöntemi: 1-X-2 ve 2.5 üst oranı yakın geçmiş maçlar. "
      f"Form eklenmiş hali: bunların içinden iki takımın formu da benzer olanlar (maç başına puan ±0,6; 2.5 üst için gol ortalaması ±0,6).", "",
      f"Ortalama benzer maç sayısı: site yöntemiyle {np.mean(boy_site):.0f}, form elemesiyle {np.mean(boy_form):.0f}. "
      f"Form elemesinden sonra 30 maçtan az kaldığı için kıyasa alınamayan maç: {dustu}.", "",
      "Brier puanı: küçük olan daha isabetli.", "",
      "| Bahis | Site yöntemi | Site + form | Büronun oranı |", "|---|---:|---:|---:|",
      f"| Maç sonucu 1/X/2 | {br['ms_site']:.4f} | {br['ms_form']:.4f} | {br['ms_buro']:.4f} |",
      f"| 2.5 üst | {br['u_site']:.4f} | {br['u_form']:.4f} | {br['u_buro']:.4f} |", ""]

# ---- 3) oran + form modeli: 2022 öncesinden öğren, sonrasında dene
def ogren(X, y, l2=1.0):
    w = np.zeros(X.shape[1])
    for _ in range(60):
        p = 1 / (1 + np.exp(-(X @ w)))
        g = X.T @ (p - y) + l2 * np.r_[0, w[1:]]
        H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.diag(np.r_[0, np.ones(len(w) - 1)])
        a = np.linalg.solve(H, g); w -= a
        if np.abs(a).max() < 1e-9: break
    return w


lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
ON, SO = VAR & (D < AYIR), VAR & (D >= AYIR)


def model(ad, pb, y, ekler, oran):
    F = np.column_stack(ekler)
    mu, sd = F[ON].mean(0), F[ON].std(0) + 1e-9
    X0 = np.column_stack([np.ones(N), lg(pb)])
    X1 = np.column_stack([X0, (F - mu) / sd])
    w0, w1 = ogren(X0[ON], y[ON].astype(float)), ogren(X1[ON], y[ON].astype(float))
    p0, p1 = 1 / (1 + np.exp(-(X0 @ w0))), 1 / (1 + np.exp(-(X1 @ w1)))
    b = lambda p: float(np.mean((p[SO] - y[SO]) ** 2))
    satir = f"| {ad} | {b(pb):.4f} | {b(p0):.4f} | {b(p1):.4f} | {yz((b(p0) - b(p1)) / b(p0))} |"
    oy = []
    for esik in (1.03, 1.06, 1.10):
        for iddaa in (False, True):
            o = oran / IDDAA_PAY if iddaa else oran
            sec = SO & (p1 * o >= esik) & (o >= 1.2)
            k = int(sec.sum())
            don = float((o[sec] * y[sec]).sum()) if k else 0.0
            oy.append(f"| {ad} | model ihtimali × oran ≥ {esik:.2f} | {'iddaa' if iddaa else 'uluslararası'} | {sayi(k)} | {yz(y[sec].mean() if k else 0)} | {('+' if don >= k else '')}{yz((don - k) / k if k else 0)} |")
    return satir, oy


s1, o1 = model("Ev sahibi kazanır (MS 1)", PH, Y1, [FE, FD, TE, TD, FE - FD], O1)
s2, o2 = model("Deplasman kazanır (MS 2)", PA, Y2, [FE, FD, TE, TD, FE - FD], O2)
s3, o3 = model("2.5 üst", PU, YU, [GE, GD, GE + GD], OU)
L += ["## 3) Oran + form modeli", "",
      f"Model {sayi(int(ON.sum()))} maçta (2012 – Haziran 2022) öğrendi, hiç görmediği {sayi(int(SO.sum()))} maçta (Temmuz 2022 – bugün) denendi.", "",
      "| Bahis | Büronun oranı | Model: sadece oran | Model: oran + form | Formun katkısı |", "|---|---:|---:|---:|---:|", s1, s2, s3, "",
      "Formun katkısı: Brier puanındaki iyileşme. %0'a yakınsa form oranın söylediğine bir şey eklemiyor demektir.", "",
      "### Bu modelle oynansaydı", "", "Model, oranın verdiğinden daha yüksek ihtimal gördüğü bahisleri oynar (her bahse 1 birim).", "",
      "| Bahis | Kural | Oran | Bahis sayısı | Tutma oranı | Kâr / zarar |", "|---|---|---|---:|---:|---:|"] + o1 + o2 + o3 + [""]

open(CIKIS, "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
