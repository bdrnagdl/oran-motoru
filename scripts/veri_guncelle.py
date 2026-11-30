"""Geçmiş maç verisini indirir ve iki dosya üretir:
  veri/kapanis_maclar.csv  (kupon motoru için)
  site/maclar.json         (sitedeki arama için)
Ayrıca yaklaşan maç listesini veri/fikstur.txt olarak kaydeder.
Kullanım: python3 scripts/veri_guncelle.py
"""
import io, os, sys, json, time, datetime as dt, urllib.request
import pandas as pd

KOK = "https://www.football-data.co.uk"
ANA = ["E0", "E1", "E2", "E3", "EC", "SC0", "SC1", "SC2", "SC3", "D1", "D2", "I1", "I2", "SP1", "SP2",
       "F1", "F2", "N1", "B1", "P1", "T1", "G1"]
EKSTRA = ["ARG", "AUT", "BRA", "CHN", "DNK", "FIN", "IRL", "JPN", "MEX", "NOR", "POL", "ROU", "RUS", "SWE", "SWZ", "USA"]
ILK_SEZON = 2019   # SADECE Bet365 kapanış oranları kullanılır; football-data bunları 2019/20 sezonundan beri kaydediyor
import numpy as np
UA = {"User-Agent": "Mozilla/5.0 (oran-motoru veri guncelleme)"}


def indir(yol, deneme=4):
    for i in range(deneme):
        try:
            with urllib.request.urlopen(urllib.request.Request(KOK + yol, headers=UA), timeout=60) as r:
                b = r.read()
            for enc in ("utf-8-sig", "latin-1"):
                try:
                    return b.decode(enc)
                except UnicodeDecodeError:
                    pass
        except Exception as e:  # noqa: BLE001
            print(f"  {yol}: {e} (deneme {i + 1})", flush=True)
            time.sleep(5 * (i + 1))
    return None


def oku(txt):
    if not txt or "," not in txt.split("\n", 1)[0]:
        return pd.DataFrame()
    return pd.read_csv(io.StringIO(txt), dtype=str, on_bad_lines="skip")


OU_CIFT = [("B365C>2.5", "B365C<2.5")]   # SADECE Bet365 kapanış 2.5 üst/alt oranı; başka büro ya da maç öncesi oran kullanılmaz


def ust25(d):
    """2.5 üst/alt oranlarından büro payı çıkarılmış 2.5 üst ihtimali (kapanış varsa kapanış, yoksa maç öncesi)."""
    out = pd.Series(np.nan, index=d.index)
    for u, a in OU_CIFT:
        if u not in d or a not in d: continue
        ou, oa = pd.to_numeric(d[u], errors="coerce"), pd.to_numeric(d[a], errors="coerce")
        p = (1 / ou) / (1 / ou + 1 / oa)
        ok = out.isna() & (ou > 1) & (oa > 1)
        out[ok] = p[ok]
    return out.round(3)


def ou_ham(d):
    """Ham 2.5 üst ve 2.5 alt oranları (önce Bet365 kapanış, yoksa Pinnacle kapanış, yoksa ortalama...)."""
    uu, aa = pd.Series(np.nan, index=d.index), pd.Series(np.nan, index=d.index)
    for u, a in OU_CIFT:
        if u not in d or a not in d: continue
        ou, oa = pd.to_numeric(d[u], errors="coerce"), pd.to_numeric(d[a], errors="coerce")
        ok = uu.isna() & (ou > 1) & (oa > 1)
        uu[ok] = ou[ok]; aa[ok] = oa[ok]
    return uu.round(2), aa.round(2)


def sezonlar():
    bugun = dt.date.today()
    son = bugun.year if bugun.month >= 7 else bugun.year - 1
    return [f"{y % 100:02d}{(y + 1) % 100:02d}" for y in range(ILK_SEZON, son + 1)]


def tarih(s):
    s = s.astype(str).str.strip()
    return pd.to_datetime(s, dayfirst=True, errors="coerce", format="mixed").dt.strftime("%Y-%m-%d")


