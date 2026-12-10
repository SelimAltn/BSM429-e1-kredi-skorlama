# Aşama 9 — Etik ve Ayrımcılık

## Alınan kararlar

### K48 — Etik incelemenin kapsamı (karar 9.1)
- **Karar:** Teorik tartışmaya ek olarak (1) vekil (proxy) testi, (2) kazanan modelin yaş gruplarına göre red ve hata oranları, (3) aynı modelin yaş eklenmiş hâliyle karşılaştırma yapılır.
- **Gerekçe:** Katalogdaki e projesi sorusu 2, yaş ve cinsiyetin başka sütunlardan öğrenilip öğrenilmediğinin varsayılmamasını, kontrol edilmesini ister. K21'de yaşı modelden çıkarırken bu kararın maliyet bedelinin ve vekil riskinin ölçüleceği yazılmıştı.
- **Neden yalnızca teorik tartışma değil:** Yalnız tartışma, modelin gençlere karşı fark yaratıp yaratmadığını göstermez; sayısal kanıt olmadan "yaşı çıkardık, model adil" demek bir varsayım olurdu.
- **Tarih:** 11.12.2026 (grup asistanın önerisini benimsedi)

### K49 — Vekil testi yöntemi (karar 9.2)
- **Karar:** Modelin gördüğü 17 sütundan **"yaş ≤ 25"** sorusunu tahmin eden bir lojistik regresyon kurulur; aynı ön işleme hattı ve aynı 5 katmanla OOF ROC AUC hesaplanır; katsayılardan yaşı en çok taşıyan sütunlar okunur.
- **Gerekçe:** Ders notu (Hafta 7, Amazon işe alım örneği): cinsiyet sütunu olmayan model cinsiyeti başka sözcüklerden öğrendi; "sütunu silmek yetmez, vekiller veride kalır". Vekillik çoğu zaman birkaç sütunun birlikte taşıdığı bilgidir. ROC AUC tek bir sayıdır ve kolay okunur (0,5 = vekil yok, 1 = yaş tamamen çıkarılabilir).
- **Neden tek tek korelasyon değil:** Her sütuna ayrı bakmak, birkaç zayıf sütunun birlikte taşıdığı bilgiyi kaçırır.
- **Tarih:** 11.12.2026 (grup asistanın önerisini benimsedi)

### K50 — Grup analizinin verisi (karar 9.3)
- **Karar:** Gruplara göre oranlar **eğitim kümesinde (800)**, kazanan modelin Aşama 6'daki **OOF** olasılıklarıyla hesaplanır. Test kümesi kullanılmaz.
- **Gerekçe:** OOF, her başvuru için modelin o başvuruyu görmeden yaptığı tahmindir. Eğitimde 25 yaş ve altı 146 kişi vardır.
- **Neden test değil:** Test kümesi Aşama 6'da bir kez kullanıldı (K42). Ayrıca testte 25 yaş ve altı yalnızca 44 kişidir (20 kötü); bu büyüklükte oranlar birkaç kişiyle değişir.
- **Tarih:** 11.12.2026 (grup asistanın önerisini benimsedi)

### K51 — Cinsiyet ve yabancı işçi (karar 9.4)
- **Karar:** Cinsiyete ve yabancı işçi durumuna göre red / hata oranları **incelenmez**; nedeni yazılır.
- **Gerekçe:** Verinin UCI sayfasına göre (South German Credit, 2019) cinsiyet medeni durum sütunundan güvenilir biçimde çıkarılamaz: bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir (Aşama 8). Türetilen cinsiyet sütunuyla yapılacak bir karşılaştırma yanlış gruplara dayanırdı. "Yabancı işçi değil" grubu eğitimde yalnızca 31 kişidir.
- **Neden uyarıyla birlikte incelenmedi:** Uyarı yazılsa bile tabloda görünen sayılar okuyucuyu yanlış bir sonuca götürebilirdi.
- **Tarih:** 11.12.2026 (grup asistanın önerisini benimsedi)

