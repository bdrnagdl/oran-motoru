"""Kenar testleri: oran nerede sistematik olarak yanılıyor?
Her test aynı kuralla yapılır: 2012 – Haziran 2022 arasında bulunur (ÖĞREN), Temmuz 2022 – bugün arasında hiç
görülmemiş maçlarda denenir (DENE). Sadece iki dönemde de tutan sonuç gerçek sayılır.
Ham veri football-data.co.uk'tan bu betik içinde indirilir (açılış/kapanış, Pinnacle, piyasanın en yüksek oranı).

T1  Oran aralığı: hangi oran aralığındaki bahisler daha az kaybettiriyor? (sürpriz yanılgısı)
T2  Lig × bahis: bazı liglerde belirli bir sonuç sistematik olarak yanlış fiyatlanıyor mu?
T3  Sezon dönemi: sezonun ilk ve son 4 haftasında oranlar daha mı az isabetli?
T4  Yumuşak büro – keskin büro: bir büronun oranı Pinnacle'ın adil oranından yüksekse o bahis kazandırıyor mu?
T5  Erken mi geç mi: maç haftası başındaki oranla mı, kapanışla mı oynamak daha iyi?
Kullanım: python3 scripts/kenar_testi.py test/kenar_sonuc.md
"""
import io, sys, time, datetime as dt, urllib.request
import numpy as np
import pandas as pd

CIKIS = sys.argv[1]
AYIR = pd.Timestamp("2022-07-01")
LIG = ["E0", "E1", "E2", "E3", "EC", "SC0", "SC1", "SC2", "SC3", "D1", "D2", "I1", "I2", "SP1", "SP2",
       "F1", "F2", "N1", "B1", "P1", "T1", "G1"]
UA = {"User-Agent": "Mozilla/5.0 (oran-motoru kenar testi)"}


def indir(yol):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request("https://www.football-data.co.uk" + yol, headers=UA), timeout=60) as r:
                b = r.read()
            for enc in ("utf-8-sig", "latin-1"):
                try: return b.decode(enc)
                except UnicodeDecodeError: pass
        except Exception as e:  # noqa: BLE001
            print(yol, e, flush=True); time.sleep(5 * (i + 1))
    return None


bugun = dt.date.today(); son = bugun.year if bugun.month >= 7 else bugun.year - 1
parca = []
for y in range(2012, son + 1):
    s = f"{y % 100:02d}{(y + 1) % 100:02d}"
    for lg in LIG:
        t = indir(f"/mmz4281/{s}/{lg}.csv")
        if not t or "," not in t.split("\n", 1)[0]: continue
        d = pd.read_csv(io.StringIO(t), dtype=str, on_bad_lines="skip")
        if "HomeTeam" not in d: continue
        d["lig"], d["sezon"] = lg, s
        parca.append(d)
    print("sezon", s, flush=True)
df = pd.concat(parca, ignore_index=True)
df["tarih"] = pd.to_datetime(df.Date.astype(str).str.strip(), dayfirst=True, errors="coerce", format="mixed")
SAY = ["FTHG", "FTAG", "B365H", "B365D", "B365A", "B365CH", "B365CD", "B365CA", "PSH", "PSD", "PSA", "PSCH", "PSCD", "PSCA",
       "MaxH", "MaxD", "MaxA", "MaxCH", "MaxCD", "MaxCA", "BbMxH", "BbMxD", "BbMxA",
       "B365>2.5", "B365<2.5", "B365C>2.5", "B365C<2.5", "P>2.5", "P<2.5", "PC>2.5", "PC<2.5",
       "Max>2.5", "Max<2.5", "MaxC>2.5", "MaxC<2.5", "BbMx>2.5", "BbMx<2.5"]
for c in SAY:
    df[c] = pd.to_numeric(df[c], errors="coerce") if c in df else np.nan
df = df.dropna(subset=["tarih", "FTHG", "FTAG"]).reset_index(drop=True)
print("maç:", len(df), flush=True)


def ilk(*cs):
    out = pd.Series(np.nan, index=df.index)
    for c in cs: out = out.fillna(df[c].where(df[c] > 1))
    return out.to_numpy(float)


