# Aşama 2 — Veri Anlayışı (EDA)

## Veri kümesi seçimi ve neden bu veri
Katalogdaki e projesi (Kredi Skorlama) ve UCI German Credit verisi seçildi: veri belgesinde hazır bir maliyet matrisi (5:1) bulunuyor ve e1 varyantı doğrudan bunun üzerine kurulu; veri küçük ve boş hücre içermiyor; kredi kararı gerçek bir iş kararı ve etik boyutu var. Sayısal sürüm yerine özgün kategorik kodlu `german.data` kullanıldı; böylece kodlama kararlarını kendimiz verip gerekçelendirebiliyoruz.

## Yapılan işler
- Özgün veri UCI'dan indirildi (08.12.2026): `veri/statlog+german+credit+data/` (`german.data`, `german.data-numeric`, `german.doc`).
- `german.doc` §8'deki maliyet matrisi doğrulandı: gerçek iyi → tahmin kötü = 1; gerçek kötü → tahmin iyi = 5 (satırlar gerçek, sütunlar tahmin).
- Defterde kullanılan `veri/german.data.csv` dosyasının özgün `german.data` ile birebir aynı olduğu kontrol edildi (yalnızca ayırıcı boşluk → virgül).
- Adım 1–2 defteri (`notebooks/BSM429_e1_Adim1_2.ipynb`) K14–K16 kararlarıyla güncellendi ve baştan sona hatasız çalıştırıldı (08.12.2026). Defter veriyi değiştirmez; yalnızca okur ve özetler.

## Alınan kararlar

### K14 — Sütun adlarının dili (karar 2.2)
- **Karar:** Sütun adları ve kategori etiketleri Türkçe (ör. `hesap_durumu`, `sure_ay`, `kredi_tutari`, `yas`; ham kodlar Türkçe anlamlarına çevrildi).
- **Tarih:** 08.12.2026

### K15 — Sınırdaki sütunların ölçek türü (karar 2.3)
- **Karar:**

| Sütun | Ölçek türü |
|---|---|
| `hesap_durumu` | sıralı (< 0 DM → 0–200 DM → ≥ 200 DM); ‘hesap yok’ sıra dışı |
| `birikim` | sıralı (< 100 → 100–500 → 500–1000 → ≥ 1000 DM); ‘bilinmiyor / yok’ sıra dışı |
| `meslek` | sıralı (nitelik düzeyi: işsiz/vasıfsız → vasıfsız → vasıflı → yönetici/yüksek nitelikli) |

- **Gerekçe:** Ölçek türü, değerlerin anlamından belirlenir. Bakiye ve birikim aralıkları doğal bir sıra taşır; ancak ‘hesap yok’ ve ‘bilinmiyor’ bu sıranın hiçbir yerine konamaz (ör. ‘hesap yok’ sıfırın altında mı, üstünde mi bilinemez). Bu yüzden en dürüst tanım "sıralı + sıra dışı bir kategori"dir. Meslekte nitelik düzeyi doğal bir sıradır.
- **Neden diğer seçenekler değil:**
  - Hepsine yalnızca "sıralı" demek: ‘hesap yok’ ve ‘bilinmiyor’ kategorilerinin sıraya uymadığını gizlerdi.
  - Hepsine "nominal" demek: gerçekte var olan sıra bilgisini yok sayardı.
- **Not:** Meslekte kötü oranı nitelik sırasını izlemiyor (%32, %28, %30, %35). Bu, ölçek türünü değiştirmez; modelde nasıl kodlanacağı Aşama 3'te (karar 3.3) ele alınacak.
- **Tarih:** 08.12.2026

| `hesap_durumu` | n | kötü oranı |
|---|---|---|
| < 0 DM | 274 | %49,3 |
| 0–200 DM | 269 | %39,0 |
| ≥ 200 DM | 63 | %22,2 |
| hesap yok | 394 | %11,7 |

| `birikim` | n | kötü oranı |
|---|---|---|
| < 100 DM | 603 | %36,0 |
| 100–500 DM | 103 | %33,0 |
| 500–1000 DM | 63 | %17,5 |
| ≥ 1000 DM | 48 | %12,5 |
| bilinmiyor / yok | 183 | %17,5 |

