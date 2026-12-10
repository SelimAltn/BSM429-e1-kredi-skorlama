# Aşama 3 — Ön İşleme

## Eksik değer envanteri (Adım 1–2 defteri, bölüm 9)
| Kılık | Sayı | Oran |
|---|---|---|
| Boş hücre (NaN) | 0 | %0 |
| Sayısal sütunlarda sıfır değer | 0 | %0 |
| Nöbetçi değer (ör. −1, 999) | 0 | %0 |
| Metin olarak "eksiğe benzeyen" kategori | ‘hesap yok’ 394 · ‘birikim bilinmiyor / yok’ 183 · ‘mülk bilinmiyor / yok’ 154 | %39,4 · %18,3 · %15,4 |

Hiçbir sütunda gerçek eksik değer yoktur. Eksiğe benzeyen üç kategori için karar: K17.

## Yapılan işler (09.12.2026)
Ön işleme, ikinci defterde (`notebooks/BSM429_e1_Adim3_ve_sonrasi.ipynb`) K17–K24 kararlarına göre kodlandı ve defter baştan sona hatasız çalıştırıldı.

**1. Model dışında tutulan sütunlar (K21, K22):** `yas`, `medeni_durum_cinsiyet`, `yabanci_isci`. `cinsiyet` (erkek 690 / kadın 310) türetildi ve modelin dışında, yalnızca Aşama 9 için saklandı. Yasal uygunluk kuralına (yaş ≥ 18) takılan başvuru sayısı 0'dır (veride en küçük yaş 19). Model 17 sütun görür.

**2. Tabakalı bölme (K24):**

| Küme | Kişi | Kötü | Kötü oranı |
|---|---|---|---|
| Eğitim | 800 | 240 | %30 |
| Test | 200 | 60 | %30 |

Hedef bu aşamada etiket (iyi / kötü) olarak bırakıldı.

**3. Sütun grupları ve işlemler:**

| Grup | Sütunlar | İşlem | Karar |
|---|---|---|---|
| Log + ölçek | `sure_ay`, `kredi_tutari` | log → StandardScaler | K18, K23 |
| Yalnız ölçek | `taksit_orani`, `ikamet_suresi`, `kredi_sayisi`, `bakmakla_yukumlu` | StandardScaler | K23 (veri belgesi bu dört sütunu sayısal tanımlar) |
| One-hot | `hesap_durumu`, `kredi_gecmisi`, `amac`, `birikim`, `istihdam_suresi`, `diger_borclular`, `mulk`, `diger_taksitler`, `konut`, `meslek`, `telefon` | OneHotEncoder (min_frequency = 20) | K17, K19, K20 |

Veride boş hücre olmadığı ve K17 gereği doldurma yapılmadığı için hatta doldurma (imputer) adımı yoktur.

**4. Hattın iki biçimi:** ölçekli (log + StandardScaler + one-hot; lojistik regresyon gibi ölçeğe duyarlı modeller için) ve ham (sayısal sütunlar özgün birimlerde + one-hot; karar ağacı için, kuralların özgün birimlerle okunabilmesi amacıyla).

**5. Hattın yalnızca eğitim verisine fit edilmesiyle elde edilen sonuçlar:**
- 17 sütun → 51 model girdisi.
- Eğitimde 20'den az görülüp "nadir" sütununda birleşen değerler: `amac` → diğer, ev aletleri, tamir, yeniden eğitim; `meslek` → işsiz / vasıfsız (yerleşik değil).
- Eğitim kümesinde çarpıklık: `sure_ay` 1,05 → −0,14; `kredi_tutari` 1,83 → 0,09 (log sonrası).
- Ölçekleme sonrası eğitimde ortalama 0, standart sapma 1.

**6. Sızıntı önlemi — adımların sırası:**

