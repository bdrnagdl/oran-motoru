# Başarı testi

29.11.2026 · 400 rastgele gün. 10301 maç (2022/23 sezonundan bugüne). Her maç için sadece o maçtan önce oynanmış 108.835 maçlık veriden hesaplandı.

## Kalibrasyon — Yeni yöntem: 1-X-2 + 2.5 alt/üst eşleşmesi

| Sitenin dediği | Seçim | Ortalama tahmin | Gerçekte tutan |
|---|---:|---:|---:|
| %0–30 | 30.986 | %22.6 | %22.9 |
| %30–50 | 40.946 | %40.8 | %41.0 |
| %50–60 | 25.471 | %54.6 | %54.2 |
| %60–70 | 27.808 | %65.4 | %65.5 |
| %70–80 | 29.813 | %74.3 | %74.1 |
| %80–90 | 8.565 | %83.6 | %82.8 |
| %90–100 | 961 | %92.7 | %93.7 |

## Kalibrasyon — Eski yöntem: sadece 1-X-2

| Sitenin dediği | Seçim | Ortalama tahmin | Gerçekte tutan |
|---|---:|---:|---:|
| %0–30 | 30.778 | %22.8 | %22.9 |
| %30–50 | 41.109 | %41.0 | %41.1 |
| %50–60 | 25.517 | %54.5 | %54.4 |
| %60–70 | 28.497 | %65.6 | %65.4 |
| %70–80 | 30.188 | %74.3 | %74.3 |
| %80–90 | 7.506 | %83.2 | %83.2 |
| %90–100 | 939 | %92.9 | %93.7 |

## Büroyla kıyas (Brier puanı: küçük olan daha isabetli)

| Bahis | Yeni yöntem | Eski yöntem | Büronun oranı |
|---|---:|---:|---:|
| Maç sonucu 1/X/2 | 0.1998 | nan | 0.1993 |
| 2.5 üst | 0.2423 | nan | 0.2414 |

## Kupon simülasyonu — Yeni yöntem, uluslararası oranla

Her gün 1 birim yatırıldı. Sadece maç sonucu ve 2.5 alt/üst bahisleri kullanıldı (geçmişte oranı bilinen bahisler).

| Kupon | Gün | Tutan | Tutma oranı | Sitenin beklediği | Yatırılan | Geri dönen | Kâr / zarar |
|---|---:|---:|---:|---:|---:|---:|---:|
| Banko (≥1,70) | 335 | 133 | %39,7 | %36,8 | 335 | 336.6 | %0,5 |
| Orta (≥3,00) | 335 | 102 | %30,4 | %31,2 | 335 | 332.3 | %-0,8 |
| Sürpriz (≥15,00) | 335 | 20 | %6,0 | %8,6 | 335 | 311.1 | %-7,1 |

## Kupon simülasyonu — Yeni yöntem, iddaa payıyla

Her gün 1 birim yatırıldı. Sadece maç sonucu ve 2.5 alt/üst bahisleri kullanıldı (geçmişte oranı bilinen bahisler).

| Kupon | Gün | Tutan | Tutma oranı | Sitenin beklediği | Yatırılan | Geri dönen | Kâr / zarar |
|---|---:|---:|---:|---:|---:|---:|---:|
| Banko (≥1,70) | 335 | 114 | %34,0 | %33,2 | 335 | 250.6 | %-25,2 |
| Orta (≥3,00) | 335 | 71 | %21,2 | %25,9 | 335 | 222.3 | %-33,6 |
| Sürpriz (≥15,00) | 335 | 15 | %4,5 | %6,8 | 335 | 236.0 | %-29,6 |

## Kupon simülasyonu — Eski yöntem, iddaa payıyla

Her gün 1 birim yatırıldı. Sadece maç sonucu ve 2.5 alt/üst bahisleri kullanıldı (geçmişte oranı bilinen bahisler).

| Kupon | Gün | Tutan | Tutma oranı | Sitenin beklediği | Yatırılan | Geri dönen | Kâr / zarar |
|---|---:|---:|---:|---:|---:|---:|---:|
| Banko (≥1,70) | 335 | 106 | %31,6 | %32,4 | 335 | 242.6 | %-27,6 |
| Orta (≥3,00) | 335 | 73 | %21,8 | %26,4 | 335 | 231.8 | %-30,8 |
| Sürpriz (≥15,00) | 335 | 15 | %4,5 | %7,1 | 335 | 235.6 | %-29,7 |