### K16 — Rapora girecek görseller (karar 2.1)
- **Karar:** Defterdeki altı görselin hepsi rapora girer:
  1. Hedef dağılımı (700 iyi / 300 kötü)
  2. Görsel A — sürekli sütunların (süre, tutar, yaş) sınıfa göre dağılımı
  3. Görsel B — hesap durumu ve kredi geçmişine göre kötü oranı
  4. Görsel C — kredi amacına göre kötü oranı
  5. Görsel D — sayısal sütunlar arası Spearman korelasyonu
  6. Kutu grafikleri (süre, tutar, yaş; sınıfa göre)
- **Tarih:** 08.12.2026

## Veri sözlüğü
| Sütun | Ne ölçüyor | Birim | Ölçek türü | Eksik gösterimi |
|---|---|---|---|---|
| `hesap_durumu` | Mevcut vadesiz hesap bakiyesi | DM aralığı | sıralı (‘hesap yok’ sıra dışı) | boş yok · ‘hesap yok’ ayrı kategori |
| `sure_ay` | Kredi süresi | ay | oran | boş yok |
| `kredi_gecmisi` | Geçmiş kredi ödeme durumu | — | nominal | boş yok |
| `amac` | Kredinin amacı | — | nominal | boş yok |
| `kredi_tutari` | Kredi tutarı | DM | oran | boş yok |
| `birikim` | Birikim hesabı / tahvil | DM aralığı | sıralı (‘bilinmiyor / yok’ sıra dışı) | boş yok · ‘bilinmiyor / yok’ ayrı kategori |
| `istihdam_suresi` | Mevcut işteki süre | yıl aralığı | sıralı | boş yok |
| `taksit_orani` | Taksitin harcanabilir gelire oranı | 1–4 kod | sıralı | boş yok |
| `medeni_durum_cinsiyet` | Medeni durum ve cinsiyet (tek sütunda) | — | nominal | boş yok |
| `diger_borclular` | Ortak başvuran / kefil | — | nominal | boş yok |
| `ikamet_suresi` | Mevcut adreste oturma süresi | 1–4 kod | sıralı | boş yok |
| `mulk` | En değerli mülk | — | nominal | boş yok · ‘bilinmiyor / yok’ ayrı kategori |
| `yas` | Yaş | yıl | oran | boş yok |
| `diger_taksitler` | Başka taksitli borçlar | — | nominal | boş yok |
| `konut` | Konut durumu | — | nominal | boş yok |
| `kredi_sayisi` | Bu bankadaki mevcut kredi sayısı | adet | oran (sayım) | boş yok |
| `meslek` | Meslek / nitelik düzeyi | — | sıralı (nitelik düzeyi) | boş yok |
| `bakmakla_yukumlu` | Bakmakla yükümlü olunan kişi sayısı | kişi | oran (sayım) | boş yok |
| `telefon` | Kayıtlı telefon | — | nominal (ikili) | boş yok |
| `yabanci_isci` | Yabancı işçi mi | — | nominal (ikili) | boş yok |
| `sinif` | HEDEF — kredi riski (iyi / kötü) | — | nominal (ikili) | boş yok |

## EDA sonuçları
- **Boyut:** 1000 satır × 20 öznitelik + 1 hedef. Hedef: 700 iyi (%70), 300 kötü (%30).
- **Beş sayı özeti:**

| Sütun | En küçük | Q1 | Medyan | Q3 | En büyük | Ortalama | Çarpıklık |
|---|---|---|---|---|---|---|---|
| `sure_ay` (ay) | 4 | 12 | 18 | 24 | 72 | 20,9 | 1,09 |
| `kredi_tutari` (DM) | 250 | 1365,5 | 2319,5 | 3972,2 | 18424 | 3271,3 | 1,95 |
| `yas` (yıl) | 19 | 27 | 33 | 42 | 75 | 35,5 | 1,02 |