G1, G2 = df.FTHG.to_numpy(float), df.FTAG.to_numpy(float)
KAZ = {"1": G1 > G2, "X": G1 == G2, "2": G1 < G2, "2.5 üst": G1 + G2 > 2.5, "2.5 alt": G1 + G2 < 2.5}
# oran setleri: (1, X, 2, üst, alt)
SET = {
    "pin_kap": [ilk("PSCH"), ilk("PSCD"), ilk("PSCA"), ilk("PC>2.5", "P>2.5"), ilk("PC<2.5", "P<2.5")],      # Pinnacle kapanış (keskin)
    "pin_erk": [ilk("PSH"), ilk("PSD"), ilk("PSA"), ilk("P>2.5"), ilk("P<2.5")],                           # Pinnacle maç haftası başı
    "b365_kap": [ilk("B365CH"), ilk("B365CD"), ilk("B365CA"), ilk("B365C>2.5"), ilk("B365C<2.5")],
    "b365_erk": [ilk("B365H"), ilk("B365D"), ilk("B365A"), ilk("B365>2.5"), ilk("B365<2.5")],
    "max_kap": [ilk("MaxCH"), ilk("MaxCD"), ilk("MaxCA"), ilk("MaxC>2.5"), ilk("MaxC<2.5")],
    "max_erk": [ilk("MaxH", "BbMxH"), ilk("MaxD", "BbMxD"), ilk("MaxA", "BbMxA"), ilk("Max>2.5", "BbMx>2.5"), ilk("Max<2.5", "BbMx<2.5")],
}
SON = list(KAZ)


def adil(ad):
    """Pinnacle'ın payı çıkarılmış ihtimalleri: 1-X-2 kendi içinde, alt/üst kendi içinde."""
    o = SET[ad]; a = 1 / np.column_stack(o[:3]); b = 1 / np.column_stack(o[3:])
    return np.column_stack([a / a.sum(1, keepdims=True), b / b.sum(1, keepdims=True)])


P_KAP, P_ERK = adil("pin_kap"), adil("pin_erk")
TR = (df.tarih < AYIR).to_numpy(); TE = ~TR
yz = lambda v: "–" if v is None or not np.isfinite(v) else (("+" if v >= 0 else "") + f"%{v * 100:.1f}").replace(".", ",")
sayi = lambda v: f"{int(v):,}".replace(",", ".")


def roi(m, oran, kaz):
    m = m & np.isfinite(oran) & (oran > 1)
    n = int(m.sum())
    if n == 0: return 0, np.nan, np.nan
    kar = np.where(kaz[m], oran[m] - 1, -1.0)
    t = kar.mean() / (kar.std(ddof=1) / np.sqrt(n)) if n > 1 and kar.std() > 0 else 0.0
    return n, float(kar.mean()), float(t)


L = ["# Kenar testleri: oran nerede yanılıyor?", "",
     f"{dt.date.today():%d.%m.%Y} · {sayi(len(df))} maç, 22 lig, 2012/13'ten bugüne. ÖĞREN = 2012 – Haziran 2022, DENE = Temmuz 2022 – bugün "
     f"(model bu maçları hiç görmedi). Kâr/zarar: her bahse 1 birim yatırılsaydı yüzde kaç kazanılır/kaybedilir. "
     f"t değeri: sonucun şans olma ihtimalini gösterir; 2'nin üstü 'muhtemelen şans değil' demektir.", ""]

# ---- T1 oran aralığı
BANT = [(1.0, 1.5), (1.5, 2.0), (2.0, 3.0), (3.0, 5.0), (5.0, 8.0), (8.0, 15.0), (15.0, 1000)]
L += ["## T1 · Oran aralığına göre kâr/zarar (Pinnacle kapanışıyla oynansaydı)", "",
      "Pinnacle'ın payı çok düşük; burada zarar ne kadar azsa o aralık o kadar 'doğru' fiyatlanmış demektir. Bütün aralıklarda aynı olmalı; "
      "fark varsa sistematik bir yanılgı var.", "",
      "| Bahis | Oran aralığı | ÖĞREN maç | ÖĞREN kâr | DENE maç | DENE kâr | DENE t |", "|---|---|---:|---:|---:|---:|---:|"]