def main():
    os.makedirs("veri", exist_ok=True)
    os.makedirs("site", exist_ok=True)
    parcalar = []
    for s in sezonlar():
        for lg in ANA:
            d = oku(indir(f"/mmz4281/{s}/{lg}.csv"))
            if d.empty or "HomeTeam" not in d:
                continue
            p = pd.DataFrame(dict(src="M", league=lg, season=s, date=tarih(d["Date"]), home=d["HomeTeam"], away=d["AwayTeam"],
                                  fthg=d.get("FTHG"), ftag=d.get("FTAG"), hthg=d.get("HTHG"), htag=d.get("HTAG"),
                                  b365ch=d.get("B365CH"), b365cd=d.get("B365CD"), b365ca=d.get("B365CA"),
                                  psch=d.get("PSCH"), pscd=d.get("PSCD"), psca=d.get("PSCA"), ust25=ust25(d),
                                  ou_u=ou_ham(d)[0], ou_a=ou_ham(d)[1]))
            parcalar.append(p)
        print("sezon", s, "tamam", flush=True)
    for lg in EKSTRA:
        d = oku(indir(f"/new/{lg}.csv"))
        if d.empty or "Home" not in d:
            continue
        yil = pd.to_numeric(d["Season"].astype(str).str[:4], errors="coerce")
        d = d[yil >= ILK_SEZON]
        p = pd.DataFrame(dict(src="X", league=lg + "|" + d["League"].astype(str), season=d["Season"], date=tarih(d["Date"]),
                              home=d["Home"], away=d["Away"], fthg=d.get("HG"), ftag=d.get("AG"), hthg=None, htag=None,
                              b365ch=d.get("B365CH"), b365cd=d.get("B365CD"), b365ca=d.get("B365CA"),
                              psch=d.get("PSCH"), pscd=d.get("PSCD"), psca=d.get("PSCA"), ust25=ust25(d),
                                  ou_u=ou_ham(d)[0], ou_a=ou_ham(d)[1]))
        parcalar.append(p)
    df = pd.concat(parcalar, ignore_index=True)
    for c in ["fthg", "ftag", "hthg", "htag", "b365ch", "b365cd", "b365ca", "psch", "pscd", "psca", "ust25", "ou_u", "ou_a"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["kaynak"] = "B"   # Pinnacle çevirisi kullanılmaz: Bet365 kapanış 1-X-2 oranı olmayan maç aşağıda çıkarılır
    for c in ["home", "away"]:
        df[c] = df[c].astype(str).str.replace(r'[",]', " ", regex=True).str.strip()
    df = df.dropna(subset=["date", "fthg", "ftag", "b365ch", "b365cd", "b365ca"])
    df = df[(df.b365ch > 1) & (df.b365cd > 1) & (df.b365ca > 1)]
    once = len(df)
    df = df[(df.ou_u > 1) & (df.ou_a > 1)]   # 2.5 alt/üst oranı olmayan maç hiç kullanılmaz
    print(f"2.5 alt/üst oranı olmadığı için çıkarılan maç: {once - len(df)}", flush=True)
    df = df.drop_duplicates(subset=["league", "date", "home", "away"]).sort_values(["date", "league"])
    df = df.drop(columns=["psch", "pscd", "psca"])
    if len(df) < 30000:
        sys.exit(f"HATA: beklenenden az maç ({len(df)}); veri indirme sorunlu, eski veri korunuyor.")
    df.to_csv("veri/kapanis_maclar.csv", index=False)

    # sitedeki arama için sade liste
    def n(x):
        return None if pd.isna(x) else int(x)
    d2 = df.sort_values("date", ascending=False)
    satir = [json.dumps([r.date, r.league if r.src == "M" else r.league.split("|")[0], r.home, r.away, n(r.fthg), n(r.ftag),
                         n(r.hthg), n(r.htag), round(r.b365ch, 2), round(r.b365cd, 2), round(r.b365ca, 2),
                         1 if r.kaynak == "P" else 0, None if pd.isna(r.ust25) else round(float(r.ust25), 3),
                         None if pd.isna(r.ou_u) else round(float(r.ou_u), 2), None if pd.isna(r.ou_a) else round(float(r.ou_a), 2)],
                        ensure_ascii=False, separators=(",", ":")) for r in d2.itertuples()]
    with open("site/maclar.json", "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(satir) + "\n]\n")

    # yaklaşan maçlar
    fx = []
    for yol in ["/fixtures.csv"]:   # ek liglerde 2.5 alt/üst oranı yok; onların fikstürü alınmaz
        t = indir(yol)
        if not t:
            sys.exit(f"HATA: {yol} indirilemedi")
        fx.append("### " + yol + "\n" + t)
    with open("veri/fikstur.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(fx))
    yaklasan_yaz(fx)
    print(f"2.5 üst/alt oranı olan maç: {int(df.ust25.notna().sum())}", flush=True)
    print(f"maç sayısı: {len(df)} | büyük lig: {(df.src == 'M').sum()} | Pinnacle'dan çevrilen: {(df.kaynak == 'P').sum()} "
          f"| ilk tarih: {df.date.min()} | son tarih: {df.date.max()}")


def pinnacle_cevir(df):
    """Bet365 kapanışı olmayan maçlarda (çoğu 2019 öncesi) Pinnacle kapanışını Bet365 ölçeğine çevirir.
    Yöntem: Pinnacle oranlarından büro payı çıkarılır (adil ihtimal). Her iki kapanışı da olan maçlarda, adil ihtimale
    göre Bet365'in verdiği oranın ortancası öğrenilir; çevrilen oran Bet365'in kullandığı oran basamağına yuvarlanır.
    Sonuçta 'kaynak' sütunu: B = gerçek Bet365 kapanışı, P = Pinnacle'dan çevrilmiş."""
    B = ["b365ch", "b365cd", "b365ca"]; P = ["psch", "pscd", "psca"]
    b_ok = (df[B] > 1).all(axis=1); p_ok = (df[P] > 1).all(axis=1)
    df["kaynak"] = np.where(b_ok, "B", np.where(p_ok, "P", ""))
    ort = df[b_ok & p_ok]
    print(f"Bet365 kapanışı: {int(b_ok.sum())} | Pinnacle kapanışı: {int(p_ok.sum())} | ikisi birden: {len(ort)}", flush=True)
    if len(ort) < 5000:
        print("uyarı: Pinnacle çevirisi için yeterli ortak maç yok, sadece Bet365 kullanılıyor"); return df
    def adil(d):
        t = 1 / d[P].to_numpy(float); return t / t.sum(axis=1, keepdims=True)
    say = pd.Series(np.concatenate([df.loc[b_ok, c].round(2).to_numpy() for c in B])).value_counts()
    merdiven = np.log(np.array(sorted(v for v, c in say.items() if v > 1 and c >= 30)))
    pa = adil(ort); egri = []
    for i, c in enumerate(B):
        x = pa[:, i]; y = np.log(ort[c].to_numpy(float))
        kes = np.unique(np.quantile(x, np.linspace(0, 1, 201)))
        idx = np.clip(np.searchsorted(kes, x, side="right") - 1, 0, len(kes) - 2)
        g = pd.DataFrame(dict(i=idx, x=x, y=y)).groupby("i").median()
        egri.append((g.x.to_numpy(), g.y.to_numpy()))
    def cevir(d):
        pp = adil(d); out = []
        for i in range(3):
            ly = np.interp(pp[:, i], *egri[i])
            out.append(np.exp(merdiven[np.abs(merdiven[None, :] - ly[:, None]).argmin(axis=1)]))
        return np.stack(out, axis=1)
    # deneme: ikisi birden olan maçlarda çevirinin gerçek Bet365 kapanışını ne kadar tuttuğu
    tah = cevir(ort); ger = ort[B].round(2).to_numpy(float)
    ayni = (np.abs(tah - ger) < 0.005).all(axis=1).mean()
    hata = np.abs(np.log(tah) - np.log(ger)).mean(axis=0)
    print(f"Pinnacle çevirisi denemesi: 3 oranın üçü birden aynı %{ayni*100:.1f} | ortalama sapma 1:%{hata[0]*100:.1f} "
          f"X:%{hata[1]*100:.1f} 2:%{hata[2]*100:.1f}", flush=True)
    sec = (~b_ok) & p_ok
    if sec.any():
        df.loc[sec, B] = cevir(df[sec]).round(2)
    print(f"Pinnacle'dan çevrilen maç: {int(sec.sum())}", flush=True)
    return df


def yaklasan_yaz(fx):
    """Yaklaşan maçların maç öncesi uluslararası 1-X-2 oranlarını site/yaklasan.json'a yazar.
    Satır: [başlama (UTC epoch saniye), ev, deplasman, 1, X, 2]"""
    from zoneinfo import ZoneInfo
    out, simdi = [], dt.datetime.now(dt.timezone.utc).timestamp()
    for blok in fx:
        d = oku(blok.split("\n", 1)[1])
        if d.empty:
            continue
        ev, dep = ("HomeTeam", "AwayTeam") if "HomeTeam" in d else ("Home", "Away")
        for _, r in d.iterrows():
            try:
                o = [round(float(r[c]), 2) for c in ("B365H", "B365D", "B365A")]
                t = dt.datetime.strptime(f"{str(r['Date']).strip()} {str(r['Time']).strip()}", "%d/%m/%Y %H:%M")
            except (KeyError, TypeError, ValueError):
                continue
            t = t.replace(tzinfo=ZoneInfo("Europe/London")).timestamp()
            if all(v > 1 for v in o) and t > simdi - 3 * 3600:
                out.append([int(t), str(r[ev]).strip(), str(r[dep]).strip(), *o])
    out.sort()
    with open("site/yaklasan.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"yaklaşan maç (uluslararası oranlı): {len(out)}")


if __name__ == "__main__":
    main()
