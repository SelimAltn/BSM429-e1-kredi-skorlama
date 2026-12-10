# Aşama 7 — Kümeleme

## Alınan kararlar
Grup, bu aşamanın kararlarının ders notlarına (Hafta 10 — Kümeleme I: Bölümlemeli Yöntemler) dayanarak asistan tarafından seçilmesini istedi; aşağıdaki kararlar bu şekilde verildi (10.12.2026). Kanıt sayıları tüm veride (1000 başvuru) yapılan ön denemelerdendir.

### K43 — Kümelemeye giren sütunlar ve ölçekleme (karar 7.1)
- **Karar:** Kredinin yapısını anlatan üç sayısal sütun: **`sure_ay`, `kredi_tutari`, `taksit_orani`**. Süre ve tutar log dönüşümüyle (K18), ardından üçü de **z-skoru** (StandardScaler, K23) ile ölçeklenir. Hedef (`sinif`) kümelemeye girmez; yalnızca kümeler oluştuktan sonra profilde kullanılır.
- **Gerekçe:**
  - Ders notu: uzaklıkla çalışan her yöntemden önce ölçeklenmeli; ölçekleme seçimi raporda yazılmalı. z-skoru, Aşama 3'teki ön işlemeyle (K18, K23) tutarlıdır.
  - Ders notu: k-ortalamalar yalnızca sayıların ortalamasını alabilir; kategorik sütunları sayıya çevirip k-ortalamalara vermek anlamsız ortalamalar üretir. Bu yüzden kategorik sütunlar kullanılmadı.
  - Bu üç sütun bankanın ürün tasarımıyla doğrudan ilişkilidir (vade, tutar, taksit yükü); kümeler "kredi tipi" segmentleri olarak yorumlanabilir.
  - İki değerli `bakmakla_yukumlu` (1/2) ve çoğunlukla 1–2 olan `kredi_sayisi` uzaklığı bölerek yapay kümeler oluşturuyordu (ön denemede k = 3 kümelerinden biri doğrudan "bakmakla yükümlü = 2" grubuydu).
- **Kanıt (k-ortalamalar, en iyi siluet, k = 2–8):** 6 sayısal sütun 0,18–0,23; bakmakla hariç 5 sütun 0,21–0,23; üç kredi yapısı sütunu **0,29–0,36**; tüm sütunlar one-hot ile 0,07–0,10. (Not: daha az sütun siluet değerini doğal olarak yükseltebilir; sütunlar öncelikle anlamlarına göre seçildi, siluet bu seçimi destekliyor.)
- **Neden diğer seçenekler değil:** One-hot ile tüm sütunlar uzaklığı bozuyor (siluet ≈ 0,1). k-prototypes (karışık veri) ek bir kütüphane ve ek bir ağırlık (γ) kararı gerektirir.
- **Tarih:** 10.12.2026

### K44 — Algoritma (karar 7.2)
- **Karar:** Ana yöntem **k-ortalamalar** (`KMeans`, `init="k-means++"`, **`n_init=10`**, `random_state=42`). **Kararlılık testi** olarak: (1) Ward bağlantılı hiyerarşik kümeleme, (2) min-maks ölçekleme, (3) farklı rastgele başlangıç; benzerlik **düzeltilmiş Rand indeksi (ARI)** ile ölçülür.
- **Gerekçe:** Ders notu: k-ortalamalar rastgele başlar, farklı başlangıç farklı küme verebilir → çoklu başlatma (n_init = 10). Ders notu: "Kararlılık testi: başka bir k, başka bir ölçekleme, başka bir algoritma. Profil yine çıkıyorsa bulgudur; kayboluyorsa değildir."
- **Neden DBSCAN değil:** Ön denemede sonuç parametreye çok duyarlıydı (eps = 1,0 → 3 küme + 240 gürültü; eps = 1,5 → 4 küme + 52 gürültü).
- **Tarih:** 10.12.2026

### K45 — Küme sayısı (karar 7.3)
- **Karar:** k = **2–8** denenir. Seçim ders notundaki üç yolla birlikte yapılır: **dirsek** (SSE), **siluet** (ek olarak Davies–Bouldin ve Calinski–Harabasz) ve **iş bağlamı / yorumlanabilirlik**; aday k'lar arasında **kararlılık testinde** profili tekrar eden k tercih edilir.
- **Gerekçe:** Ders notu: dirsek gerçek veride çoğu zaman belirsizdir; ölçütler aday k'ları daraltır, son kararı kullanım ve yorum verir. Siluet değerleri yakınsa yorumlanabilir ve kararlı olan seçilir (ders örneği: Pima'da k = 3).
- **Tarih:** 10.12.2026

