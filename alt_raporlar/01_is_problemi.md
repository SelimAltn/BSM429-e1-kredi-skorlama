# Aşama 1 — İş Problemi ve Başarı Ölçütü

## Taban çizgileri (Adım 1–2 defterinde hesaplandı)
Maliyet matrisi: kötü müşteriye kredi vermek = 5, iyi müşteriyi reddetmek = 1.

| Kural | Tüm veri (1000) | Başvuru başına | Doğruluk |
|---|---|---|---|
| Herkese ver | 1500 | 1,50 | %70 |
| Herkesi reddet | 700 | 0,70 | %30 |

Doğruluğu %70 olan kural en pahalı kuraldır; bu yüzden ölçüt doğruluk değil maliyettir.

## Alınan kararlar

### K11 — Sayısal başarı hedefi (karar 1.1)
- **Ölçüt:** Başvuru başına ortalama maliyet (toplam maliyet ÷ kişi sayısı).
- **Karar:** İki kademeli hedef:

| Kademe | Eşik (başvuru başına) | Anlamı |
|---|---|---|
| İyi hedef | ≤ 0,525 | "Herkesi reddet" kuralından %25 daha ucuz |
| Asgari hedef | ≤ 0,63 | "Herkesi reddet" kuralından %10 daha ucuz |
| (Taban çizgisi) | 0,70 | "Herkesi reddet" — kademe değil, karşılaştırma noktası |

- **Gerekçe:**
  - 0,70 ("herkesi reddet") her durumda geçilmesi gereken doğal tabandır; bu yüzden ayrı bir kademe olarak kullanılmadı. Asgari hedef bundan anlamlı ölçüde düşük seçildi.
  - %10'luk fark, 200 kişilik bir test kümesinde 14 maliyet puanına (yaklaşık 3 kötü müşteriye) karşılık gelir; daha küçük bir fark (ör. %5 ≈ 1–2 kişi) şans eseri oluşabilir.
  - İyi hedef, aynı veri ve aynı 5:1 maliyet matrisiyle yapılan Statlog projesinin en iyi sonuçları seviyesindedir: Discrim 0,535, Logdisc 0,538 (10 katlı çapraz doğrulama; Michie, Spiegelhalter ve Taylor, 1994).
  - Hedef başvuru başına yazıldı; böylece eğitim/test bölme oranından bağımsızdır.
  - Hedef, hiçbir model kurulmadan önce belirlendi; sonuç gördükten sonra hedefi ayarlama riski yoktur.
- **Neden diğer seçenekler değil:**
  - Tek kademe "0,70'ten düşük": 0,70 zaten doğal taban; 0,69 maliyetli neredeyse işe yaramaz bir model de "başarılı" sayılırdı.
  - İyi hedef %20 (0,56): asgari hedefle (%10) arasındaki fark küçük kaldı.
  - İyi hedef %30 (0,49): Statlog'un en iyi sonucundan daha iyi; basit modeller ve küçük veriyle ulaşılması pek gerçekçi değil.
- **Tarih:** 05.12.2026

### K12 — Kısıtlar (karar 1.2)
- **Karar:** Beş kısıt yazıldı:

| # | Kısıt | Açıklama | Projede bağlandığı yer |
|---|---|---|---|
| 1 | Veri küçük | 1000 başvuru; test kümesinde yalnızca yaklaşık 60 kötü müşteri | Sonuçlar şansa duyarlı → çapraz doğrulama ve temkinli yorum |
| 2 | Veri eski ve başka bir ülkeye ait | 1973–1975 dönemi (UCI'ya 1994'te eklendi), Almanya, tutarlar Alman markı | Model bugüne veya başka bir ülkeye doğrudan uygulanamaz; veri kalitesi (güncellik) |
| 3 | Ayrımcılık yasağı (hukuk / etik) | Yaş, cinsiyet ve uyrukluğa dayalı red kabul edilemez | Karar 3.6 (hassas sütunlar) ve Aşama 9 (etik) |
| 4 | Red gerekçesi açıklanabilmeli | Reddedilen başvuru sahibi nedenini öğrenebilmeli | En az bir açıklanabilir model; katalog sorusu 3 |
| 5 | Maliyet matrisi sabit (bütçe) | 5:1 oranı tüm kredilerde aynı kabul ediliyor; gerçekte kaybın büyüklüğü kredi tutarına bağlı | Başarı ölçütünün sınırı; "neye güvenmiyorum" bölümü |

- **Gerekçe:** Her kısıt, projede zaten yer alan bir bölüme bağlanıyor ve yönergede sayılan kısıt türlerini (veri, hukuk, etik, bütçe) kapsıyor.
- **Neden "proje süresi" yazılmadı:** Süre, bankanın değil proje ekibinin kısıtıdır; iş problemine ait değildir ve raporda mazeret gibi okunabilir.
- **Not (10.12.2026):** Kısıt 2'deki yıl, verinin UCI sayfasına göre düzeltildi (veri 1973–1975 dönemine ait; 1994 yayın yılı).
- **Tarih:** 05.12.2026

## İş problemi — üç sorunun cevabı (rapor için)
1. **Hangi karar verilecek?** Bir kredi başvurusu geldiğinde krediyi vermek ya da reddetmek.
2. **Başarı neyle ölçülecek?** Başvuru başına ortalama maliyet (kötü müşteriye kredi = 5, iyi müşteriyi reddetme = 1). Asgari hedef ≤ 0,63, iyi hedef ≤ 0,525; karşılaştırma noktası "herkesi reddet" = 0,70 (K11).
3. **Kısıtlar neler?** Veri küçük; veri eski ve Almanya'ya ait; ayrımcılık yasağı; red gerekçesi açıklanabilmeli; maliyet matrisi sabit (K12).