| Sıra | Adım | Bölmeye göre | Neden güvenli |
|---|---|---|---|
| 1 | Veriyi okuma, kodları etiketlere çevirme | önce | Satır bazlı; veriden bir şey öğrenilmez |
| 2 | Hassas sütunları modelden çıkarma, `cinsiyet`'i türetme (K21, K22) | önce | Sütun seçimi ve satır bazlı eşleme |
| 3 | Tabakalı %80 / %20 bölme (K24) | bölme | — |
| 4 | Log dönüşümü (K18) | sonra, hat içinde | Parametresi yok |
| 5 | StandardScaler (K23) | sonra, hat içinde | Ortalama ve standart sapma yalnızca eğitimden |
| 6 | One-hot + nadir birleştirme (K19, K20) | sonra, hat içinde | Kategori listesi ve sıklıklar yalnızca eğitimden |
| 7 | Model, hiperparametre ve eşik seçimi | sonra, eğitimde çapraz doğrulama | Test kümesine bakılmaz |
| 8 | Test kümesinde değerlendirme | en sonda, bir kez | — |

Çapraz doğrulamada hat ve model aynı `Pipeline` içinde olduğu için her katmanda yeniden fit edilir. Defterdeki otomatik kontroller geçti: eğitim ve test ayrık; hassas sütunlar model girdisinde yok; boyutlar 800 / 200; kötü sayıları 240 / 60.

## Alınan kararlar

### K17 — Eksiğe benzeyen kategoriler (karar 3.1)
- **Karar:** ‘hesap yok’ (A14), ‘birikim bilinmiyor / yok’ (A65) ve ‘mülk bilinmiyor / yok’ (A124) **anlamlı birer kategori** olarak olduğu gibi bırakıldı; eksik değer sayılıp doldurulmadı.
- **Gerekçe:** Bu değerler boş hücre değil, başvuru sahibinin gerçek durumunu anlatan cevaplardır ("hesabım yok"). Kötü oranları genel orandan (%30) belirgin biçimde farklıdır ve bu yüzden bilgi taşırlar:

| Kategori | n | Kötü sayısı | Kötü oranı |
|---|---|---|---|
| hesap yok | 394 | 46 | %11,7 |
| birikim bilinmiyor / yok | 183 | 32 | %17,5 |
| mülk bilinmiyor / yok | 154 | 67 | %43,5 |

- **Neden en sık değerle doldurma değil:**
  - `hesap_durumu` sütununda en sık değer zaten ‘hesap yok’tur; doldurma anlamsızdır.
  - `birikim`: 183 kişi (%17,5) en sık kategori ‘< 100 DM’ye (%36,0) taşınırdı → risk iki katına çıkmış gibi görünürdü.
  - `mulk`: en riskli grup olan 154 kişi (%43,5), %30,7'lik bir kategoriye taşınırdı → en riskli başvurular gizlenirdi.
- **Not ("neye güvenmiyorum" için):** ‘Hesap yok’ grubunun neden düşük riskli olduğu veriden anlaşılamıyor. Sütun yalnızca bu bankadaki hesabı ölçüyor; bu kişilerin başka bankalarda hesabı olabilir ya da banka tanımadığı başvurulara daha seçici davranmış olabilir. İkisi de doğrulanamaz.
- **Tarih:** 09.12.2026

### K18 — Aykırı değerler (karar 3.2)
- **Karar:** Hiçbir satır silinmedi. Çarpıklığı 1'den büyük olan üç sürekli sütuna (`sure_ay`, `kredi_tutari`, `yas`) **log dönüşümü** uygulanacak (yalnızca model girdisi olarak, `Pipeline` içinde; veri dosyası değişmez).
- **Gerekçe:**
  - Aykırı değerler gerçekçidir (uzun vadeli, yüksek tutarlı krediler); veri hatası değildir.
  - Bu satırlar en riskli başvuruları içerir: süre aykırılarında kötü oranı %57, tutar aykırılarında %54.
  - Log dönüşümü sıralamayı korur, geri alınabilir (bilgi kaybı yok) ve çarpıklığı belirgin biçimde azaltır:

| Sütun | Çarpıklık (önce) | Çarpıklık (log sonrası) |
|---|---|---|
| `kredi_tutari` | 1,95 | 0,13 |
| `sure_ay` | 1,09 | −0,13 |
| `yas` | 1,02 | 0,42 |

  - Ders notunun (Hafta 3, §5.5) sağa çarpıklık testi de aynı yönü gösteriyor: ortalama ÷ medyan oranı `kredi_tutari` 1,41, `sure_ay` 1,16, `yas` 1,08; en büyük ÷ en küçük oranı tutar 73,7, süre 18,0. Ders notu ayrıca aykırı değerler için "mümkün ama nadir mi? → muhtemelen gerçek, silmeyin" der (Hafta 3, §3.4).
  - Log dönüşümü veriden hiçbir parametre öğrenmez (satır bazlı bir fonksiyondur), bu yüzden sızıntı riski taşımaz; yine de eğitim, test ve yeni başvurulara aynı biçimde uygulanması için `Pipeline` içine konacak.
  - Dönüşüm sütunun **tüm** değerlerine uygulanır; yalnızca büyük değerlere uygulamak sıralamayı bozardı.
  - Karar ağacı yalnızca sıralamaya baktığı için bu dönüşümden etkilenmez; etkisi lojistik regresyondadır (büyük değerlerin katsayıyı tek başına çekmesini azaltır). Raporda ve kural açıklamalarında özgün değerler (ör. "tutar > 7882 DM") kullanılır.
- **Neden diğer seçenekler değil:**
  - Silme: süre veya tutar aykırısı 116 satır ve bunların 67'si kötü müşteri — tüm kötülerin yaklaşık %22'si. Model, yüksek tutarlı uzun kredilerin riskli olduğunu öğrenemezdi; banka ise gerçekte bu başvuruları alır.
  - Kırpma (sınıra çekme): satırları tutar ama "kredi çok büyük" bilgisini siler; ayrıca sınırın eğitim verisinden öğrenilmesi gerekir.
  - Hiçbir şey yapmamak: geçerli bir seçenekti; ancak çarpık sütunlar lojistik regresyonda büyük değerlerin etkisini artırır.
- **Not (K21 sonrası):** `yas` ana modele girmediği için ana modelde log dönüşümü yalnızca `sure_ay` ve `kredi_tutari` sütunlarına uygulanır.
- **Tarih:** 09.12.2026

### K19 — Sıralı sütunların modelde kodlanması (karar 3.3)
- **Karar:** `hesap_durumu`, `birikim`, `istihdam_suresi` ve `meslek` sütunları **one-hot** kodlanacak (her değer için ayrı 0/1 sütunu). Sıra sayısı (1, 2, 3…) kullanılmayacak. (Nominal sütunlar zaten one-hot kodlanır.)
- **Gerekçe:** Sıra sayısıyla kodlama, her basamağın riski aynı miktarda değiştirdiğini varsayar. Veri bu varsayımı desteklemiyor:

| Sütun | Basamaklara göre kötü oranı | Sorun |
|---|---|---|
| `hesap_durumu` | < 0: %49 → 0–200: %39 → ≥ 200: %22; hesap yok: %12 | ‘hesap yok’ hiçbir sıra numarasına konamaz; 0 verilse en riskli grubun yanına düşerdi, oysa en az riskli gruptur |
| `birikim` | %36 → %33 → %18 → %13; bilinmiyor: %18 | aynı sorun |
| `istihdam_suresi` | işsiz %37 → < 1 yıl %41 → 1–4 yıl %31 → 4–7 yıl %22 → ≥ 7 yıl %25 | ilk iki ve son iki basamak ters |
| `meslek` | %32 → %28 → %30 → %35 | risk sırayı izlemiyor |