- **Aykırı değer taraması (IQR kuralı):** süre 70 satır (bunlarda kötü oranı %57), tutar 72 satır (%54), yaş 23 satır (%26). Değerler gerçekçi; veri hatası görünmüyor. Ne yapılacağı Aşama 3'te (karar 3.2) belirlenecek.
- **Eksiğe benzeyen kategoriler bilgi taşıyor:** ‘hesap yok’ 394 satır, kötü oranı %11,7; ‘birikim bilinmiyor / yok’ 183 satır, %17,5; ‘mülk bilinmiyor / yok’ 154 satır, %43,5 (genel oran %30).
- **Ters sezgi bulgusu:** Kredi geçmişi ‘kritik hesap / başka bankada kredi’ olanlarda kötü oranı %17,1; ‘hiç kredi almamış / hepsi ödendi’ olanlarda %62,5 (n = 40). Muhtemel seçilim yanlılığı: banka riskli gördüğü başvuruları geçmişte zaten reddetmiş olabilir.
- **Korelasyon (Spearman):** Yalnızca süre ile tutar arasında belirgin ilişki var (0,62); tutar ile taksit oranı arasında −0,31; diğerleri |0,25|'in altında.
- **Nadir kategoriler (n < 25):** amaçta tamir 22, ev aletleri 12, diğer 12, yeniden eğitim 9; meslekte "işsiz / vasıfsız (yerleşik değil)" 22.

## Veri kalitesi — altı boyut
Boyutlar ders notundaki (Hafta 2, §4) listedir: Doğruluk, Bütünlük, Tutarlılık, Güncellik, İnanılırlık, Yorumlanabilirlik. (09.12.2026'da onaylanan ilk sürümde ders listesinde olmayan "Geçerlilik" ve "Benzersizlik" kullanılmış, "İnanılırlık" ve "Yorumlanabilirlik" eksikti; cümleler 10.12.2026'da ders notuna göre yeniden yazıldı ve grup tarafından onaylandı. Güncellik ve İnanılırlık cümleleri aynı gün Aşama 8 bulgusuyla (UCI 2019 kaynağı: veri 1973–1975, tabakalı örneklem, kodlama hataları) güncellendi. Önceki iki maddenin içeriği Doğruluk ve Bütünlük altına taşındı.)

| Boyut | Değerlendirme |
|---|---|
| Doğruluk | Tüm değerler mümkün aralıkta (yaş 19–75, süre 4–72 ay, tutar 250–18.424 DM; 1–4 kodlu sütunlar 1–4 arasında); ancak kayıtlar dışarıdan doğrulanamıyor. |
| Bütünlük | Boş hücre ve mükerrer satır yok; ‘hesap yok’ (394), ‘birikim bilinmiyor / yok’ (183) ve ‘mülk bilinmiyor / yok’ (154) eksiğe benziyor ama bilgi taşıyan gerçek cevaplar. |
| Tutarlılık | Kodlar tek biçimde yazılmış; 33 satırda istihdam ‘işsiz’ iken meslek ‘yönetici / serbest’ — serbest meslek olabileceği için hata sayılmadı. |
| Güncellik | Veri 1973–1975 dönemine ait (UCI'ya 1994'te eklendi), Almanya'dan, tutarlar Alman markı; bugünkü başvuruları doğrudan temsil etmez. |
| İnanılırlık | UCI/Statlog'un çok kullanılan kıyas verisi; ancak kaynağın kendisi (UCI, 2019) kodlama bilgisinde ciddi hatalar olduğunu belirtiyor (Aşama 8). Örneklem yalnızca verilmiş kredilerden alınmış (reddedilen başvurular yok) ve tabakalı: kötü krediler kasıtlı olarak fazla alınmış, yani %30 gerçek kötü oranı değildir. |
| Yorumlanabilirlik | Ham veri yalnızca kodlardan oluşuyor (A11, A12 …); anlamlar veri belgesindeki sözlükle çözüldü. Bazı sütunlar birleşik (medeni durum + cinsiyet) ve bazı kategorilerin anlamı belirsiz (‘kritik hesap’). |
