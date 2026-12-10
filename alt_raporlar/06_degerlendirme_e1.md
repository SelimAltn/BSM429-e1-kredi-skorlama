# Aşama 6 — Değerlendirme ve e1 (Maliyet Duyarlı Karar)

## Alınan kararlar

### K35 ve K36 (Aşama 5'te verildi)
Pozitif sınıf **kötü = 1** (K35); **5 katlı tabakalı** çapraz doğrulama, tüm deneylerde aynı katmanlar (K36). Ayrıntı: `05_siniflandirma.md`.

### K37 — İkincil ölçüt (karar 6.3)
- **Karar:** Ana ölçüt **toplam maliyet** (ve başvuru başına maliyet). İkincil ölçüt **kötüler için duyarlılık (recall)**; her zaman yanında **kesinlik (precision)** verilir. F1 ve F2 tabloda yalnızca karşılaştırma için gösterilir.
- **Gerekçe:** Pahalı hata (maliyet 5) kötü müşteriye kredi vermektir; duyarlılık doğrudan "kötü müşterilerin ne kadarını yakaladık?" sorusunu cevaplar ve en kolay açıklanan ölçüttür. Tek başına duyarlılık "herkesi reddet" kuralıyla %100 yapılabildiği için kesinlik ("reddettiklerimizin ne kadarı gerçekten kötü?") her zaman yanında raporlanır.
- **Kanıt (lojistik regresyon, eğitimde çapraz doğrulama tahminleri):**

| Eşik | Toplam maliyet | Doğruluk | Duyarlılık (kötü) | Kesinlik |
|---|---|---|---|---|
| 0,5 (varsayılan) | 763 | %76 | %41 | %65 |
| 1/6 ≈ 0,17 (teorik) | 415 | %58 | %92 | %41 |

  Maliyet neredeyse yarıya inerken doğruluk düşüyor; doğruluk bu problemde yanlış yönü gösterir.
- **Neden diğer seçenekler değil:** F1 iki hata türüne eşit ağırlık verir, 5:1 maliyet farkını yansıtmaz. F2 duyarlılığa daha çok ağırlık verir ve maliyetle uyumludur, ancak açıklaması daha zordur; bu yüzden yalnızca karşılaştırma için tabloda yer alır.
- **Tarih:** 10.12.2026

