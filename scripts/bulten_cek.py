"""Uygun maçların yasal bahis bültenindeki oranlarını çeker.
Kullanım: python3 scripts/bulten_cek.py veri/uygun.json veri/bulten.json
"""
import sys, json, time, re, unicodedata, datetime as dt, urllib.request

B = "https://sportsbookv2.iddaa.com/sportsbook/"
UA = {"User-Agent": "Mozilla/5.0 (oran-motoru)", "Accept": "application/json"}
ALIAS = {"man united": "manchester united", "man city": "manchester city", "ath bilbao": "athletic bilbao",
         "ath madrid": "atletico madrid", "ein frankfurt": "eintracht frankfurt", "sheffield weds": "sheffield wednesday",
         "peterboro": "peterborough", "bristol rvs": "bristol rovers", "milton keynes dons": "mk dons", "psv eindhoven": "psv",
         "paris sg": "paris saint germain", "sociedad b": "real sociedad b", "holstein kiel": "kiel", "inter": "inter milan",
         "vallecano": "rayo vallecano", "dundee united": "dundee utd", "fc koln": "koln", "qpr": "queens park rangers",
         "nott m forest": "nottingham forest", "wolves": "wolverhampton", "m gladbach": "monchengladbach",
         "sp lisbon": "sporting", "sp braga": "braga", "sociedad": "real sociedad", "for sittard": "fortuna sittard",
         "st gilloise": "union saint gilloise", "celta": "celta vigo"}
STOP = r"\b(fc|cf|sc|sk|ac|afc|as|ss|us|cd|ud|sd|rc|fk|if|bk|club|de|the|calcio)\b"


def al(url, deneme=3):
    for i in range(deneme):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"  {url}: {e}", flush=True)
            time.sleep(3 * (i + 1))
    return None