T1_bul = []
for k, s in enumerate(SON):
    o = SET["pin_kap"][k]
    for a, b in BANT:
        m = (o >= a) & (o < b)
        n1, r1, _ = roi(m & TR, o, KAZ[s]); n2, r2, t2 = roi(m & TE, o, KAZ[s])
        if n1 < 300: continue
        L.append(f"| {s} | {a:.2f} – {'…' if b > 100 else f'{b:.2f}'} | {sayi(n1)} | {yz(r1)} | {sayi(n2)} | {yz(r2)} | {t2:.1f} |")
        if r1 > 0 and r2 > 0: T1_bul.append(f"{s} {a:.2f}–{b:.2f}: ÖĞREN {yz(r1)}, DENE {yz(r2)}")
L += ["", "İki dönemde de kârlı aralık: " + ("; ".join(T1_bul) if T1_bul else "**yok**"), ""]

# ---- T2 lig × bahis
L += ["## T2 · Lig × bahis (Pinnacle kapanışıyla)", "",
      "ÖĞREN döneminde belirgin şekilde kârlı (t ≥ 2) çıkan lig/bahis çiftleri, DENE döneminde de kârlı mı?", "",
      "| Lig | Bahis | ÖĞREN maç | ÖĞREN kâr | ÖĞREN t | DENE maç | DENE kâr | DENE t |", "|---|---|---:|---:|---:|---:|---:|---:|"]
LG = df.lig.to_numpy(); secilen, toplam_dene = [], []
cift = 0
for lg in LIG:
    for k, s in enumerate(SON):
        o = SET["pin_kap"][k]; m = LG == lg
        n1, r1, t1 = roi(m & TR, o, KAZ[s]); cift += 1
        if n1 < 300 or t1 < 2: continue
        n2, r2, t2 = roi(m & TE, o, KAZ[s])
        L.append(f"| {lg} | {s} | {sayi(n1)} | {yz(r1)} | {t1:.1f} | {sayi(n2)} | {yz(r2)} | {t2:.1f} |")
        secilen.append((lg, k))
if secilen:
    mm = np.zeros(len(df), bool); kar = []
    for lg, k in secilen:
        m = (LG == lg) & TE & np.isfinite(SET["pin_kap"][k])
        kar.append(np.where(KAZ[SON[k]][m], SET["pin_kap"][k][m] - 1, -1.0))
    kar = np.concatenate(kar)
    L += ["", f"{cift} çift tarandı, {len(secilen)} tanesi ÖĞREN döneminde 'kârlı' göründü. Hepsi birlikte DENE döneminde: "
          f"{sayi(len(kar))} bahis, kâr {yz(kar.mean())}, t {kar.mean() / (kar.std() / np.sqrt(len(kar))):.1f}.", ""]
else:
    L += ["", f"{cift} çift tarandı, ÖĞREN döneminde belirgin kârlı çift çıkmadı.", ""]

# ---- T3 sezon dönemi
bas = df.groupby(["lig", "sezon"]).tarih.transform("min"); bit = df.groupby(["lig", "sezon"]).tarih.transform("max")
ILK4 = ((df.tarih - bas).dt.days <= 28).to_numpy(); SON4 = ((bit - df.tarih).dt.days <= 28).to_numpy()
ORTA = ~ILK4 & ~SON4
L += ["## T3 · Sezon dönemi (Pinnacle kapanışıyla)", "",
      "Oranın isabeti: Brier puanı (küçük = isabetli). Kâr/zarar: Pinnacle kapanışıyla.", "",
      "| Dönem | Bahis | ÖĞREN maç | ÖĞREN kâr | DENE maç | DENE kâr | DENE t |", "|---|---|---:|---:|---:|---:|---:|"]