- **Ders notundaki genel kuraldan sapma (bilinçli):** Ders notu (Hafta 3, §5.6) "sütun sıralı mı? → etiket (sıra sayısı) kodlama; nominal ve az kategorili mi? → one-hot" kuralını verir. Bu dört sütun sıralı olduğu hâlde (K15) one-hot seçildi, çünkü veri, etiket kodlamanın dayandığı iki varsayımı bozuyor: (1) ‘hesap yok’ ve ‘bilinmiyor’ sıranın hiçbir yerine konamıyor; (2) risk basamaklar boyunca eşit adımlarla değişmiyor (tablo yukarıda). Kuralın uygulanabildiği yerde (`taksit_orani`, `ikamet_suresi`: sıralı ve sıra dışı değeri yok) kural izlendi ve sayısal kodlama kullanıldı (K26).
- **Neden diğer seçenekler değil:**
  - Sıra sayısı: modele yanlış bir eşit aralık varsayımı dayatır; ‘hesap yok’ ve ‘bilinmiyor’ için doğru bir sayı yoktur.
  - Karma (yalnız `istihdam_suresi` sıra sayısıyla): tek sütun için ikinci bir kural getirir ve o sütunda da sıra tam tutmuyor.
- **Bedeli:** 4 sütun yerine 18 sütun; 1000 satırlık veri için kabul edilebilir.
- **Not:** K15'te bu sütunların ölçek türü "sıralı" olarak tanımlandı. Ölçek türü verinin anlamını, K19 ise modelde nasıl kullanılacağını belirler; ikisi çelişmez.
- **Tarih:** 09.12.2026

### K20 — Nadir kategoriler (karar 3.4)
- **Karar:** Eğitim verisinde **20'den az** görülen kategoriler, `Pipeline` içinde otomatik olarak tek bir "nadir" kategorisinde birleştirilecek (`OneHotEncoder(min_frequency=20)`). Hangi kategorinin nadir olduğu yalnızca eğitim verisinden öğrenilir.
- **Gerekçe:** Çok küçük gruplardan öğrenilen oranlar şansa bağlıdır. Örneğin ‘yeniden eğitim’ amacı tüm veride 9 kişi (1 kötü, %11); eğitim kümesinde yaklaşık 7 kişi kalır ve tek bir kişinin değişmesi oranı yaklaşık 11 puan oynatır. Tüm veride sayıları 25'in altında olan kategoriler:

| Sütun | Kategori | n | Kötü oranı |
|---|---|---|---|
| `amac` | yeniden eğitim | 9 | %11 |
| `amac` | ev aletleri | 12 | %33 |
| `amac` | diğer | 12 | %42 |
| `amac` | tamir | 22 | %36 |
| `meslek` | işsiz / vasıfsız (yerleşik değil) | 22 | %32 |

  `amac` sütunundaki dört nadir amaç birleşince yaklaşık 55 kişilik, kötü oranı yaklaşık %33 olan güvenilir bir grup oluşur.
- **Neden diğer seçenekler değil:**
  - Olduğu gibi bırakmak: lojistik regresyon 7–10 kişiden katsayı öğrenir; bu katsayılar gürültüdür.
  - Bölmeden önce elle "diğer" altında birleştirmek: sayımlar tüm veriden yapılırdı; bu, "her şey yalnızca eğitimden öğrenilir" kuralımıza aykırıdır.
- **Bedeli:** Nadir amaçlar arasındaki fark kaybolur; ancak bu gruplar ayrı ayrı güvenilir tahmin için zaten çok küçüktür.
- **Tarih:** 09.12.2026