def norm(s):
    s = unicodedata.normalize("NFD", s.lower().replace("ı", "i"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(STOP, " ", s)
    return re.sub(r"\s+", " ", s).strip()


def benzer(a, b):
    a = ALIAS.get(norm(a), norm(a)); b = norm(b)
    if a == b: return 1.0
    if a and b and (a in b or b in a): return 0.9
    A = {w for w in a.split() if len(w) > 2}; Bs = {w for w in b.split() if len(w) > 2}
    if not A: return 0.0
    c = sum(1 for w in A if w in Bs or any(x.startswith(w[:5]) or w.startswith(x[:5]) for x in Bs))
    return c / max(len(A), len(Bs))


# Bizim 22 ligin bültendeki adları. Adı bilinmeyen ya da değişen ligler, takımlarına bakılarak tanınır
# (son bir yıldaki takımlarımızın en az %60'ı o ligde oynuyorsa). Kupa, amatör, gençler ve kadın ligleri hiç alınmaz.
HARIC = re.compile(r"Kupa|Amatör|U\d\d|Kadın|Haftalık|Hazırlık|Rezerv|Play.?off", re.I)
LIG_RE = [(r"^İngiltere Premier Lig$", "E0"), (r"^İngiltere Championship$", "E1"), (r"^İngiltere 1\. Lig$", "E2"),
          (r"^İngiltere 2\. Lig$", "E3"), (r"^İngiltere (Ulusal|National) Lig", "EC"), (r"^İskoçya Premiership", "SC0"),
          (r"^İskoçya Championship", "SC1"), (r"^İskoçya 1\. Lig", "SC2"), (r"^İskoçya 2\. Lig", "SC3"),
          (r"^Almanya Bundesliga$", "D1"), (r"^Almanya (2\. Bundesliga|Bundesliga 2)$", "D2"), (r"^İtalya Serie A$", "I1"),
          (r"^İtalya Serie B$", "I2"), (r"^İspanya La Liga$", "SP1"), (r"^İspanya (La Liga 2|LaLiga 2|Segunda)", "SP2"),
          (r"^Fransa Ligue 1$", "F1"), (r"^Fransa Ligue 2$", "F2"), (r"^Hollanda Eredivisie$", "N1"),
          (r"^Belçika (Pro Lig|Jupiler)", "B1"), (r"^Türkiye Süper Lig$", "T1"), (r"^Yunanistan Süper Lig", "G1")]


def takimlar(yol="veri/kapanis_maclar.csv"):
    """Son bir yılda her ligde oynayan takımlar (sadeleştirilmiş adlarıyla)."""
    import csv
    sinir = (dt.date.today() - dt.timedelta(days=365)).isoformat(); T = {}
    try:
        with open(yol, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r.get("src") == "M" and r.get("date", "") >= sinir:
                    for t in (r["home"], r["away"]):
                        n = norm(t); T.setdefault(r["league"], set()).add(ALIAS.get(n, n))
    except OSError:
        pass
    return T


def lig_bul(ad, evler, T):
    if HARIC.search(ad): return None
    for desen, kod in LIG_RE:
        if re.match(desen, ad): return kod
    tk = [norm(e["hn"]) for e in evler] + [norm(e["an"]) for e in evler]
    if len(evler) < 2: return None
    en, es = None, 0.0
    for lg, S in T.items():
        k = sum(1 for t in tk if any(x == t or (len(t) > 3 and len(x) > 3 and (t in x or x in t)) for x in S)) / len(tk)
        if k > es: en, es = lg, k
    return en if es >= 0.6 else None


def oranlar(d):
    """Maçtaki bütün bahis seçeneklerini ham haliyle döndürür: [anahtar, çizgi, seçenek adı, oran, MBS]."""
    out = []
    for m in d.get("m", []):
        key, sov, mb = f"{m.get('t')}_{m.get('st')}", m.get("sov"), m.get("mbc", 1)
        for x in m.get("o", []):
            v = x.get("odd")
            if v and v > 1:
                out.append([key, sov, x.get("n"), v, mb])
    return out


def main(giris, cikis):
    uygun = json.load(open(giris, encoding="utf-8"))
    ev = (al(B + "events?st=1&type=0&version=0") or {}).get("data", {}).get("events", [])
    ev = [e for e in ev if e.get("sid") == 1]
    print(f"bültende futbol maçı: {len(ev)}")
    out, yok = [], []
    for u in uygun:
        t = dt.datetime.fromisoformat(u["utc"]).replace(tzinfo=dt.timezone.utc).timestamp()
        best, bs = None, 0
        for e in ev:
            if abs(e["d"] - t) > 5400: continue
            sc = benzer(u["ev"], e["hn"]) + benzer(u["dep"], e["an"])
            if sc > bs: best, bs = e, sc
        if not best or bs < 1.1:
            yok.append(f"{u['ev']} - {u['dep']}"); continue
        d = (al(B + f"event/{best['i']}") or {}).get("data")
        if not d: yok.append(f"{u['ev']} - {u['dep']}"); continue
        o = oranlar(d)
        out.append(dict(id=best["i"], fd_ev=u["ev"], fd_dep=u["dep"], idd_ev=best["hn"], idd_dep=best["an"], mbc=best.get("mbc", 1),
                        secenekler=o, benzerlik=round(bs, 2)))
        print(f"  {u['ev']} - {u['dep']}  =>  {best['hn']} - {best['an']} ({bs:.2f}), {len(o)} oran", flush=True)
        time.sleep(0.4)
    # Fikstür dosyası bazen geç güncelleniyor (özellikle hafta içi maçlar). Bu yüzden bizim liglerimizin maçları ile
    # UEFA Şampiyonlar Ligi, Avrupa Ligi ve Konferans Ligi maçları doğrudan bültenden de alınır.
    cm = (al(B + "competitions") or {}).get("data", [])
    simdi = time.time()
    yakin = [e for e in ev if simdi < e["d"] < simdi + 3 * 86400]
    T = takimlar(); kod = {}
    for c in cm:
        n = c.get("n", "")
        if re.match(r"^UEFA (Şampiyonlar Ligi|Avrupa Ligi|Avrupa Konferans Ligi)", n): kod[c["i"]] = n; continue
        k = lig_bul(n, [e for e in yakin if e.get("ci") == c["i"]], T)
        if k: kod[c["i"]] = k
    print("bültenden tanınan ligler:", sorted({(c.get("n"), kod[c["i"]]) for c in cm if c["i"] in kod}), flush=True)
    try:
        json.dump({str(i): k for i, k in kod.items()}, open("site/ligler.json", "w", encoding="utf-8"), ensure_ascii=False)
    except OSError:
        pass
    var = {x["id"] for x in out}
    for e in yakin:
        if e.get("ci") not in kod or e["i"] in var: continue
        d = (al(B + f"event/{e['i']}") or {}).get("data")
        if not d: continue
        o = oranlar(d)
        out.append(dict(id=e["i"], fd_ev=e["hn"], fd_dep=e["an"], idd_ev=e["hn"], idd_dep=e["an"], mbc=e.get("mbc", 1),
                        secenekler=o, benzerlik=0, uefa=kod[e["ci"]], t=e["d"]))
        print(f"  bültenden: {e['hn']} - {e['an']} ({kod[e['ci']]}), {len(o)} oran", flush=True)
        time.sleep(0.4)
    json.dump(out, open(cikis, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"bulunan: {len(out)} | bulunamayan: {yok}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