T3_bul = []
for ad, M in (("Sezonun ilk 4 haftası", ILK4), ("Sezon ortası", ORTA), ("Sezonun son 4 haftası", SON4)):
    for k, s in enumerate(SON):
        o = SET["pin_kap"][k]
        n1, r1, _ = roi(M & TR, o, KAZ[s]); n2, r2, t2 = roi(M & TE, o, KAZ[s])
        L.append(f"| {ad} | {s} | {sayi(n1)} | {yz(r1)} | {sayi(n2)} | {yz(r2)} | {t2:.1f} |")
        if r1 > 0 and r2 > 0: T3_bul.append(f"{ad} {s}")
L += ["", "İki dönemde de kârlı: " + (", ".join(T3_bul) if T3_bul else "**yok**"), ""]

# ---- T4 yumuşak büro > keskin büronun adil oranı
L += ["## T4 · Bir büronun oranı Pinnacle'ın adil oranından yüksekse", "",
      "Kural: oran × Pinnacle'ın payı çıkarılmış ihtimali ≥ eşik ise o bahis o oranla oynanır. "
      "Bet365 tek bir 'yumuşak' büro (iddaa'ya benzer); 'En yüksek oran' piyasadaki bütün büroların en iyisi.", "",
      "| Hangi oranla | Ne zaman | Eşik | ÖĞREN bahis | ÖĞREN kâr | DENE bahis | DENE kâr | DENE t |", "|---|---|---:|---:|---:|---:|---:|---:|"]
T4_bul = []
for ad, ok, P in (("Bet365", "b365_kap", P_KAP), ("Bet365", "b365_erk", P_ERK), ("En yüksek oran", "max_kap", P_KAP), ("En yüksek oran", "max_erk", P_ERK)):
    for e in (1.00, 1.02, 1.05, 1.10):
        sat = [[], []]
        for k, s in enumerate(SON):
            o = SET[ok][k]; p = P[:, k]
            m = np.isfinite(o) & np.isfinite(p) & (o * p >= e) & (o <= 15)
            for j, D in enumerate((TR, TE)):
                mm = m & D
                sat[j].append(np.where(KAZ[s][mm], o[mm] - 1, -1.0))
        a, b = np.concatenate(sat[0]), np.concatenate(sat[1])
        r = lambda x: (len(x), x.mean() if len(x) else np.nan, x.mean() / (x.std() / np.sqrt(len(x))) if len(x) > 1 and x.std() > 0 else 0)
        n1, r1, _ = r(a); n2, r2, t2 = r(b)
        L.append(f"| {ad} | {'kapanış' if 'kap' in ok else 'hafta başı'} | {e:.2f} | {sayi(n1)} | {yz(r1)} | {sayi(n2)} | {yz(r2)} | {t2:.1f} |")
        if n2 >= 200 and r2 > 0 and (n1 < 200 or r1 > 0): T4_bul.append(f"{ad} ({'kapanış' if 'kap' in ok else 'hafta başı'}, eşik {e:.2f}): DENE {yz(r2)}, {sayi(n2)} bahis")
L += ["", "Kârlı çıkanlar: " + ("; ".join(T4_bul) if T4_bul else "**yok**"), ""]

# ---- T5 erken mi geç mi
L += ["## T5 · Hafta başı oranıyla mı, kapanışla mı oynamalı? (Bet365, aynı maçlar)", "",
      "Hem hafta başı hem kapanış oranı olan maçlarda, her sonucu iki ayrı zamanda oynasaydık. Oran aralığı kapanış oranına göre.", "",
      "| Bahis | Oran aralığı | Maç | Hafta başı kâr | Kapanış kâr | Fark |", "|---|---|---:|---:|---:|---:|"]
for k, s in enumerate(SON):
    oe, ok_ = SET["b365_erk"][k], SET["b365_kap"][k]
    for a, b in ((1.0, 2.0), (2.0, 4.0), (4.0, 1000)):
        m = np.isfinite(oe) & np.isfinite(ok_) & (ok_ >= a) & (ok_ < b)
        n, re, _ = roi(m, oe, KAZ[s]); _, rk, _ = roi(m, ok_, KAZ[s])
        if n < 300: continue
        L.append(f"| {s} | {a:.1f} – {'…' if b > 100 else f'{b:.1f}'} | {sayi(n)} | {yz(re)} | {yz(rk)} | {yz(re - rk)} |")
L += [""]

open(CIKIS, "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))