### K21 — Hassas sütunlar (karar 3.6)
- **Karar:** `yas`, `medeni_durum_cinsiyet` ve `yabanci_isci` **ana modelde kullanılmaz**.
  - Yaş, modelde kullanılmaz; yalnızca başvuru öncesi yasal uygunluk kontrolünde (18 yaş ve üzeri) kullanılır. Veride en küçük yaş 19'dur.
  - Cinsiyet bilgisi (`medeni_durum_cinsiyet` sütunundan türetilerek) modelin **dışında** tutulur; yalnızca Aşama 9'daki adalet incelemesi için kullanılacaktır.
- **Gerekçe:**
  - Ham veride bu gruplar arasında kötü oranı farkı var; sütunlar modele girerse model kişiyi kendi davranışıyla değil grubuyla yargılar:

| Grup | n | Kötü oranı |
|---|---|---|
| Yaş 18–25 | 190 | %42 |
| Yaş 25–35 | 398 | %30 |
| Yaş 35–50 | 299 | %24 |
| Erkek | 690 | %28 |
| Kadın | 310 | %35 |
| Yabancı işçi: evet | 963 | %31 |
| Yabancı işçi: hayır | 37 | %11 |

  - Örneğin 310 kadından 201'i krediyi ödemiştir; cinsiyet modele girerse bu 201 kişi de yalnızca kadın oldukları için daha riskli puanlanır.
  - Bu özellikler kişinin değiştiremeyeceği özelliklerdir. Farkın gerçek nedeni (ör. o dönemdeki gelir farkları) veride yoktur; model geçmişteki eşitsizliği geleceğin red kararına dönüştürebilir.
  - K12'deki kısıt 3 (ayrımcılık yasağı) ve kısıt 4 (red gerekçesi açıklanabilmeli) ile tutarlıdır: "yaşınız / cinsiyetiniz nedeniyle reddedildiniz" kabul edilebilir bir red gerekçesi değildir.
  - `yabanci_isci: hayır` grubu yalnızca 37 kişidir; bu grubun oranı zaten güvenilir değildir.
- **Neden diğer seçenekler değil:**
  - Hepsini tutmak: ayrımcılık ve K12 kısıtlarıyla çelişki.
  - Cinsiyet ve yabancı işçiyi çıkarıp yaşı tutmak: 18–25 yaş grubu (%42) yalnızca yaşı nedeniyle daha riskli puanlanırdı; reşit olmayanlara kredi verilmemesi ise modelin değil, yasal uygunluk kuralının işidir.
- **Sonradan öğrenilen (10.12.2026, Aşama 8):** Verinin UCI sayfasına göre cinsiyet, `medeni_durum_cinsiyet` sütunundan **güvenilir biçimde çıkarılamaz** (bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir). Türetilen `cinsiyet` sütunu bu yüzden güvenilir değildir. Model bundan etkilenmez (sütun zaten modele girmiyor); ancak cinsiyete göre adalet incelemesi bu sütunla güvenilir biçimde yapılamaz.
- **Bedeli ve açık kalan soru:** Bu sütunların çıkarılması maliyeti bir miktar artırabilir; ayrıca model aynı bilgiyi başka sütunlardan (vekil / proxy) öğrenebilir. İkisi de Aşama 9'da ölçülecek (katalog sorusu 2).
- **Tarih:** 09.12.2026