### K46 — Hassas sütunlar ve kullanılan veri (karar 7.4)
- **Karar:** Yaş, cinsiyet ve yabancı işçi kümelemeye **girmez**. Kümeleme **tüm veride** (1000 başvuru) yapılır; sonuçlar model, eşik veya başka bir seçimde kullanılmaz.
- **Gerekçe:** K21 ile tutarlı; ders notundaki Strava vakası: kümeleme göstermek istemediğiniz grupları da bulur, kümelenen verinin kimi açığa çıkarabileceği önceden sorulmalıdır. Kümeleme hedefi görmez ve betimleyicidir (K30 ile aynı gerekçe); test kümesinin tek kullanımı Aşama 6'da tamamlandı.
- **Neden yalnızca eğitim değil:** Sonuçlar modele girdi üretmez; tüm veri daha kararlı kümeler verir ve Aşama 2 ile 4'teki betimleyici sayılarla tutarlıdır.
- **Tarih:** 10.12.2026

## Yapılan işler ve sonuçlar (10.12.2026)
Kod: `notebooks/BSM429_e1_Adim3_ve_sonrasi.ipynb`, bölüm 22–28 (defter baştan sona hatasız çalıştırıldı). Grafikler: `ekran_goruntuleri/kume_secimi.png` (dirsek ve siluet), `ekran_goruntuleri/kumeler.png` (kümeler ve kötü oranları).

### k seçimi (k-ortalamalar, n_init = 10, tüm veri)
| k | SSE | Siluet ↑ | Davies–Bouldin ↓ | Calinski–Harabasz ↑ | En küçük küme |
|---|---|---|---|---|---|
| 2 | 1892 | 0,327 | 1,22 | 584 | 453 |
| 3 | 1287 | **0,363** | 0,95 | 664 | 241 |
| 4 | 982 | 0,356 | **0,94** | **682** | 183 |
| 5 | 826 | 0,326 | 0,96 | 654 | 155 |
| 6 | 711 | 0,324 | 1,00 | 640 | 97 |
| 7 | 647 | 0,303 | 1,10 | 602 | 97 |
| 8 | 599 | 0,287 | 1,13 | 567 | 59 |

Dirsekte belirgin bir kırılma yok.

### Kararlılık testi (ARI; 1 = aynı kümeler)
| k | Ward hiyerarşik | Min-maks ölçekleme | Farklı tohum |
|---|---|---|---|
| 2 | 0,76 | 0,03 | 1,00 |
| 3 | 0,60 | 0,55 | 1,00 |
| **4** | **0,92** | **0,92** | **1,00** |
| 5 | 0,51 | 0,55 | 1,00 |
| 6 | 0,47 | 0,48 | 0,97 |
| 7 | 0,53 | 0,37 | 0,99 |
| 8 | 0,52 | 0,46 | 0,78 |

**Seçilen k = 4:** siluet en yüksek değere çok yakın (0,356 / 0,363), Calinski–Harabasz ve Davies–Bouldin en iyi, üç kararlılık testinin üçünde de ARI ≥ 0,92 (k = 3'te 0,55–0,60) ve dört küme yorumlanabilir.

### Segment profilleri
| Küme | Kişi | Süre (medyan) | Tutar (medyan) | Taksit oranı (medyan) | Kötü oranı | Tarif |
|---|---|---|---|---|---|---|
| K1 | 195 | 12 ay | 2.039 DM | 2 | %19 | Kısa vadeli, orta tutarlı ve taksiti gelirine göre hafif kredi alanlar — en güvenli segment |
| K2 | 345 | 12 ay | 1.287 DM | 4 | %28 | Kısa vadeli küçük kredi alan, ama taksiti gelirine göre ağır olanlar |
| K3 | 183 | 24 ay | 5.866 DM | 2 | %35 | Uzun vadeli, çok yüksek tutarlı ama taksiti hafif kredi alanlar |
| K4 | 277 | 27 ay | 3.552 DM | 4 | %37 | Uzun vadeli kredi alan ve taksiti gelirine göre ağır olanlar — en riskli segment |

(Küme adları kötü oranına göre sıralanarak verildi: K1 en düşük.)

### Yorum
- Kümeleme kötü/iyi bilgisini görmediği hâlde kümelerin kötü oranı %19 ile %37 arasında değişiyor (tüm veri %30). Vade uzadıkça risk artıyor (Aşama 4 bulgusu 2 ile tutarlı); aynı vadede taksit yükü ağır olan segment daha riskli.
- **Dürüstlük notu:** Ortalama siluet ≈ 0,36; kümeler **zayıf ayrılmış**tır (ders notundaki Pima örneğiyle aynı düzey). Başvurular dört ayrık grup değil, sürekli bir bulut oluşturuyor; segmentler bu bulutun kararlı bir bölünmesidir, doğal sınırlar değildir.
- Kümeleme yalnızca kredinin yapısına (vade, tutar, taksit yükü) dayanır; hesap durumu gibi güçlü risk işaretleri kümelemeye girmedi.
