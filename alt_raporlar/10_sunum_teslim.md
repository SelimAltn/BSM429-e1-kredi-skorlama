# Aşama 10 — Rapor, Sunum ve Teslim

## Alınan kararlar

### K53 — Sunum biçimi (karar 10.1)
- **Karar:** Sunum slaytla yapılır (PowerPoint); her slaytta bir görsel ve kısa metin, altında konuşma notu.
- **Tarih:** 11.12.2026

### K54 — Sunumda iş bölümü (karar 10.2)
- **Karar:** Adım 1–5'i Selim Altın, Adım 6–10'u Bilal Alsayad sunar. Raporun "Grup içi iş bölümü" notu da bu bölüşüme göre yazıldı.
- **Tarih:** 11.12.2026

## Yapılan işler

### Proje raporu (11.12.2026)
- Rapor, alt raporlardaki (00–09) yapılmış işlerden, verilmiş kararlardan ve elde edilmiş sonuçlardan derlendi.
- Dosyalar: `rapor/BSM429_e1_Rapor.docx` (Word) ve `rapor/BSM429_e1_Rapor.pdf` (teslim biçimi). Üretici betik: `rapor/build_rapor.py` (görselleri defterlerden ve `ekran_goruntuleri/` klasöründen alır; içindekiler ve PDF Microsoft Word ile üretilir).
- Uzunluk: 18 sayfa (kapak, özet ve içindekiler dâhil), 11 şekil, 19 tablo.
- Yapı yönergeye göre ("Yukarıdaki on adımın tamamı, sırasıyla"):
  1. İş problemi ve başarı ölçütü (yarım sayfa; üç soru + katalog sorusu 1)
  2. Veri anlayışı (seçim, veri sözlüğü, EDA ve altı görselin hepsi, veri kalitesi altı boyut)
  3. Ön işleme (eksik değer envanteri, aykırı değer, hassas sütunlar, kodlama, ölçekleme, bölme, sızıntı sırası; her kararın gerekçesi ve neden diğer seçenek değil)
  4. Denetimsiz analiz (OLAP / pivot, Power BI)
  5. Sınıflandırma (model seçimi, hiperparametreler, ağaç kuralları ve LR katsayıları cümleyle)
  6. Değerlendirme ve e1 çözümleri (ölçüt, kurulum, ROC, eşik × maliyet grafiği, tek karşılaştırma tablosu, kazanan ve test)
  7. Kümeleme · 8. Anomali (8b Metin: uygulanmadı) · 9. Etik ve ayrımcılık (ayrı bölüm)
  10. Bulgular, sınırlar ve "neye güvenmiyoruz" (10 madde)
  - Sonda: grup içi iş bölümü notu, yapay zekâ kullanım notu, kaynaklar, teslim dosyaları.
- Yönergede rapor için sayfa sınırı yok; yalnızca Adım 1 için "yarım sayfa" yazıyor.

### Birleşik defter (11.12.2026, karar K25'in uygulanması)
- İki defter tek teslim defterinde birleştirildi: `notebooks/BSM429_e1_Proje.ipynb` (133 hücre; üretici `notebooks/build_nb_birlesik.py`). **Bölüm A** = Adım 1–2 (başlıklar A0–A11), **Bölüm B** = Adım 3–9 (başlıklar B0–B38). Bölüm B veriyi ham hâlinden yeniden okur; Bölüm A'daki hiçbir sonuç model kurulumunda kullanılmaz.
- Bölüm A'daki "karar bekliyor" işaretleri (🔶) verilen kararlarla değiştirildi (K11, K14, K17, K18, K20).
- Colab uyumu için: grafik klasörü yoksa oluşturulur; yerel veri dosyası yoksa veri UCI'dan okunur.
- Defter baştan sona hatasız çalıştırıldı (yerel ortam). Ayrıca yerel veri dosyası olmayan ayrı bir klasörde, en yeni kütüphanelerle (scikit-learn 1.10.0, pandas 3.1.2, numpy 2.5.5) çalıştırıldı: hata yok, veri UCI'dan okundu ve tüm çıktılar yerel çalıştırmayla birebir aynı. (Yalnızca scikit-learn 1.10'un `C` parametresi için ileriye dönük bir uyarısı görüldü.)

### GitHub deposu (11.12.2026)
- Depo: https://github.com/SelimAltn/BSM429-e1-kredi-skorlama — önce özel olarak açıldı; grubun onayıyla 11.12.2026'da **herkese açık** yapıldı (K10). Yayından önce depodaki dosyalar kişisel bilgi (e-posta adresi, yerel dosya yolu) için tarandı; bulunmadı.
- Depoya girenler: defterler ve üretici betikler, veri, alt raporlar, karar kaydı, grafikler, Power BI dosyaları, rapor, `README.md`.
- Depoya girmeyenler (`.gitignore`): kişisel çalışma notları, ders notları ve yönerge PDF'i, onay e-postası görüntüsü, Arapça açıklama rehberleri.
- Colab bağlantısı (giriş yapmadan erişilebildiği kontrol edildi): https://colab.research.google.com/github/SelimAltn/BSM429-e1-kredi-skorlama/blob/main/notebooks/BSM429_e1_Proje.ipynb
- Rapordaki teslim dosyaları tablosu ve defter bölüm göndermeleri birleşik deftere göre güncellendi.

### Sunum (11.12.2026)
- Dosya: `sunum/BSM429_e1_Sunum.pptx` (14 slayt, 16:9; üretici `sunum/build_sunum.py`, görseller defterden ve `ekran_goruntuleri/` klasöründen). Her slaytın altında kısa Türkçe konuşma notu var.
- Slaytlar: 1 kapak · 2 iş problemi (5:1 maliyet, hedef) · 3 veri · 4 veri kalitesi · 5 ön işleme ve sızıntı önlemi · 6 Power BI pivot · 7 modeller (ağaç kuralı, LR katsayısı) — **Selim Altın**; 8 e1 eşik × maliyet ve üç çözüm · 9 test sonucu · 10 kümeleme · 11 anomali · 12 etik (vekil testi, yaş grupları, red cümlesi) · 13 neye güvenmiyoruz · 14 teşekkür — **Bilal Alsayad**.
- Slaytlar PowerPoint ile açılıp görüntüye aktarıldı ve tek tek kontrol edildi.
- Rapordaki "Grup içi iş bölümü" notu K54'e göre güncellendi; rapor yeniden üretildi (18 sayfa).
