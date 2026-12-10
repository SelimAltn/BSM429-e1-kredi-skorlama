# Aşama 4 — Gözetimsiz Analiz

## Yapılan işler
- **Power BI için veri dosyası hazırlandı (09.12.2026):** `powerbi/powerbi_veri.csv` (1000 satır; üretici betik `powerbi/powerbi_veri_hazirla.py`). Kodlar Türkçe etiketlere çevrildi; `kotu` (1 = kötü, 0 = iyi) ve `sure_grubu` (≤ 12 · 13–24 · 25–36 · > 36 ay) sütunları eklendi. Pivot boyutlarındaki etiketlerin başına sıra numarası konuldu (Power BI metni alfabetik sıraladığı için doğal sırayı korumak amacıyla). Dosya yalnızca betimleyici analiz içindir; modele girdi değildir.
- **Kontrol tablosu (Python, tüm veri)** — kötü oranı (%), parantez içinde kişi sayısı:

| Hesap durumu ↓ / Süre → | ≤ 12 ay | 13–24 ay | 25–36 ay | > 36 ay | Toplam |
|---|---|---|---|---|---|
| < 0 DM | 35,9 (92) | 50,8 (118) | 57,9 (38) | 76,9 (26) | 49,3 (274) |
| 0–200 DM | 29,7 (91) | 34,7 (98) | 52,3 (44) | 58,3 (36) | 39,0 (269) |
| ≥ 200 DM / maaş | 16,7 (30) | 29,2 (24) | 28,6 (7) | 0,0 (2) | 22,2 (63) |
| hesap yok | 7,5 (146) | 12,3 (171) | 18,5 (54) | 17,4 (23) | 11,7 (394) |
| Toplam | 21,2 (359) | 29,7 (411) | 39,9 (143) | 51,7 (87) | 30,0 (1000) |
- **Power BI raporu kuruldu ve kaydedildi (09.12.2026):** `powerbi/BSM429_e1_OLAP.pbix`.
  - Veri kaynağı: `powerbi/powerbi_veri.csv` (1000 satır).
  - Ölçüler (DAX):
    - `Kişi Sayısı = COUNTROWS(powerbi_veri)`
    - `Kötü Sayısı = SUM(powerbi_veri[kotu])`
    - `Kötü Oranı = DIVIDE([Kötü Sayısı], [Kişi Sayısı])` (yüzde, bir ondalık)
  - Matris: satırlar `hesap_durumu`, sütunlar `sure_grubu`, değerler `Kötü Oranı` ve `Kişi Sayısı`; satır ve sütun toplamları açık. Başlık: "Kötü kredi oranı — hesap durumu × kredi süresi".
  - Koşullu biçimlendirme: `Kötü Oranı` hücrelerinde yeşil (en düşük) → sarı → kırmızı (en yüksek) renk geçişi; boş hücreler (o kesişimde hiç başvuru yok) renklendirilmez.
  - Dilimleyici: `amac` ("Kredi amacı").
  - Matristeki tüm sayılar Python kontrol tablosuyla birebir aynıdır (ör. toplam %30,0 / 1000; < 0 DM × > 36 ay %76,9 / 26; `araba (yeni)` filtresiyle %38,0 / 234).
- **Rapor için iki ekran görüntüsü alındı:** `ekran_goruntuleri/powerbi_tum_amaclar.png` (filtresiz) ve `ekran_goruntuleri/powerbi_araba_yeni.png` (amaç = araba (yeni)).

## Alınan kararlar

### K27 — Yöntem (karar 4.1)
- **Karar:** **OLAP küpü / pivot özeti** (birliktelik kuralı değil).
- **Gerekçe:** Yönerge Power BI'ı "rapor ve OLAP" aracı olarak tanımlıyor ve `.pbix` dosyası teslim paketinde zorunlu; pivot analizi Power BI'da yapıldığında Aşama 4 ile zorunlu `.pbix` çıktısı aynı işle karşılanıyor. Pivot tablo, kötü oranının birden fazla boyutta nasıl değiştiğini tek bakışta gösteriyor ve sunumda görsel olarak anlatılabiliyor.
- **Neden birliktelik kuralı değil:** Sayısal sütunların aralıklara bölünmesini ve ek bir kütüphaneyi gerektirir; `.pbix` dosyası yine ayrıca hazırlanmak zorunda kalırdı.
- **Tarih:** 09.12.2026

### K28 — Pivot boyutları ve ölçütler (karar 4.2)
- **Karar:**

| Yer | İçerik |
|---|---|
| Satırlar | `hesap_durumu` |
| Sütunlar | süre grubu: ≤ 12 ay · 13–24 ay · 25–36 ay · > 36 ay |
| Filtre (dilimleyici) | `amac` |
| Ölçütler | kişi sayısı, kötü oranı |

- **Gerekçe:** Hesap durumu ve kredi süresi, Aşama 2'deki görsellerde kötü oranıyla en güçlü ilişkiyi gösteren iki değişkendir; kredi amacı banka açısından doğal bir filtreleme boyutudur. Süre grupları yıllık aralıklardır (12, 24, 36 ay), bu yüzden yorumlanması kolaydır.
- **Tarih:** 09.12.2026

### K29 — Araç (karar 4.3)
- **Karar:** Power BI Desktop.
- **Tarih:** 09.12.2026

### K30 — Analizde kullanılan veri (karar 4.4)
- **Karar:** Tüm veri (1000 başvuru).
- **Gerekçe:** Pivot analizi Aşama 2 gibi betimleyicidir; tüm veri kullanıldığında sayılar Aşama 2 ile tutarlı kalır. Tüm ön işleme kararları (K17–K26) bu analizden önce verilmiştir; bu analizin sonuçları model, hiperparametre veya eşik seçiminde kullanılmaz.
- **Neden yalnızca eğitim verisi değil:** Sayılar Aşama 2'dekilerden farklı çıkar ve okuyucuyu karıştırır; analiz modele girdi üretmediği için ek bir sızıntı koruması sağlamaz.
- **Tarih:** 09.12.2026

## Bulgular (09.12.2026'da onaylandı)
1. **Hesap durumu en belirgin ayrımı yapıyor:** kötü oranı "< 0 DM" grubunda %49,3, "hesap yok" grubunda %11,7. Bu sıra (< 0 DM > 0–200 DM > >= 200 DM > hesap yok), yalnızca 2 kişilik bir hücre dışında, her süre grubunda aynı kalıyor.
2. **Kredi süresi uzadıkça kötü oranı düzenli artıyor:** ≤ 12 ay %21,2 · 13–24 ay %29,7 · 25–36 ay %39,9 · > 36 ay %51,7. En riskli kesişim "< 0 DM × > 36 ay" (%76,9; 26 kişi), en güvenli kesişim "hesap yok × ≤ 12 ay" (%7,5; 146 kişi).
3. **Dilimleme ve küçük hücreler:** Amaç filtresiyle (dilimleme) "araba (yeni)" kredilerinde kötü oranı %38,0'a çıkıyor (genel %30,0). Ancak filtre uygulandığında bazı hücreler çok küçülüyor (ör. 4 kişilik hücrede %75,0); bu yüzden oran her zaman kişi sayısıyla birlikte okunmalı. Filtresiz tablodaki "%0,0" hücresi de yalnızca 2 kişiye dayanıyor.

Bu bulgular betimleyicidir; model, hiperparametre veya eşik seçiminde kullanılmamıştır (K30).
