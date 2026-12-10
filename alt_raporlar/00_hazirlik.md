# Aşama 0 — Hazırlık

## Takvim
- Teslim tarihi: **11.12.2026, 23:59** (Selim bildirdi; yönergede yalnızca "Hafta 13" yazıyor).

## Alınan kararlar

### K6 — Kodun saklanacağı yer ve çalışma ortamı (karar 0.1)
- **Karar:** Kod GitHub'da saklanacak; defter **yerel bilgisayarda** çalıştırılacak.
- **Gerekçe:** Önceki Makine Öğrenmesi dersinin projesinde eğitimleri Colab'da yapan arkadaşlarımızda süreç çok uzun sürdü; yerel donanımımız yeterli.
- **Neden Colab + Drive değil:** Aynı gerekçe — Colab'da çalıştırmak yerel çalışmaya göre yavaş kaldı.
- **Tarih:** 02.12.2026

### K10 — GitHub deposunun görünürlüğü (karar 0.1 eki)
- **Karar:** Depo şimdilik özel (private) olacak; proje sonunda herkese açık (public) yapılacak.
- **Tarih:** 05.12.2026

### K7 — Son raporun yazılacağı araç (karar 0.2)
- **Karar:** Son rapor Word'de yazılacak.
- **Tarih:** 02.12.2026

### K8 — İş bölümü (karar 0.3, kısmi)
- **Karar:** Aşama 0 ve Aşama 1'i Selim Altın yürütüyor. Kalan aşamaların iş bölümü o aşamalara gelindiğinde belirlenecek.
- **Tarih:** 02.12.2026

### K13 — İş bölümü güncellemesi (karar 0.3)
- **Karar:** 7 Aralık 2026'dan itibaren Selim Altın ve Bilal Alsayad kalan aşamaları çevrim içi toplantıda birlikte yürütüyor. (Aşama 0 ve 1'i Selim tek başına yürüttü.)
- **Tarih:** 07.12.2026

### K9 — Alt raporların dili (karar 0.4)
- **Karar:** Alt raporlar Türkçe yazılacak.
- **Gerekçe:** Son rapor Türkçe; alt raporlardaki metin son rapora doğrudan aktarılabilir.
- **Tarih:** 02.12.2026

## Yapılan işler
- Her aşamanın karar, gerekçe ve sonuçlarını kaydetmek için `alt_raporlar/` klasörü açıldı (aşama başına bir dosya). Son rapor bu dosyalardan derlenecek.
- Yerel çalışma ortamı kontrol edildi (02.12.2026):

| Araç | Sürüm |
|---|---|
| Python | 3.12.10 |
| scikit-learn | 1.6.1 |
| pandas | 2.3.3 |
| Jupyter | kurulu |
| git | 2.55.0 |
| GitHub CLI | 2.97.0 (giriş yapılmış) |