### K22 — Medeni durum + cinsiyet sütunu (karar 3.5)
- **Karar:** `medeni_durum_cinsiyet` sütunu ana modelden **tamamen** çıkarılır (K21'in sonucu).
- **Gerekçe:** Sütunun her değeri cinsiyeti açığa çıkarır (‘erkek: boşanmış’, ‘kadın: boşanmış / ayrı / evli’, ‘erkek: bekâr’, ‘erkek: evli / dul’). Kadınlarda medeni durumlar tek kategoride birleşik olduğu için sütun, cinsiyetten arındırılmış bir medeni durum sütununa temiz biçimde ayrılamaz.
- **Neden ikiye bölmek değil:** Bölünse bile "medeni durum" sütununda yalnızca kadınlarda görülen bir değer kalırdı; cinsiyet bu sütunda gizli olarak sürerdi.
- **Bedeli:** Medeni durum bilgisi de modelden çıkar.
- **Tarih:** 09.12.2026

### K23 — Ölçekleme yöntemi (karar 3.7)
- **Karar:** Sayısal sütunlar **StandardScaler** ile ölçeklenir (ortalama 0, standart sapma 1). Yalnızca lojistik regresyon için gereklidir; karar ağacı ölçeklemeden etkilenmez. One-hot (0/1) sütunlar ölçeklenmez. Ortalama ve standart sapma yalnızca eğitim verisinden öğrenilir (`Pipeline` içinde).
- **Gerekçe:** Lojistik regresyon (düzenlileştirmeli) büyük ölçekli sütunları farklı etkiler; ölçekleme katsayıları karşılaştırılabilir kılar (açıklama için gerekli). K18'deki log dönüşümünden sonra sürekli sütunların çarpıklığı küçüktür (−0,13 ile 0,13 arası), bu yüzden ortalama/standart sapmaya dayalı yöntem uygundur.
- **Neden diğer seçenekler değil:**
  - MinMax: aralığı en küçük ve en büyük değer belirler; tek bir uç değer diğer tüm değerleri sıkıştırır.
  - Robust (medyan / IQR): güçlü aykırı değerler kaldığında tercih edilir; log dönüşümünden sonra buna gerek kalmadı.
- **Tarih:** 09.12.2026

### K24 — Bölme oranı (karar 3.8)
- **Karar:** **%80 eğitim / %20 test**, hedefe göre tabakalı (stratified), `random_state=42`.

| Küme | Kişi | Kötü |
|---|---|---|
| Eğitim | 800 | 240 |
| Test | 200 | 60 |

- **Gerekçe:** Eşik ve hiperparametre seçimi yalnızca eğitim verisinde (çapraz doğrulama ile) yapılacağı için eğitim kümesinin büyük olması önemlidir. Tabakalı bölme iki kümede de kötü oranını %30'da tutar. K11 (asgari hedef farkı ≈ 200 kişilik testte 14 maliyet puanı) ve K12 (testte yaklaşık 60 kötü) bu bölmeye göre yazılmıştır.
- **Neden 70/30 değil:** Test kümesi daha büyük olurdu (300 kişi, 90 kötü) ama eğitim 700 kişiye düşerdi; eşik seçimi için daha az veri kalırdı.
- **Bedeli:** 200 kişilik test sonucunda şans payı vardır; bu yüzden eğitimdeki çapraz doğrulama sonuçları da raporlanacaktır.
- **Tarih:** 09.12.2026

### K25 — Kodun yeri
- **Karar:** Aşama 3 ve sonrasının kodu **ayrı bir defterde** yazılır.
- **Tarih:** 09.12.2026

### K26 — 1–4 kodlu iki sütunun modelde kullanımı (karar 3.3 eki)
- **Karar:** `taksit_orani` ve `ikamet_suresi` modelde **sayısal** olarak (1–4) kullanılır ve StandardScaler ile ölçeklenir; one-hot kodlanmaz.
- **Gerekçe:** Veri belgesi (`german.doc`) bu iki sütunu sayısal öznitelik olarak tanımlar. `taksit_orani` arttıkça kötü oranı düzenli biçimde artıyor (1: %25 → 2: %27 → 3: %29 → 4: %33), bu yüzden tek sayısal sütun bu ilişkiyi doğru taşır. `ikamet_suresi`nde değerler arasında belirgin fark yok (%28, %32, %29, %30); one-hot kodlama bu sütundan ek bilgi çıkarmaz.
- **Neden one-hot değil:** 2 sütun yerine 8 sütun eklerdi; `taksit_orani`ndaki düzenli artışı dört ayrı katsayıya bölerdi.
- **Not:** Grup, bu noktada asistanın önerisini benimsedi.
- **Tarih:** 09.12.2026