### K52 — Red gerekçesi cümlesi (karar 9.5, katalog sorusu 3)
- **Karar:** Red gerekçesi **kazanan modelden** (lojistik regresyon, ağırlık 5:1, tüm eğitim verisiyle eğitilmiş hâli) üretilir. Her sütunun riske katkısı = katsayı × (kişinin ölçeklenmiş değeri − eğitim ortalaması). Kişinin **kendi sahip olduğu** özelliklerden riski en çok artıran 3 tanesi cümleye yazılır. Eğitim kümesinden reddedilen 3 başvuru örnek olarak gösterilir (en yüksek risk, ortanca, eşiğe en yakın).
- **Gerekçe:** Kararı gerçekten veren model budur; gerekçe kararla aynı kaynaktan gelmelidir. Lojistik regresyonun katkıları doğrudan okunur, ek bir yöntem gerektirmez.
- **Neden karar ağacının kuralı değil:** Ağaç kazanan model değildir; ağacın kuralı, kazananın verdiği kararı açıklamaz.
- **Tarih:** 11.12.2026 (grup asistanın önerisini benimsedi)

## Yapılan işler ve sonuçlar (11.12.2026)
Kod: `notebooks/BSM429_e1_Adim3_ve_sonrasi.ipynb`, bölüm 33–38 (defter baştan sona hatasız çalıştırıldı). Tüm sayılar eğitim kümesinden; test kümesi kullanılmadı.

### Vekil testi (katalog sorusu 2)
- 17 sütundan "yaş ≤ 25" tahmini: **OOF ROC AUC = 0,764** (eğitimde 25 yaş ve altı 146 kişi, %18).
- Yaşı en çok taşıyan sütunlar:

| Gençliğe işaret | katsayı | Yaşlılığa işaret | katsayı |
|---|---|---|---|
| konut: kira | +1,08 | istihdam süresi: ≥ 7 yıl | −0,86 |
| meslek: vasıflı çalışan / memur | +0,63 | meslek: yönetici / serbest / yüksek nitelikli | −0,65 |
| meslek: vasıfsız (yerleşik) | +0,46 | konut: ücretsiz | −0,64 |
| kredi geçmişi: mevcutlar düzenli ödeniyor | +0,38 | bakmakla yükümlü kişi sayısı | −0,51 |
| kredi süresi | +0,36 | amaç: iş | −0,47 |

- **Sonuç:** Yaş sütunu modelde olmasa da yaş bilgisi diğer sütunlarda belirgin biçimde vardır. Yaşı silmek, modelin yaşa göre ayrım yapmasını tek başına engellemez.

### Yaş gruplarına göre red ve hata oranları (kazanan model, eğitim OOF)
| Yaş grubu | Kişi | Gerçek kötü oranı | Red oranı | İyilerin reddedilme oranı (YP) | Kötülerin kaçırılma oranı (YN) |
|---|---|---|---|---|---|
| 19–25 | 146 | 0,41 | **0,75** | **0,65** | 0,10 |
| 26–35 | 332 | 0,29 | 0,60 | 0,48 | 0,10 |
| 36–50 | 238 | 0,24 | 0,54 | 0,43 | 0,09 |
| 51+ | 84 | 0,31 | 0,54 | 0,40 | 0,15 |

Grafik: `ekran_goruntuleri/yas_red_oranlari.png`.

- Gençler belirgin biçimde daha çok reddediliyor (%75'e karşı %54).
- Farkın bir kısmı gerçek farktır: gençlerde gerçek kötü oranı %41 (genel %30).
- Ama **gerçekten iyi olan gençlerin %65'i** reddediliyor; 36–50 yaşta bu oran %43, 51 yaş üstünde %40. Haksız red yükü gençlerde daha ağırdır.
- Kötülerin kaçırılma oranı gruplar arasında yakındır (%9–15).

### Yaş modele eklenseydi
Aynı model (C = 0,1, ağırlık 5:1, eşik 0,5), yaş log + ölçekleme hattına eklenerek, aynı 5 katmanla:

| Model | Toplam maliyet | Başvuru başına | Duyarlılık | Seçicilik | ROC AUC |
|---|---|---|---|---|---|
| Kazanan (yaş yok) | 394 | 0,492 | 0,896 | 0,520 | 0,774 |
| Aynı model + yaş | 406 | 0,507 | 0,888 | 0,516 | 0,772 |

Red oranı, yaş yok → yaş dahil: 19–25 %75 → %77; 26–35 %60 → %61; 36–50 %54 → %54; 51+ %54 → %48.

- Yaşı eklemek maliyeti düşürmedi; fark katmanlar arası oynamanın (≈ 0,06 başvuru başına) içindedir. **Yaşı çıkarmanın maliyet bedeli yoktur.**
- Yaşı çıkarmak gençlere karşı farkı da **ortadan kaldırmadı**: model yaş bilgisini vekillerden zaten alıyor.
- Bu yalnızca bir karşılaştırmadır; kazanan model değişmedi.

### Cinsiyet ve yabancı işçi
K51 gereği incelenmedi. Eğitimde yabancı işçi: evet 769, hayır 31.

### Reddedilen kişiye ne denir? (katalog sorusu 3)
**Cevap: Evet, model bu cümleyi üretebilir.** Eğitim kümesinden üç örnek:

| Başvuru | p(kötü) | Gerçek sınıf | Kararı en çok etkileyen 3 bilgi |
|---|---|---|---|
| 538 | 0,99 | kötü | Kredi süresi 48 ay (ortanca 18) · Çek hesabı < 0 DM · Başka yerde banka taksiti |
| 555 | 0,76 | kötü | Mevcut işte < 1 yıl · Çek hesabı 0–200 DM · Birikim < 100 DM |
| 516 | 0,50 | iyi | Çek hesabı < 0 DM · Mevcut işte < 1 yıl · Amaç: araba (yeni) |

Örnek cümle (başvuru 555):
> Sayın başvuru sahibi, kredi başvurunuz olumlu sonuçlanmadı. Kararı en çok etkileyen bilgiler: 1) Mevcut işteki süre: < 1 yıl, 2) Çek hesabı durumu: 0–200 DM, 3) Birikim: < 100 DM. Bu bilgilerden biri yanlışsa veya durumunuz değiştiyse kararın bir çalışan tarafından yeniden incelenmesini isteyebilirsiniz.