### K38 — Eşiğin seçildiği veri (karar 6.4)
- **Karar:** Eşik, eğitim kümesindeki **çapraz doğrulama dışı (out-of-fold, OOF) olasılıklar** üzerinde seçilir: 800 başvurunun her biri, kendisini görmemiş bir modelden olasılık alır (K36'daki 5 katman). Test kümesi eşik seçiminde kullanılmaz.
- **Gerekçe:** Eğitim verisinin tamamı (800 başvuru, 240 kötü) eşik seçimine katılır; model de 800 başvurunun tamamıyla eğitilebilir.
- **Neden ayrı doğrulama kümesi değil:** Eğitimden ör. 200 başvuru ayrılsaydı eşik yalnızca yaklaşık 60 kötü müşteri üzerinden seçilirdi (oynak) ve model 600 başvuruyla eğitilirdi.
- **Sınır (dürüstlük notu):** Aynı katmanlar Aşama 5'te hiperparametre seçimi için de kullanıldı; bu yüzden OOF maliyeti hafif iyimser olabilir. Bunu, hiç dokunulmamış test kümesindeki tek değerlendirme gösterecektir.
- **Tarih:** 10.12.2026

### K39 — Eşik tarama aralığı (karar 6.5)
- **Karar:** Eşikler **0,01'den 0,99'a, 0,01 adımla** (99 eşik) taranır; seçilen eşik, OOF toplam maliyeti **en düşük** olan eşiktir. Teorik eşik **1/6** her modelde ayrı bir satır olarak tabloya eklenir.
- **Gerekçe:** 0,01 adım, eşik × maliyet grafiğini düzgün gösterir ve en düşük maliyeti yakalamaya yeter: lojistik regresyonda 0,05 adım en iyi maliyeti 409, 0,01 adım 404 buldu. Teorik eşiğin ayrı satır olması, veriden bulunan eşiği teoriyle karşılaştırmayı sağlar.
- **Ön gözlem (OOF, lojistik regresyon):** maliyet eğrisinin dibi düzdür; 0,17–0,21 arasındaki tüm eşikler en düşük maliyetin 10 puan yakınındadır. Karar ağacı yalnızca 57 farklı olasılık değeri üretir (yapraklar); bu yüzden maliyeti eşikle sıçramalı değişir (ör. 0,16 → 476, 1/6 → 464, 0,17 → 490).
- **Neden diğer seçenekler değil:** 0,05 adım kaba kalır; her gerçek olasılık değerini eşik olarak denemek grafiği tırtıklı yapar ve gürültüye göre eşik seçme riskini artırır.
- **Tarih:** 10.12.2026

### K40 — Sınıf ağırlığı (karar 6.6)
- **Karar:** İki ağırlık da denenir ve tabloda ayrı satır olur: **{iyi: 1, kötü: 5}** (veri belgesindeki maliyet matrisinden; ana çözüm) ve **`balanced`** (sınıf sıklığından; karşılaştırma için). Ağırlıklı modellerde Aşama 5'te seçilen hiperparametreler aynen kullanılır.
- **Gerekçe:** 5:1 ağırlık doğrudan veri belgesindeki maliyet oranıdır. `balanced` ağırlık yalnızca sınıf sıklığını dengeler (kötü ≈ iyinin 2,3 katı) ve maliyeti bilmez; yaygın varsayılan olduğu için karşılaştırmada gösterilir. Hiperparametrelerin sabit tutulması, her deneyde yalnızca bir şeyin değişmesini sağlar.
- **Kanıt (eğitim OOF, eşik 0,5, toplam maliyet):**

| Model | Ağırlık yok | `balanced` | 5:1 |
|---|---|---|---|
| Lojistik regresyon | 763 | 555 | 394 |
| Karar ağacı | 759 | 595 | 485 |

- **Tarih:** 10.12.2026
- **Not:** Grup bu kararda asistanın önerisini benimsedi.

### K41 — Ağırlık + eşik birlikte (karar 6.7)
- **Karar:** Evet; ağırlıklı modellere de eşik taraması uygulanır ve tabloda ayrı satır olarak gösterilir.
- **Gerekçe:** İki çözümün (eşik kaydırma ve sınıf ağırlığı) birbirinin yerine geçip geçmediğini gösterir. Ön gözlem (eğitim OOF): 5:1 ağırlıklı lojistik regresyonda en iyi eşik 0,48'dir, yani 0,5'e çok yakındır — ağırlık, eşiğin yapacağı kaydırmayı zaten yapmıştır (teoriyle uyumlu).
- **Tarih:** 10.12.2026
- **Not:** Grup bu kararda asistanın önerisini benimsedi.

### K42 — Test kümesine giren yapılandırma (karar 6.8)
- **Karar:** Test kümesinde **yalnızca kazanan yapılandırma** değerlendirilir; yanında iki taban çizgisi ("herkese ver", "herkesi reddet") hesaplanır. Kazanan, test açılmadan **önce**, eğitimdeki OOF toplam maliyeti en düşük satır olarak seçilir ve yazılır.
- **Gerekçe:** Test kümesi tek bir model için **bir kez** kullanılır; sonuç tek bir sayı olarak hedeflerle (K11: asgari ≤ 0,63, iyi ≤ 0,525) karşılaştırılır ve kolay açıklanır. Taban çizgileri model değildir, veriden bir şey öğrenmez; yalnızca sayımdır.
- **Neden tüm satırlar değil:** Test kümesine çok sayıda yapılandırmayla bakmak, kazanan önceden yazılmış olsa bile savunmayı zorlaştırır. e1'in istediği "aynı bölmede, tek tabloda" karşılaştırma, eğitimdeki aynı 5 katman üzerinde (OOF) yapılır.
- **Tarih:** 10.12.2026

## Yapılan işler ve sonuçlar (10.12.2026)
Kod: `notebooks/BSM429_e1_Adim3_ve_sonrasi.ipynb`, bölüm 14–21 (defter baştan sona hatasız çalıştırıldı). Eşik seçimi ve tüm karşılaştırmalar eğitim kümesinde, aynı 5 katmanın OOF olasılıklarıyla yapıldı. Test kümesi, kazanan seçilip yazdırıldıktan sonra **tek bir hücrede, bir kez** kullanıldı.

### Eşik × toplam maliyet grafiği (e1 ek çıktısı)
`ekran_goruntuleri/esik_maliyet.png` — iki model × üç ağırlık; seçilen eşikler, teorik eşik (1/6) ve taban çizgileri işaretli.

| Model | Ağırlık | Seçilen eşik | OOF toplam maliyet | Başvuru başına |
|---|---|---|---|---|
| Lojistik regresyon | yok | 0,21 | 404 | 0,505 |
| Lojistik regresyon | balanced | 0,34 | 397 | 0,496 |
| Lojistik regresyon | 5:1 | 0,48 | 394 | 0,492 |
| Karar ağacı | yok | 0,07 | 475 | 0,594 |
| Karar ağacı | balanced | 0,31 | 454 | 0,568 |
| Karar ağacı | 5:1 | 0,47 | 464 | 0,580 |

### Tek karşılaştırma tablosu (eğitim, OOF, 800 başvuru, aynı 5 katman)
Başvuru başına maliyet hem tüm OOF tahminlerinden hem de 5 katmanın ayrı ayrı ortalaması ± standart sapması olarak verilir (Hafta 9 proje kontrol listesi).

| Model | Çözüm | Ağırlık | Eşik | Toplam maliyet | Başvuru başına | Kat ort. ± std | Duyarlılık (kötü) | Kesinlik | Seçicilik | Doğruluk | Hedef (K11) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| — | Taban: herkese ver | — | — | 1200 | 1,500 | 1,500 ± 0,000 | 0,000 | — | 1,000 | 0,700 | — |
| — | Taban: herkesi reddet | — | — | 560 | 0,700 | 0,700 ± 0,000 | 1,000 | 0,300 | 0,000 | 0,300 | — |
| LR | Varsayılan | yok | 0,50 | 763 | 0,954 | 0,954 ± 0,205 | 0,408 | 0,649 | 0,905 | 0,756 | — |
| LR | Teorik eşik | yok | 0,167 | 415 | 0,519 | 0,519 ± 0,072 | 0,921 | 0,409 | 0,429 | 0,576 | iyi ✓ |
| LR | 1) Eşik taraması | yok | 0,21 | 404 | 0,505 | 0,505 ± 0,068 | 0,879 | 0,449 | 0,538 | 0,640 | iyi ✓ |
| LR | 2) Sınıf ağırlığı | balanced | 0,50 | 555 | 0,694 | 0,694 ± 0,144 | 0,675 | 0,495 | 0,705 | 0,696 | — |
| LR | 2) Sınıf ağırlığı | 5:1 | 0,50 | **394** | **0,492** | 0,493 ± 0,064 | 0,896 | 0,444 | 0,520 | 0,632 | iyi ✓ |
| LR | Ağırlık + eşik | balanced | 0,34 | 397 | 0,496 | 0,496 ± 0,082 | 0,900 | 0,438 | 0,505 | 0,624 | iyi ✓ |
| LR | Ağırlık + eşik | 5:1 | 0,48 | 394 | 0,492 | 0,492 ± 0,079 | 0,904 | 0,438 | 0,502 | 0,622 | iyi ✓ |
| Ağaç | Varsayılan | yok | 0,50 | 759 | 0,949 | 0,949 ± 0,237 | 0,442 | 0,544 | 0,841 | 0,721 | — |
| Ağaç | Teorik eşik | yok | 0,167 | 464 | 0,580 | 0,580 ± 0,090 | 0,883 | 0,396 | 0,421 | 0,560 | asgari ✓ |
| Ağaç | 1) Eşik taraması | yok | 0,07 | 475 | 0,594 | 0,594 ± 0,064 | 0,962 | 0,349 | 0,232 | 0,451 | asgari ✓ |
| Ağaç | 2) Sınıf ağırlığı | balanced | 0,50 | 595 | 0,744 | 0,744 ± 0,168 | 0,642 | 0,483 | 0,705 | 0,686 | — |
| Ağaç | 2) Sınıf ağırlığı | 5:1 | 0,50 | 485 | 0,606 | 0,606 ± 0,084 | 0,879 | 0,383 | 0,393 | 0,539 | asgari ✓ |
| Ağaç | Ağırlık + eşik | balanced | 0,31 | 454 | 0,568 | 0,568 ± 0,103 | 0,912 | 0,386 | 0,377 | 0,538 | asgari ✓ |
| Ağaç | Ağırlık + eşik | 5:1 | 0,47 | 464 | 0,580 | 0,580 ± 0,103 | 0,904 | 0,383 | 0,377 | 0,535 | asgari ✓ |

