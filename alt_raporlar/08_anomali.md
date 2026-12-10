# Aşama 8 — Anomali Tespiti

## Alınan karar

### K47 — Anomali tespiti yöntemi (karar 8.1)
- **Karar:** Aykırılık **mantık kurallarıyla** aranır (bağlamsal aykırılık: bir kayıtta birlikte doğru olamayacak bilgiler). İstatistiksel aykırılık yöntemleri (Isolation Forest, LOF) yalnızca kısa bir kontrol olarak denenir. Bulunan satırlar silinmez ve düzeltilmez; yorumlanır ve "neye güvenmiyorum" bölümüne yazılır.
- **Gerekçe:**
  - Yönerge: aykırılık bir yöntemle bulunur, sonra "hata mı, keşif mi?" diye yorumlanır. Ders notları: Hafta 1 — anomali tespitinde aykırılık "aradığınız şeyin kendisidir"; Hafta 2 — veri kalitesinde tutarlılık boyutu; Hafta 3 — "değer fiziksel olarak mümkün mü?" karar sorusu.
  - Ön kontrolde mantık kuralları gerçek çelişkiler buldu (aşağıda); bu yüzden "veri uygun değil, uygulamadık" seçeneği verinin durumunu doğru yansıtmazdı.
  - Kurallar açık ve tek tek doğrulanabilir; her çelişki bir cümleyle açıklanır.
- **Neden istatistiksel yöntemler ana yöntem değil:** Ön kontrolde iki yöntem birbiriyle ve farklı başlangıçlarla kararsız sonuç verdi; doğrulayacak bir etiket (dolandırıcılık / hata) yok; aykırı oranı için iş kaynaklı bir dayanak olmadığından eşik keyfî olurdu. Bu yöntemler Hafta 1–10 ders notlarında da işlenmedi.
- **Tarih:** 10.12.2026

## Yapılan işler ve sonuçlar (10.12.2026)
Kod: `notebooks/BSM429_e1_Adim3_ve_sonrasi.ipynb`, bölüm 29–32 (defter baştan sona hatasız çalıştırıldı). Tüm veri (1000 başvuru); betimleyici, model ve eşik seçimini değiştirmez.

### Temel denetimler
Tüm sayısal değerler mümkün aralıkta (süre 4–72 ay, tutar 250–18.424 DM, yaş 19–75, 1–4 kodlu sütunlar 1–4); mükerrer başvuru 0; aynı özelliklere sahip ama farklı etiketli başvuru 0.

### Mantık kuralları — bağlamsal aykırılıklar
| Kural | Çelişen satır | İlgili grup | Gruptaki payı | Çelişenlerde kötü oranı |
|---|---|---|---|---|
| 1) yaş − çalışma süresinin alt sınırı < 15 | 3 | 253 (≥ 7 yıl çalışan) | %1 | %0 |
| 2) istihdam "işsiz" ama meslek "vasıflı çalışan / memur" ya da "yönetici / serbest" | 45 | 62 (işsiz) | %73 | %40 |
| 3) kredi geçmişi "kredi yok / hepsi ödendi" ama bu bankada ≥ 2 kredi | 27 | 40 | %68 | %67 |
| 4) konut "kendi evi" ama mülk "bilinmiyor / mülk yok" | 32 | 713 (kendi evi) | %4 | %50 |

En az bir kurala takılan farklı başvuru: **102 (%10)**. Kural 1'e takılan üç başvuru: 20 yaşında, en az 7 yıldır çalışan "vasıflı çalışan / memur" (13 yaşında işe başlamış görünüyor).

### Yorum: hata mı, keşif mi?
- **Büyük olasılıkla hata (kodlama / kayıt hatası), keşif değil.** Verinin UCI sayfası (South German Credit, 2019) Statlog German Credit verisinin kodlama bilgisinde "ciddi hatalar" olduğunu belirtir ve düzeltilmiş bir sürüm yayımlar. Aynı kaynağa göre veri 1973–1975 dönemine aittir; örneklem verilmiş kredilerden tabakalı olarak alınmış ve kötü krediler kasıtlı olarak fazla alınmıştır; cinsiyet, medeni durum sütunundan güvenilir biçimde çıkarılamaz (bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir).
- Kural 3'ün grubu ("kredi yok / hepsi ödendi"), Aşama 2'deki ters sezgi bulgusunun (kötü oranı %62) grubudur; bu bulgu kodlama hatasıyla da açıklanabilir.
- **Ne yapıldı?** Satırlar silinmedi ve düzeltilmedi: doğru değer bilinmiyor ve silmek verinin %10'unu atardı. Model bu kodlarla eğitildi; bu yüzden özellikle kredi geçmişi kategorilerinin yorumu güvenilir değildir (ör. lojistik regresyonda "kritik hesap" katsayısının negatif çıkması).

### İstatistiksel kontrol (yalnızca kontrol)
Isolation Forest ve LOF, her biri en aykırı %2'yi (20 başvuru) seçti. İki yöntem yalnızca 3 başvuruda anlaştı; Isolation Forest farklı tohumla 20'nin 11'ini aynı seçti. Aykırıların kötü oranı %40 (IF) ve %30 (LOF), tüm veride %30; 20 kişilik gruplara dayandığı için güvenilmez. İstatistiksel bir aykırılık bulgusu raporlanmadı.

### Kaynak
UCI Machine Learning Repository — South German Credit (2019): https://archive.ics.uci.edu/dataset/522/south+german+credit ; Groemping, U. (2019). South German Credit Data: Correcting a Widely Used Data Set. Report 4/2019, Beuth University of Applied Sciences Berlin.