**Sınırları:**
- Gerekçe bir **ilişkidir**, neden-sonuç değildir.
- Aşama 8'de veride kodlama hataları bulundu; gerekçedeki bir bilgi yanlış kaydedilmiş olabilir. Bu yüzden cümle, kişinin yeniden inceleme isteyebileceğini söyler.
- Başvuru 516 gerçekte iyidir; eşiğe çok yakın olduğu için (p ≈ 0,50) reddedildi. 5:1 maliyet matrisi sınırdaki başvuruların reddedilmesine yol açar.

### Etik değerlendirme: bu model kimi mağdur edebilir?
1. **Gençler, kirada oturanlar, işe yeni başlayanlar.** Yaş modelde yok, ama model yaşı vekillerden öğreniyor (ROC AUC 0,764). İyi gençlerin %65'i reddediliyor; 36 yaş üstündeki iyilerin %40–43'ü. Yaşı tekrar modele koymak bunu düzeltmiyor. Bu projede bir adalet düzeltmesi (ör. gruba göre eşik) uygulanmadı; bu fark modelin bilinen bir zayıflığıdır.
2. **Genel olarak iyi başvuranlar.** Maliyet matrisi bankanın zararını ölçer. Model iyi başvuranların yaklaşık yarısını reddediyor (seçicilik: eğitim OOF 0,52, test 0,49). Kredi konut, eğitim ve sağlığa erişimi etkiler; bankanın "1 birim" saydığı hatanın kişi için bedeli çok daha büyük olabilir.
3. **Veri geçmiş kararları yansıtıyor.** Veride yalnızca kredi almış kişiler vardır; kötü krediler örnekleme kasıtlı olarak fazla alınmıştır (UCI 2019). Ders notu (Hafta 7): eğitim verisi geçmişteki insan kararlarından geliyorsa model o kararların önyargısını da öğrenir. Aşama 2'deki ters sonuç ("kritik hesap" grubunda kötü oranı daha düşük) bu seçilimin bir izidir.
4. **Veri eski ve başka bir ülkeden** (1973–1975, Almanya); bugünkü başvuranlar için geçerli olduğu bilinmiyor.

**Bu analize göre modelin gerçek hayatta kullanılması için gerekenler:**
- Her red kararını bir çalışan incelemeli; model yalnızca öneri vermeli.
- Reddedilen kişiye gerekçe cümlesi verilmeli; itiraz ve bilgi düzeltme hakkı tanınmalı.
- Red oranları ve iyilerin reddedilme oranları yaş gruplarına göre düzenli izlenmeli.
- 18 yaş altına kredi verilmez (yasal uygunluk kuralı, K21); bu kural modelin dışında uygulanır.

### Kaynak
UCI Machine Learning Repository — South German Credit (2019): https://archive.ics.uci.edu/dataset/522/south+german+credit ; Groemping, U. (2019). South German Credit Data: Correcting a Widely Used Data Set. Report 4/2019, Beuth University of Applied Sciences Berlin. Ders notu: Hafta 7 (Amazon işe alım örneği).