Katmanlar arası standart sapma (≈ 0,06–0,10 başvuru başına) en iyi satırlar arasındaki farklardan (ör. 394 ile 404 arası = 0,013) çok büyüktür: en iyi LR yapılandırmaları istatistiksel olarak ayırt edilemez.

(F1 ve F2 değerleri defterdeki tabloda yer alır.) Karar ağacında "1) Eşik taraması" satırı (0,07 → 475), teorik eşik satırından (1/6 → 464) pahalıdır: ağaç yalnızca birkaç farklı olasılık değeri ürettiği için 0,01 adımlı ızgara 1/6 ≈ 0,1667 değerine denk gelmez (K39 ön gözlemi).

### Kazanan (test açılmadan önce seçildi ve yazdırıldı)
**Lojistik regresyon · sınıf ağırlığı 5:1 · eşik 0,5** — OOF toplam maliyet 394 (başvuru başına 0,492). Kural: en düşük OOF maliyeti; eşitlikte tablodaki ilk (daha az ayar yapılan) satır ("Ağırlık + eşik, 5:1, eşik 0,48" satırı da 394'tür).

Karışıklık matrisleri ders düzenindedir (Hafta 9): satır = gerçek, sütun = tahmin, pozitif sınıf (kötü) önce.

| Eğitim, OOF | Tahmin: kötü (reddet) | Tahmin: iyi (kredi ver) |
|---|---|---|
| Gerçek: kötü | DP = 215 | YN = 25 |
| Gerçek: iyi | YP = 269 | DN = 291 |

Aynı modelin varsayılanı (ağırlık yok, eşik 0,5) ise 142 kötü başvuruya kredi veriyordu (OOF); kazanan yapılandırmada bu sayı 25'tir.

ROC (eğitim, OOF, ağırlık yok): lojistik regresyon AUC 0,778, karar ağacı AUC 0,738.

### Test kümesinde tek değerlendirme (200 başvuru, 60 kötü)
| Satır | Toplam maliyet | Başvuru başına | Duyarlılık (kötü) | Kesinlik | Seçicilik | Doğruluk | Reddedilen | Hedef (K11) |
|---|---|---|---|---|---|---|---|---|
| Taban: herkese ver | 300 | 1,500 | 0,00 | — | 1,000 | 0,700 | 0 | — |
| Taban: herkesi reddet | 140 | 0,700 | 1,00 | 0,300 | 0,000 | 0,300 | 200 | — |
| **Kazanan: LR · 5:1 · eşik 0,5** | **117** | **0,585** | 0,85 | 0,415 | 0,486 | 0,595 | 123 | **asgari ✓** |

| Test | Tahmin: kötü (reddet) | Tahmin: iyi (kredi ver) |
|---|---|---|
| Gerçek: kötü | DP = 51 | YN = 9 |
| Gerçek: iyi | YP = 72 | DN = 68 |

Test ROC AUC: 0,786.

### Yorum
- **Asgari hedef (≤ 0,63) karşılandı, iyi hedef (≤ 0,525) karşılanmadı.** Kazanan, "herkesi reddet" kuralından %16, "herkese ver" kuralından %61 daha ucuzdur.
- **OOF ile test arasındaki fark (0,492 → 0,585):** Kazananın eğitimdeki katman sonuçları 0,493 ± 0,064; test sonucu bunun yaklaşık 1,4 standart sapma üstünde. OOF iyimserdir (aynı katmanlar hiperparametre ve kazanan seçiminde kullanıldı); test küçüktür (kaçırılan tek bir kötü başvuru başvuru başına maliyeti 0,025 değiştirir). Sıralama kalitesi korundu (test AUC 0,786; CV AUC 0,779).
- **Eşik ve ağırlık birbirinin yerine geçiyor:** lojistik regresyonda eşik taraması 404, 5:1 ağırlık 394; 5:1 ağırlıklı modelde en iyi eşik 0,48 ≈ 0,5.
- **`balanced` ağırlık eşik 0,5'te yetersiz** (LR 555, ağaç 595): maliyeti değil, sınıf sıklığını dengeler.
- **Teorik eşik veriden bulunan eşiğe yakın:** LR'de 1/6 → 415, en iyi eşik 0,21 → 404.
- **Doğruluk yanıltıcı:** LR'de varsayılan eşik %76 doğrulukla 763 maliyet verirken kazanan %63 doğrulukla 394 maliyet veriyor.
- **Statlog karşılaştırması:** aynı veri ve maliyet matrisiyle en iyi sonuçlar 0,535 (Discrim) ve 0,538 (Logdisc), 10 katlı CV. Bizim sonucumuz OOF 0,492, test 0,585 — aynı büyüklükte.
