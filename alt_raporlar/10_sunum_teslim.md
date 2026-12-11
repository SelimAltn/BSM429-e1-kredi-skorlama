# Aşama 10 — Rapor, Sunum ve Teslim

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
