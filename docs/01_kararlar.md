# Karar Kaydı — BSM 429 / e1

> Kural: Kararları **grup** verir. Asistan seçenekleri ve kanıtı sunar, seçim yapmaz.
> Her karar verildiğinde: Durum → ✅, karar + **gerekçe** + tarih yazılır. Gerekçe rapora aynen girer.

## ✅ Verilmiş kararlar

| # | Karar | Gerekçe | Tarih |
|---|---|---|---|
| K1 | Proje **e – Kredi Skorlama ve Risk**, varyant **e1 – Maliyet Duyarlı Karar** | Veri belgesinde hazır bir maliyet matrisi (5:1) var ve e1 doğrudan bunun üzerine kurulu; veri küçük ve boş hücre içermiyor (1000×21); kredi kararı gerçek bir iş kararı ve etik boyutu var | 15.10.2026 (mail) · onay 22–23.10.2026 |
| K2 | Yedek tercih e3 (Açıklanabilir Red) | Aynı veri; e1 dolu olursa diye. e1 onaylandığı için kullanılmadı | 15.10.2026 |
| K3 | Veri dosyası `german.data` (german.data-numeric değil) | Özgün kategorik kodlar → kodlama kararlarını kendimiz verip gerekçelendirebiliriz | 15.10.2026 |
| K4 | l1 (trafik) konusu seçilmedi | e1'e göre yaklaşık iki kat emek: zaman serisi sızıntı riski, gizli eksikler, güçlü taban çizgisi | 15.10.2026 |
| K5 | YZ kullanım yaklaşımı: kodu YZ yazar, ekip her hücreyi anlayıp kararları verir | Yönerge: açıklanamayan kısım puan almaz; puan kararlar ve gerekçeler üzerinde | 23.10.2026 |
| K6 (0.1) | Kod GitHub'da; defter yerelde çalıştırılır | Önceki ML dersinde Colab'da eğitim çok uzun sürdü; yerel donanım yeterli | 02.12.2026 |
| K10 (0.1 eki) | GitHub deposu şimdilik **özel**; proje sonunda herkese açık yapılacak | — | 05.12.2026 |
| K11 (1.1) | Başarı ölçütü: **başvuru başına ortalama maliyet**, iki kademe — asgari hedef ≤ **0,63** ("herkesi reddet" 0,70'ten %10 düşük), iyi hedef ≤ **0,525** (%25 düşük). 0,70 kademe değil, taban çizgisi | 0,70 zaten doğal taban (her modelde var), bu yüzden asgari kademe ondan anlamlı biçimde düşük seçildi; %10 ≈ 200 kişilik testte 14 maliyet puanı (~3 kötü kişi) → şans farkından ayrışır. İyi hedef Statlog projesinin en iyi sonucu seviyesinde (Discrim 0,535, Logdisc 0,538). Başvuru başına yazıldı → bölme oranından bağımsız. Hedef model kurulmadan önce belirlendi | 05.12.2026 |
| K12 (1.2) | Kısıtlar: (1) veri küçük, (2) veri eski (1973–1975; düzeltme 10.12) ve Almanya'ya ait, (3) ayrımcılık yasağı, (4) red gerekçesi açıklanabilmeli, (5) maliyet matrisi sabit. "Proje süresi" kısıt olarak yazılmadı | Her biri projede zaten var olan bir bölüme bağlanıyor (CV ve temkinli yorum, veri kalitesi, karar 3.6 ve Aşama 9, açıklanabilir model ve katalog sorusu 3, "neye güvenmiyorum"); yönergenin veri/hukuk/etik/bütçe türlerini kapsıyor. Süre bankanın değil öğrencilerin kısıtı, mazeret gibi okunabilir | 05.12.2026 |
| K13 (0.3 güncelleme) | 07.12.2026'dan itibaren Selim ve Bilal kalan aşamaları **birlikte** (çevrim içi toplantıda) yürütüyor | — | 07.12.2026 |
| K14 (2.2) | Sütun adları ve kategori etiketleri **Türkçe** | — (ayrıntılı gerekçe gerekmiyor; ders, defter ve rapor Türkçe) | 08.12.2026 |
| K15 (2.3) | Ölçek türleri: `hesap_durumu` sıralı (‘hesap yok’ sıra dışı), `birikim` sıralı (‘bilinmiyor / yok’ sıra dışı), `meslek` sıralı (nitelik düzeyi) | Ölçek türü değerlerin anlamından belirlenir: bakiye ve birikim aralıkları doğal bir sıra taşır, ancak ‘hesap yok’ ve ‘bilinmiyor’ bu sıranın hiçbir yerine konamaz → en dürüst tanım "sıralı + sıra dışı kategori". Meslekte nitelik düzeyi doğal bir sıradır; kötü oranının bu sırayı izlememesi (%32, %28, %30, %35) ölçek türünü değiştirmez, kodlama kararında (3.3) ele alınır | 08.12.2026 |
| K16 (2.1) | Defterdeki altı görselin hepsi rapora girer: hedef dağılımı, A (sürekli sütun dağılımları), B (hesap durumu ve kredi geçmişine göre kötü oranı), C (amaca göre kötü oranı), D (Spearman korelasyonu), kutu grafikleri | — | 08.12.2026 |
| K17 (3.1) | ‘hesap yok’, ‘birikim bilinmiyor / yok’, ‘mülk bilinmiyor / yok’ **anlamlı kategori** olarak kalır, doldurulmaz | Boş değil, gerçek cevap; kötü oranları %11,7 / %17,5 / %43,5 (genel %30) → bilgi taşıyor. En sık değerle doldurma: hesapta en sık değer zaten ‘hesap yok’; birikimde 183 kişiyi %36'lık gruba, mülkte en riskli 154 kişiyi %30,7'lik gruba taşırdı | 09.12.2026 |
| K18 (3.2) | Satır silinmez; `sure_ay`, `kredi_tutari`, `yas` sütunlarına **log dönüşümü** (Pipeline içinde) | Aykırılar gerçekçi ve en riskli başvurular (kötü oranı %57 / %54). Silme 116 satır ve 67 kötüyü (kötülerin ~%22'si) atardı. Log sırayı korur, geri alınabilir, çarpıklığı 1,95→0,13 / 1,09→−0,13 / 1,02→0,42 indirir; parametre öğrenmez → sızıntı yok. Kural: çarpıklık > 1 olan sürekli sütunlar (H03 testi ortalama÷medyan: tutar 1,41, süre 1,16). Ağacı etkilemez, LR'yi etkiler | 09.12.2026 |
| K19 (3.3) | `hesap_durumu`, `birikim`, `istihdam_suresi`, `meslek` **one-hot** kodlanır | Sıra sayısı eşit adım varsayar; veri desteklemiyor: ‘hesap yok’ / ‘bilinmiyor’ için doğru sayı yok, istihdamda basamaklar kısmen ters, meslekte risk sırayı izlemiyor. Bedel 4→18 sütun, kabul edilebilir. H03 genel kuralı "sıralı → etiket"; bilinçli sapma, gerekçe raporda (kural uygulanabilen yerde izlendi: K26) | 09.12.2026 |
| K20 (3.4) | Eğitimde 20'den az görülen kategoriler Pipeline içinde otomatik "nadir" kategorisinde birleşir (`OneHotEncoder(min_frequency=20)`) | 7–10 kişilik gruplardan öğrenilen oranlar şans (ör. yeniden eğitim: 9 kişi, 1 kötü). Elle bölme öncesi birleştirme tüm veriden sayım demek → kurala aykırı. Dört nadir amaç birleşince ~55 kişi, ~%33 | 09.12.2026 |
| K21 (3.6) | `yas`, `medeni_durum_cinsiyet`, `yabanci_isci` ana modelde **kullanılmaz** (not 10.12: UCI'ya göre cinsiyet bu sütundan güvenilir çıkarılamaz); yaş yalnızca başvuru öncesi yasal uygunluk kontrolünde (18+); cinsiyet model dışında, yalnız Aşama 9 analizi için | Model kişiyi grubuyla yargılardı (18–25 %42, kadın %35 / erkek %28; 310 kadından 201'i iyi). Değiştirilemez özellikler; fark tarihsel eşitsizlik olabilir. K12 kısıt 3 ve 4 ile tutarlı. Yabancı işçi "hayır" 37 kişi → güvenilmez. Bedel (maliyet) ve proxy riski Aşama 9'da ölçülecek | 09.12.2026 |
| K22 (3.5) | `medeni_durum_cinsiyet` modelden tamamen çıkar (K21 sonucu) | Her değeri cinsiyeti açığa çıkarıyor; kadınlarda medeni durumlar birleşik → temiz bölünemez; bölünse cinsiyet gizli olarak kalırdı | 09.12.2026 |
| K23 (3.7) | StandardScaler (yalnız LR; one-hot ölçeklenmez; eğitimde fit) | Log sonrası çarpıklık küçük → ortalama/std uygun. MinMax tek uç değere duyarlı; Robust'a log sonrası gerek yok. Ölçekleme LR katsayılarını karşılaştırılabilir kılar | 09.12.2026 |
| K24 (3.8) | %80 / %20, stratified, random_state=42 (eğitim 800 / 240 kötü; test 200 / 60 kötü) | Eşik ve hiperparametre seçimi eğitimde CV ile → büyük eğitim kümesi; K11 ve K12 bu bölmeye göre yazıldı. 70/30 eğitimi 700'e düşürürdü | 09.12.2026 |
| K25 | Aşama 3 ve sonrası kodu ayrı defterde | — | 09.12.2026 |
| K26 (3.3 eki) | `taksit_orani`, `ikamet_suresi` sayısal (1–4) + StandardScaler, one-hot değil | Belge 'numerical' diyor; taksit oranında kötü oranı düzenli artıyor (%25→%33); ikamet süresinde fark yok. One-hot 8 sütun ekler, bilgi eklemez. (Grup asistanın önerisini benimsedi) | 09.12.2026 |
| K27 (4.1) | Gözetimsiz analiz: **OLAP / pivot** | Yönerge Power BI'ı "rapor ve OLAP" aracı sayıyor, `.pbix` zorunlu → Aşama 4 ve zorunlu çıktı tek işle; görsel ve sunulabilir. Birliktelik kuralı aralıklama + ek kütüphane ister, `.pbix` yine ayrıca gerekir | 09.12.2026 |
| K28 (4.2) | Satır: hesap_durumu · Sütun: süre grubu (≤12, 13–24, 25–36, >36 ay) · Filtre: amac · Ölçüt: kişi sayısı, kötü oranı | Hesap ve süre Aşama 2'de en güçlü iki işaret; amaç bankaya doğal filtre; süre grupları yıllık | 09.12.2026 |
| K29 (4.3) | Araç: Power BI Desktop | — | 09.12.2026 |
| K30 (4.4) | Pivot tüm veride (1000) | Betimleyici, Aşama 2 ile tutarlı; ön işleme kararları önceden verildi; sonuçlar model/eşik seçiminde kullanılmaz | 09.12.2026 |
| K31 (5.1) | Modeller: **karar ağacı + lojistik regresyon** | Tablo verisi, karışık tipler; ağaç ders kapsamında (H6–H7), LR H1–H10 notlarında yok ama yönerge açıklanabilir model olarak anıyor (düzeltme 10.12); ikisi de olasılık üretir (eşik taraması için), açıklanabilir (ağaç → kural cümlesi, LR → katsayılar); ön işleme hattı ikisine hazır. NB bağımsızlık varsayar; RF açıklanamaz; SVM/YSA ders dışı | 09.12.2026 |
| K32 (5.2) | GridSearchCV, yalnız eğitimde | Küçük ızgara + küçük veri → tüm birleşimler; tekrarlanabilir, açıklaması kolay | 09.12.2026 |
| K33 (5.3) | Ağaç: max_depth 2–6, min_samples_leaf 10/20/40; LR: C 0,01/0,1/1/10 | 6'dan derin ağaç okunamaz; küçük yapraklar kuralı küçük gruba dayandırır | 09.12.2026 |
| K34 (5.4) | Hiperparametre seçim ölçütü: **ROC AUC** | Aşama 5 sıralama kalitesi, Aşama 6 maliyetle eşik; doğruluk yanıltıcı, sabit eşikte maliyet iki aşamayı karıştırır | 09.12.2026 |
| K35 (6.1) | Pozitif sınıf: **kötü = 1** | Pahalı hata (5) kötü müşteriyle ilgili; recall doğrudan "kötülerin ne kadarını yakaladık" olur | 09.12.2026 |
| K36 (6.2) | 5 katlı tabakalı CV, shuffle, random_state=42; tüm deneylerde aynı katmanlar | Katman başına ~48 kötü; 10 katta ~24 → maliyet oynak | 09.12.2026 |
| K37 (6.3) | Ana ölçüt maliyet; ikincil **duyarlılık (kötü)**, yanında her zaman **kesinlik**; F1/F2 yalnız karşılaştırma | Pahalı hatayı doğrudan ölçer, kolay açıklanır; recall tek başına "herkesi reddet"le %100 olur → kesinlik yanında. Kanıt (LR OOF): eşik 0,5→1/6 maliyet 763→415, doğruluk %76→%58 | 10.12.2026 |
| K38 (6.4) | Eşik eğitimdeki **OOF olasılıklarında** seçilir (5 kat, K36) | 800 kişinin hepsi; ayrı doğrulama ~60 kötüyle oynak ve modeli 600'e düşürür. Dürüstlük notu: aynı katmanlar hiperparametre seçiminde de kullanıldı → hafif iyimser, test gösterecek | 10.12.2026 |
| K39 (6.5) | Eşik 0,01–0,99, adım 0,01; en düşük OOF maliyeti seçilir; teorik 1/6 ayrı satır | 0,05 kaba (LR 409 vs 404); her olasılığı denemek tırtıklı + gürültüye uyma riski. Ön gözlem: LR dip düz (0,17–0,21); ağaç 57 farklı olasılık → sıçramalı | 10.12.2026 |
| K40 (6.6) | Sınıf ağırlığı: **5:1** (maliyet matrisinden, ana) + **balanced** (karşılaştırma); Aşama 5 hiperparametreleri aynen | 5:1 belgeden; balanced yalnız sıklık (≈2,3) ve maliyeti bilmez. OOF eşik 0,5: LR 763/555/394, ağaç 759/595/485. Tek değişken değişsin. (Öneri benimsendi) | 10.12.2026 |
| K41 (6.7) | Ağırlık + eşik birlikte: **evet**, ayrı satır | İki çözümün ikame olduğunu gösterir: 5:1 LR'de en iyi eşik 0,48 ≈ 0,5. (Öneri benimsendi) | 10.12.2026 |
| K42 (6.8) | Teste **yalnız kazanan** (+ iki taban çizgisi); kazanan test açılmadan önce OOF en düşük maliyetle seçilip yazılır | Test tek model için bir kez; tek sayı K11 hedefleriyle karşılaştırılır, kolay açıklanır. Tüm satırlarla teste bakmak savunmayı zorlaştırır; e1 karşılaştırması eğitimdeki aynı 5 katmanda (OOF) | 10.12.2026 |
| K43 (7.1) | Kümeleme sütunları: **sure_ay, kredi_tutari, taksit_orani** (süre/tutar log) + **z-skoru**; hedef yalnız profilde | Ders notu (H10): uzaklıktan önce ölçekle; kategorik sütunlar k-ortalamalara girmez. Bu üç sütun kredi tipini anlatır; ikili/sayım sütunları yapay küme üretiyordu. Siluet: 6 sayısal 0,18–0,23 → 3 sütun 0,29–0,36. (Selim seçimi asistana bıraktı, H10'a dayanarak) | 10.12.2026 |
| K44 (7.2) | **k-ortalamalar** (k-means++, n_init=10, rs=42); kararlılık testi: Ward, min-maks, farklı tohum (ARI) | H10: çoklu başlatma; "başka algoritma/ölçekleme/k ile profil tekrar ediyorsa bulgudur". DBSCAN parametreye çok duyarlıydı | 10.12.2026 |
| K45 (7.3) | k = 2–8; dirsek + siluet (+DB, CH) + yorumlanabilirlik; yakın adaylarda kararlı olan | H10: dirsek belirsiz olabilir, ölçütler daraltır, son kararı kullanım verir | 10.12.2026 |
| K46 (7.4) | Hassas sütunlar kümelemeye girmez; **tüm veri** (1000); sonuçlar başka seçimde kullanılmaz | K21 + H10 Strava vakası; betimleyici (K30 gibi) | 10.12.2026 |
| K47 (8.1) | Anomali: **mantık kurallarıyla bağlamsal aykırılık** (4 kural); IF/LOF yalnız kısa kontrol; satırlar silinmez/düzeltilmez | Ön kontrolde gerçek çelişkiler bulundu (102 başvuru, %10) → "uygun değil" doğru olmazdı. Kurallar açık, tek tek doğrulanabilir; H1/H2/H3 ile uyumlu. IF/LOF kararsız (3/20 ortak), etiket yok, eşik keyfî. Yorum: büyük olasılıkla kodlama hatası (UCI 2019: ciddi kodlama hataları) | 10.12.2026 |
| K48 (9.1) | Etik kapsamı: teorik tartışma + vekil testi + **yaş gruplarına göre red ve hata oranları** + "yaş dahil" karşılaştırma modeli | Katalog sorusu 2 "varsaymayın — kontrol edin"; K21'de bedel ve vekil riskinin ölçüleceği yazılmıştı. Yalnız teori, gençlere karşı farkı göstermezdi. (Öneri benimsendi) | 11.12.2026 |
| K49 (9.2) | Vekil testi: 17 model sütunundan **"yaş ≤ 25"i tahmin eden lojistik regresyon**, OOF ROC AUC + katsayılar | Vekillik çoğu zaman birkaç sütunun birlikte taşıdığı bilgidir (H07 Amazon); tek tek korelasyon bunu kaçırır. AUC tek sayı, 0,5 = vekil yok. (Öneri benimsendi) | 11.12.2026 |
| K50 (9.3) | Grup analizi **eğitimde, kazananın OOF kararlarıyla** (800); test kullanılmaz | Test bir kez kullanıldı (K42); testte 25 yaş ve altı yalnızca 44 kişi (20 kötü) → oranlar güvenilmez. OOF her kişi için modelin görmediği tahmindir. (Öneri benimsendi) | 11.12.2026 |
| K51 (9.4) | **Cinsiyet ve yabancı işçi incelenmez**, gerekçe yazılır | Cinsiyet medeni durum kodundan güvenilir çıkarılamaz (UCI 2019; K47) → yanlış gruplar. "Yabancı işçi değil" eğitimde 31 kişi. (Öneri benimsendi) | 11.12.2026 |
| K52 (9.5) | Red gerekçesi **kazanan lojistik regresyondan**: kişinin kendi özelliklerinden riske en çok katkı yapan 3 tanesi; eğitimden 3 örnek | Kararı veren model bu; ağaç kuralı kazananın kararını açıklamaz. LR katkısı (katsayı × ortalamadan fark) doğrudan okunur. Test kullanılmaz. (Öneri benimsendi) | 11.12.2026 |
| K53 (10.1) | Sunum **slaytla** (PowerPoint, 14 slayt; her slaytta bir görsel ve kısa metin, altında konuşma notu) | Grup asistanın önerisine itiraz etmedi | 11.12.2026 |
| K54 (10.2) | Sunumda ve raporun iş bölümü notunda: **Adım 1–5 Selim Altın, Adım 6–10 Bilal Alsayad** | Grubun seçimi | 11.12.2026 |
| K7 (0.2) | Son rapor Word'de | — (ayrıntılı gerekçe gerekmiyor) | 02.12.2026 |
| K8 (0.3, kısmi) | Aşama 0–1'i Selim yürütür; kalan iş bölümü sonra | — | 02.12.2026 |
| K9 (0.4) | Alt raporlar (`alt_raporlar/`) Türkçe | Son rapor Türkçe; metin doğrudan aktarılabilir | 02.12.2026 |

## 🔶 Bekleyen kararlar

> claude.ai konuşmasında bunların **hiçbiri** kayda geçmedi. Selim'e sor — belki konuşma dışında verildi.

### Aşama 0 — Hazırlık
| # | Karar | Seçenekler | Durum |
|---|---|---|---|
| 0.1 | Kod nerede saklanacak | — | ✅ K6 |
| 0.2 | Rapor nerede yazılacak | — | ✅ K7 |
| 0.3 | İş bölümü (Aşama 2 ve sonrası) | (öneri CLAUDE.md §8'de) | kısmi (K8) — kalanı bekliyor |
| 0.4 | Alt raporların dili | — | ✅ K9 |

### Aşama 1 — İş problemi
| 1.1 | Sayısal başarı hedefi | — | ✅ K11 |
| 1.2 | Hangi kısıtlar yazılacak | — | ✅ K12 |

### Aşama 2 — Veri anlayışı
| 2.1 | Rapora girecek 4+ görsel | — | ✅ K16 (altısı da) |
| 2.2 | Sütun adlarının dili | — | ✅ K14 (Türkçe) |
| 2.3 | Ölçek türü (*) işaretli sütunlar: hesap_durumu, birikim, meslek | — | ✅ K15 |

### Aşama 3 — Ön işleme (20 puan)
| 3.1 | A14 "hesap yok", A65 "birikim bilinmiyor", A124 "mülk yok" | — | ✅ K17 (anlamlı kategori) |
| 3.2 | Aykırı değerler (süre, tutar) | — | ✅ K18 (sakla + log) |
| 3.3 | Sıralı görünen sütunlar (1, 6, 7, 17) | — | ✅ K19 (one-hot) |
| 3.3-ek | `taksit_orani`, `ikamet_suresi` (1–4 kodlu) modelde nasıl | — | ✅ K26 (sayısal) |
| 3.4 | Nadir kategoriler | — | ✅ K20 (Pipeline içinde, min_frequency=20) |
| 3.5 | Sütun 9 (medeni durum + cinsiyet) | — | ✅ K22 (tamamen çıkar) |
| 3.6 | Hassas sütunlar (yaş, cinsiyet, yabancı işçi) ana modelde | — | ✅ K21 (çıkar) |
| 3.7 | Ölçekleme yöntemi (yalnız LR için) | — | ✅ K23 (Standard) |
| 3.8 | Bölme oranı | — | ✅ K24 (80/20) |

### Aşama 4 — Gözetimsiz analiz
| 4.1 | Yöntem | — | ✅ K27 (OLAP / pivot) |
| 4.2 | Pivot boyutları | — | ✅ K28 |
| 4.3 | Araç | — | ✅ K29 (Power BI) |
| 4.4 | Hangi veri | — | ✅ K30 (tüm veri) |

### Aşama 5 — Modeller
| 5.1 | Hangi modeller (en az 2, biri açıklanabilir) | — | ✅ K31 (ağaç + LR) |
| 5.2 | Hiperparametre arama | — | ✅ K32 (GridSearchCV) |
| 5.3 | Ağaç derinliği aralığı | — | ✅ K33 |
| 5.4 | Hiperparametre seçim ölçütü | — | ✅ K34 (ROC AUC) |

### Aşama 6 — Değerlendirme + e1 (25 puan)
| 6.1 | Pozitif sınıf | — | ✅ K35 (kötü = 1) |
| 6.2 | CV katman sayısı | — | ✅ K36 (5 kat) |
| 6.3 | İkincil ölçüt | — | ✅ K37 (recall + kesinlik) |
| 6.4 | Eşik hangi veride seçilecek (test ASLA) | — | ✅ K38 (OOF) |
| 6.5 | Eşik tarama aralığı ve adımı | — | ✅ K39 (0,01–0,99, adım 0,01) |
| 6.6 | Sınıf ağırlığı | — | ✅ K40 (ikisi de) |
| 6.7 | Ağırlık + eşik birlikte ek deney | — | ✅ K41 (evet) |
| 6.8 | Teste hangi yapılandırma(lar) girer | — | ✅ K42 (yalnız kazanan + tabanlar) |

### Aşama 7 — Kümeleme
| 7.1 | Hangi sütunlar | — | ✅ K43 (3 kredi sütunu) |
| 7.2 | Algoritma | — | ✅ K44 (k-means + kararlılık) |
| 7.3 | k aralığı | — | ✅ K45 (2–8) |
| 7.4 | Hassas sütunlar / veri | — | ✅ K46 |

### Aşama 8 — Anomali
| 8.1 | Anomali yöntemi | ✅ K47 (mantık kuralları) |

### Aşama 9 — Etik
| 9.1 | Derinlik | — | ✅ K48 |
| 9.2 | Proxy testi yöntemi | — | ✅ K49 |
| 9.3 | Grup analizi verisi | — | ✅ K50 |
| 9.4 | Cinsiyet / yabancı işçi | — | ✅ K51 |
| 9.5 | Red gerekçesi | — | ✅ K52 |

### Aşama 10 — Sunum
| 10.1 | Biçim | — | ✅ K53 (slayt) |
| 10.2 | Kim hangi bölümü sunar | — | ✅ K54 (Selim 1–5, Bilal 6–10) |
