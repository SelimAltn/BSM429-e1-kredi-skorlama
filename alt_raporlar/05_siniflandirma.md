# Aşama 5 — Sınıflandırma Modelleri

## Alınan kararlar

### K31 — Modeller (karar 5.1)
- **Karar:** **Karar ağacı** ve **lojistik regresyon**.
- **Gerekçe:**
  - Veri tablo biçiminde (seyrek metin değil); sayısal ve kategorik sütunlar karışık. İki model de bu veri türüne uygundur.
  - Karar ağacı dersin kapsamındadır (Hafta 6–7). Lojistik regresyon Hafta 1–10 ders notlarında işlenmedi; ancak yönerge, açıklanabilir model için "lojistik regresyonun katsayıları da aynı işi görebilir" diyerek bu modeli anar. Ekip modeli sunumda açıklayabilecek biçimde hazırlandı (defterde bölüm 10'daki açıklama). *(Düzeltme, 10.12.2026: ilk sürümde iki modelin de ders kapsamında olduğu yazılmıştı; ders notlarıyla karşılaştırınca lojistik regresyon için bu ifade düzeltildi.)*
  - İkisi de her başvuru için bir **olasılık** üretir; e1 varyantının eşik taraması (Aşama 6) bu olasılığa dayanır.
  - İkisi de açıklanabilir: karar ağacı her dalı bir kural cümlesine çevirir (katalog sorusu 3: reddedilen kişiye ne denir?); lojistik regresyonun katsayıları her özelliğin riski hangi yönde ve ne kadar değiştirdiğini gösterir.
  - Ön işleme hattı (Aşama 3) iki model için hazırlandı: ölçekli biçim lojistik regresyon için, ham biçim karar ağacı için.
- **Neden diğer seçenekler değil:**
  - Naive Bayes: sütunları birbirinden bağımsız varsayar (ör. süre ile tutar arasında Spearman 0,62); açıklaması ağaç kadar doğrudan değildir.
  - Rastgele orman: açıklanabilirliği düşüktür; red gerekçesi üretmek zorlaşır.
  - SVM ve yapay sinir ağı: ders kapsamı dışındadır.
- **Tarih:** 09.12.2026

### K32 — Hiperparametre arama yöntemi (karar 5.2)
- **Karar:** **GridSearchCV** (küçük bir ızgaradaki tüm birleşimler), yalnızca eğitim verisinde.
- **Gerekçe:** Izgara küçük ve veri küçük olduğu için tüm birleşimleri denemek mümkündür; sonuç her çalıştırmada aynıdır ve süreç kolayca açıklanır.
- **Neden diğer seçenekler değil:** RandomizedSearchCV büyük ızgaralar için uygundur ve en iyi birleşimi kaçırabilir; elle ayar, seçimin tarafsız yapıldığını göstermeyi zorlaştırır.
- **Tarih:** 09.12.2026

### K33 — Denenecek hiperparametre değerleri (karar 5.3)
- **Karar:**

| Model | Hiperparametre | Değerler |
|---|---|---|
| Karar ağacı | `max_depth` | 2, 3, 4, 5, 6 |
| Karar ağacı | `min_samples_leaf` | 10, 20, 40 |
| Lojistik regresyon | `C` (düzenlileştirme tersi) | 0,01 · 0,1 · 1 · 10 |

- **Gerekçe:** 6'dan derin bir ağaç okunabilir olmaktan çıkar ve açıklanabilirlik amacını kaybeder. Yapraktaki en az kişi sayısı, kuralların çok küçük gruplara dayanmasını önler. `C` değerleri çok sıkı düzenlileştirmeden çok esnek modele kadar dört büyüklük basamağını kapsar.
- **Tarih:** 09.12.2026

### K34 — Hiperparametre seçim ölçütü (karar 5.4)
- **Karar:** **ROC AUC** (çapraz doğrulama ortalaması).
- **Gerekçe:** İş iki adıma ayrıldı: Aşama 5'te model, başvuruları riske göre doğru **sıralamalı** (ROC AUC bunu eşikten bağımsız ölçer); Aşama 6'da bu sıralamanın **nereden kesileceği** (eşik) 5:1 maliyetine göre seçilir. Böylece hiperparametre seçimi, sonradan seçilecek eşiğe bağlanmaz.
- **Neden diğer seçenekler değil:**
  - Doğruluk: bu problemde yanıltıcıdır ("herkese ver" %70 doğrulukla en pahalı kuraldır).
  - Sabit bir eşikteki maliyet: hiperparametre seçimini Aşama 6'da seçilecek eşikle karıştırır.
- **Tarih:** 09.12.2026

### K35 — Pozitif sınıf (karar 6.1)
- **Karar:** **kötü = 1**, iyi = 0.
- **Gerekçe:** Pahalı hata (maliyet 5) kötü müşteriyle ilgilidir; pozitif sınıf "kötü" olunca duyarlılık (recall) gibi ölçütler doğrudan "kötü müşterilerin ne kadarını yakaladık?" sorusunu cevaplar.
- **Tarih:** 09.12.2026

### K36 — Çapraz doğrulama katman sayısı (karar 6.2)
- **Karar:** **5 katlı tabakalı** çapraz doğrulama (`StratifiedKFold`, karıştırmalı, `random_state=42`); tüm modeller ve tüm deneyler aynı katmanları kullanır.
- **Gerekçe:** 800 kişilik eğitim kümesinde her doğrulama katmanı 160 kişi ve yaklaşık 48 kötü müşteri içerir; maliyet hesabı için yeterince kötü müşteri kalır.
- **Neden 10 kat değil:** Her katmanda yalnızca yaklaşık 24 kötü müşteri kalırdı; katman başına maliyet tahmini daha oynak olurdu.
- **Tarih:** 09.12.2026

## Yapılan işler ve sonuçlar (09.12.2026)
Kod: `notebooks/BSM429_e1_Adim3_ve_sonrasi.ipynb`, bölüm 8–13 (defter baştan sona hatasız çalıştırıldı). Tüm ayar seçimleri **yalnızca eğitim kümesinde** (800 başvuru) 5 katlı tabakalı çapraz doğrulamayla yapıldı; test kümesine dokunulmadı. Her katmanda ön işleme ve model, yalnızca o katmanın eğitim kısmına yeniden fit edildi (`Pipeline` + `GridSearchCV`).

**Çapraz doğrulama katmanları:** 5 katmanın her birinde doğrulama kısmı 160 başvuru, 48 kötü.

### Karar ağacı — 15 birleşimin CV ROC AUC ortalamaları
| max_depth \ min_samples_leaf | 10 | 20 | 40 |
|---|---|---|---|
| 2 | 0,671 | 0,671 | 0,682 |
| 3 | 0,702 | 0,691 | 0,716 |
| 4 | 0,715 | 0,708 | 0,724 |
| 5 | 0,714 | 0,723 | 0,727 |
| 6 | 0,710 | 0,726 | **0,732** |

En iyi birleşim (derinlik 6, yaprakta en az 40) ızgaranın sınırındadır. Daha derin ağaçlar okunabilirlik nedeniyle denenmedi (K33); derinlik 4'ten sonra fark küçüktür (0,72–0,73). Seçilen ağaç 16 yapraklıdır (çizim: `ekran_goruntuleri/karar_agaci.png`).

### Lojistik regresyon — CV ROC AUC
| C | 0,01 | 0,1 | 1 | 10 |
|---|---|---|---|---|
| CV ROC AUC (ort.) | 0,769 | **0,779** | 0,771 | 0,765 |

### İki modelin karşılaştırması (eğitimde 5 katlı CV, varsayılan ayarlar)
| Model | En iyi ayar | CV ROC AUC (ort.) | Std |
|---|---|---|---|
| Karar ağacı | max_depth = 6, min_samples_leaf = 40 | 0,732 | 0,063 |
| Lojistik regresyon | C = 0,1 | 0,779 | 0,056 |

Lojistik regresyon başvuruları daha iyi sıralıyor; ancak fark (0,047), katmanlar arası standart sapmayla (≈ 0,06) aynı büyüklüktedir, bu yüzden üstünlük kesin değildir. Bu tablo yalnızca sıralama kalitesini karşılaştırır; maliyet karşılaştırması Aşama 6'dadır.

### Açıklanabilirlik — karar ağacından iki kural (eğitim verisi yaprakları)
(Ağaç kuralları ve katsayı cümleleri grup tarafından 10.12.2026'da onaylandı.)
1. **Red kuralı:** Hesap durumu "hesap yok" değilse, kredi süresi 15,5 aydan uzunsa, birikim 100 DM'nin altındaysa, taksit oranı 3 veya 4 ise ve tutar 3.697 DM'nin üzerindeyse model "kötü" diyor; çünkü eğitim verisinde bu özellikleri taşıyan 40 başvurunun 31'i (%78) krediyi geri ödememiş.
2. **Kabul kuralı:** Hesap durumu "hesap yok", başka taksitli borcu yok, kredi geçmişi "kritik hesap / başka bankada kredi" ve süre 16,5 ay veya kısaysa model "iyi" diyor; çünkü bu gruptaki 52 başvurunun hiçbiri temerrüde düşmemiş.

Varsayılan eşikte (0,5) ağacın yalnızca iki yaprağı "kötü" der; eşiğin maliyete göre ayarlanması Aşama 6'nın konusudur.

### Açıklanabilirlik — lojistik regresyon katsayıları
| En büyük pozitif (riski artıran) | Katsayı | Oran (e^k) | En büyük negatif (riski azaltan) | Katsayı | Oran (e^k) |
|---|---|---|---|---|---|
| hesap_durumu: < 0 DM | +0,508 | 1,66 | hesap_durumu: hesap yok | −0,707 | 0,49 |
| sure_ay (log, ölçekli) | +0,482 | 1,62 | kredi_gecmisi: kritik hesap / başka bankada kredi | −0,535 | 0,59 |
| birikim: < 100 DM | +0,463 | 1,59 | amac: araba (ikinci el) | −0,419 | 0,66 |
| amac: eğitim | +0,405 | 1,50 | istihdam_suresi: 4–7 yıl | −0,353 | 0,70 |
| istihdam_suresi: < 1 yıl | +0,358 | 1,43 | birikim: bilinmiyor / birikim yok | −0,326 | 0,72 |

1. Hesabı eksi bakiyede (< 0 DM) olan başvuru için model riski artırıyor: katsayı +0,51, yani diğer özellikler aynıyken kötü olma oddsu yaklaşık 1,66 katına çıkıyor.
2. Bu bankada hesabı olmayan başvuru için model riski azaltıyor: katsayı −0,71, odds yaklaşık 0,49 katına (yarıya) iniyor — Aşama 2'deki kötü oranıyla (%11,7) tutarlı.

Tüm kategoriler one-hot ile ayrı sütun olduğu ve model düzenlileştirildiği için katsayılar bir referans kategoriye göre değil, yaklaşık etki olarak okunmalıdır. "Kritik hesap / başka bankada kredi" için katsayının negatif çıkması, Aşama 2'deki ters sezgi bulgusuyla (olası seçilim yanlılığı) aynı yöndedir.
