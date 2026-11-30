# Form testi: son 5 maç başarıyı artırır mı?

30.11.2026 · 109.000 maçlık veri. Her maçın formu sadece o maçtan önceki maçlardan hesaplandı. Formu hesaplanabilen (iki takımın da en az 5 iç saha / deplasman maçı olan) maç: 104.761.

## 1a) Ev sahibinin kazanması: form farkına göre

Form farkı = ev sahibinin evindeki son 5 maçta maç başına puan eksi deplasmanın deplasmandaki son 5 maçta maç başına puan.

| Grup | Maç | Büronun beklediği | Gerçekte olan | Fark |
|---|---:|---:|---:|---:|
| Deplasman formda çok iyi (≤ −1,5) | 2.177 | %23,8 | %23,2 | %-0,5 |
| Deplasman iyi (−1,5 … −0,5) | 15.071 | %32,2 | %32,5 | +%0,3 |
| Denk (−0,5 … +0,5) | 38.455 | %40,0 | %40,0 | %-0,1 |
| Ev sahibi iyi (+0,5 … +1,5) | 36.688 | %48,0 | %48,1 | +%0,1 |
| Ev sahibi formda çok iyi (≥ +1,5) | 12.370 | %58,1 | %59,2 | +%1,2 |
| Ev sahibi evde 5'te 5, deplasman dışarıda 5'te 0 | 83 | %72,6 | %71,1 | %-1,5 |
| Ev sahibi evde 5'te 0 puan | 635 | %31,3 | %30,1 | %-1,2 |

## 1b) 2.5 üst: iki takımın son maçlarındaki gol ortalamasına göre

Gol ortalaması = ev sahibinin evindeki ve deplasmanın deplasmandaki son 5 maçta maç başına toplam gol, ikisinin ortalaması.

| Grup | Maç | Büronun beklediği | Gerçekte olan | Fark |
|---|---:|---:|---:|---:|
| Çok az gollü (< 2,0) | 11.025 | %43,5 | %43,3 | %-0,3 |
| Az gollü (2,0 … 2,5) | 28.142 | %46,7 | %47,1 | +%0,4 |
| Orta (2,5 … 3,0) | 34.579 | %49,8 | %49,8 | %-0,1 |
| Gollü (3,0 … 3,5) | 21.318 | %53,2 | %53,6 | +%0,3 |
| Çok gollü (≥ 3,5) | 9.697 | %57,6 | %58,5 | +%0,9 |

## 2) Sitenin yöntemine form elemesi eklense

300 rastgele gün (2022/23'ten bugüne). Site yöntemi: 1-X-2 ve 2.5 üst oranı yakın geçmiş maçlar. Form eklenmiş hali: bunların içinden iki takımın formu da benzer olanlar (maç başına puan ±0,6; 2.5 üst için gol ortalaması ±0,6).

Ortalama benzer maç sayısı: site yöntemiyle 440, form elemesiyle 107. Form elemesinden sonra 30 maçtan az kaldığı için kıyasa alınamayan maç: 2619.

Brier puanı: küçük olan daha isabetli.

| Bahis | Site yöntemi | Site + form | Büronun oranı |
|---|---:|---:|---:|
| Maç sonucu 1/X/2 | 0.1993 | 0.2008 | 0.1991 |
| 2.5 üst | 0.2433 | 0.2453 | 0.2420 |

## 3) Oran + form modeli

Model 71.571 maçta (2012 – Haziran 2022) öğrendi, hiç görmediği 33.190 maçta (Temmuz 2022 – bugün) denendi.

| Bahis | Büronun oranı | Model: sadece oran | Model: oran + form | Formun katkısı |
|---|---:|---:|---:|---:|
| Ev sahibi kazanır (MS 1) | 0.2168 | 0.2165 | 0.2165 | %0,0 |
| Deplasman kazanır (MS 2) | 0.1878 | 0.1876 | 0.1876 | %0,0 |
| 2.5 üst | 0.2406 | 0.2405 | 0.2405 | %0,0 |

Formun katkısı: Brier puanındaki iyileşme. %0'a yakınsa form oranın söylediğine bir şey eklemiyor demektir.

### Bu modelle oynansaydı

Model, oranın verdiğinden daha yüksek ihtimal gördüğü bahisleri oynar (her bahse 1 birim).

| Bahis | Kural | Oran | Bahis sayısı | Tutma oranı | Kâr / zarar |
|---|---|---|---:|---:|---:|
| Ev sahibi kazanır (MS 1) | model ihtimali × oran ≥ 1.03 | uluslararası | 0 | %0,0 | +%0,0 |
| Ev sahibi kazanır (MS 1) | model ihtimali × oran ≥ 1.03 | iddaa | 0 | %0,0 | +%0,0 |
| Ev sahibi kazanır (MS 1) | model ihtimali × oran ≥ 1.06 | uluslararası | 0 | %0,0 | +%0,0 |
| Ev sahibi kazanır (MS 1) | model ihtimali × oran ≥ 1.06 | iddaa | 0 | %0,0 | +%0,0 |
| Ev sahibi kazanır (MS 1) | model ihtimali × oran ≥ 1.10 | uluslararası | 0 | %0,0 | +%0,0 |
| Ev sahibi kazanır (MS 1) | model ihtimali × oran ≥ 1.10 | iddaa | 0 | %0,0 | +%0,0 |
| Deplasman kazanır (MS 2) | model ihtimali × oran ≥ 1.03 | uluslararası | 29 | %44,8 | %-9,6 |
| Deplasman kazanır (MS 2) | model ihtimali × oran ≥ 1.03 | iddaa | 0 | %0,0 | +%0,0 |
| Deplasman kazanır (MS 2) | model ihtimali × oran ≥ 1.06 | uluslararası | 0 | %0,0 | +%0,0 |
| Deplasman kazanır (MS 2) | model ihtimali × oran ≥ 1.06 | iddaa | 0 | %0,0 | +%0,0 |
| Deplasman kazanır (MS 2) | model ihtimali × oran ≥ 1.10 | uluslararası | 0 | %0,0 | +%0,0 |
| Deplasman kazanır (MS 2) | model ihtimali × oran ≥ 1.10 | iddaa | 0 | %0,0 | +%0,0 |
| 2.5 üst | model ihtimali × oran ≥ 1.03 | uluslararası | 7 | %42,9 | +%4,7 |
| 2.5 üst | model ihtimali × oran ≥ 1.03 | iddaa | 0 | %0,0 | +%0,0 |
| 2.5 üst | model ihtimali × oran ≥ 1.06 | uluslararası | 3 | %33,3 | %-42,3 |
| 2.5 üst | model ihtimali × oran ≥ 1.06 | iddaa | 0 | %0,0 | +%0,0 |
| 2.5 üst | model ihtimali × oran ≥ 1.10 | uluslararası | 0 | %0,0 | +%0,0 |
| 2.5 üst | model ihtimali × oran ≥ 1.10 | iddaa | 0 | %0,0 | +%0,0 |
