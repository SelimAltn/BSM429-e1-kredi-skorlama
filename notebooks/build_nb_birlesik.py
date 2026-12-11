"""İki defteri teslim için tek deftere birleştirir (karar K25):  python build_nb_birlesik.py
Bölüm A = BSM429_e1_Adim1_2.ipynb (Adım 1–2), Bölüm B = BSM429_e1_Adim3_ve_sonrasi.ipynb (Adım 3–9).
Sonra çalıştırmak için:  jupyter nbconvert --to notebook --execute --inplace BSM429_e1_Proje.ipynb
"""
import re
import nbformat as nbf

A = nbf.read("BSM429_e1_Adim1_2.ipynb", 4)
B = nbf.read("BSM429_e1_Adim3_ve_sonrasi.ipynb", 4)
for nb in (A, B):
    for c in nb.cells:
        if c.cell_type == "code":
            c.outputs, c.execution_count = [], None

def degistir(hucre, eski, yeni):
    assert eski in hucre.source, eski[:60]
    hucre.source = hucre.source.replace(eski, yeni)

def numarala(hucreler, harf):
    """'## 5 · …' başlıklarını '## A5 · …', metindeki 'Bölüm 35' göndermelerini 'Bölüm B35' yapar."""
    for c in hucreler:
        c.source = re.sub(r"^## (\d+) ·", rf"## {harf}\1 ·", c.source, flags=re.M)
        c.source = re.sub(r"\b([Bb]ölüm) (\d+)", rf"\1 {harf}\2", c.source)

# ---------------------------------------------------------------- Bölüm A
a = A.cells[1:]                     # özgün başlık hücresi yerine aşağıdaki başlıklar gelir
degistir(a[3], "# 🔶 Sütun adlarının dili (Türkçe / İngilizce) grubun kararıdır — yalnızca bu listeyi değiştirmek yeterli",
         "# Sütun adları Türkçe (karar K14)")
degistir(a[8], "> 🔶 Adım 1'deki **başarı hedefi** (ör. \"Herkesi reddet\" maliyetinin altında kalmak, ya da belirli bir oranda altında kalmak) grubun kararıdır.",
         "> **Başarı hedefi (karar K11):** başvuru başına maliyet; asgari hedef ≤ 0,63, iyi hedef ≤ 0,525 (\"herkesi reddet\" = 0,70).")
degistir(a[21], "Silinmesi / saklanması / dönüştürülmesi 🔶 Adım 3'te verilecek bir karardır.",
         "Ne yapıldığı Bölüm B'dedir: hiçbir satır silinmedi; süre ve tutara log dönüşümü uygulandı (karar K18).")
for c in a:
    if c.source.startswith("🔶 **Karar (Adım 3):** Bu kategoriler"):
        c.source = c.source.replace(c.source.splitlines()[0],
            "**Karar (K17):** Bu kategoriler eksik değer sayılmadı; **anlamlı birer kategori** olarak tutuldu, doldurulmadı (Bölüm B).")
    elif c.source.startswith("🔶 **Karar (Adım 3):** Nadir kategoriler"):
        c.source = c.source.replace(c.source.splitlines()[0],
            "**Karar (K20):** Eğitim verisinde 20'den az görülen kategoriler `Pipeline` içinde tek bir \"nadir\" kategorisinde birleştirildi (Bölüm B).")
degistir(a[-1], "**Sonraki adım (Adım 3):** 🔶 kararlar verildikten sonra stratified eğitim/test bölmesi → `Pipeline` içinde kodlama ve ölçekleme.",
         "**Sonraki bölüm (B):** Adım 3 ve sonrası — veri yeniden okunur; önce tabakalı eğitim/test bölmesi, ardından `Pipeline` içinde kodlama ve ölçekleme.")
assert not any("🔶" in c.source for c in a), "Bölüm A'da çözülmemiş 🔶 kaldı"
numarala(a, "A")

# ---------------------------------------------------------------- Bölüm B
b = B.cells[1:]
degistir(b[0], "`RANDOM_STATE = 42`, Adım 1–2 defteriyle aynıdır", "`RANDOM_STATE = 42`, Bölüm A ile aynıdır")
degistir(b[2], "Adım 1–2 defterindeki kodun aynısı.", "Bölüm A'daki kodun aynısı.")
numarala(b, "B")
degistir(b[-1], "**Sonraki adım (Adım 10):** Rapor, sunum ve teslim.",
         "**Defterin sonu.** Adım 10 (rapor ve sunum) ayrı dosyalardadır: `rapor/BSM429_e1_Rapor.pdf` ve sunum dosyası.")

# ---------------------------------------------------------------- başlıklar
baslik = nbf.v4.new_markdown_cell("""# BSM 429 Veri Madenciliği — Dönem Projesi
## e · Kredi Skorlama ve Risk — e1 · Maliyet Duyarlı Karar
**Grup:** Selim Altın (G231210558) · Bilal Alsayad (G221210552)
**Veri:** UCI Statlog German Credit (`german.data`) — 1.000 başvuru, 20 öznitelik + 1 hedef (iyi / kötü)

Bu defter projenin tüm kodunu içerir ve baştan sona tek seferde çalışır.

| Bölüm | İçerik |
|---|---|
| **A** | Adım 1 (iş problemi, taban çizgileri) ve Adım 2 (veri sözlüğü, EDA, aykırı değer taraması, eksik değer envanteri, veri kalitesi). Veriye hiçbir dönüşüm uygulanmaz. |
| **B** | Adım 3 (ön işleme) · 5 (sınıflandırma) · 6 (değerlendirme ve e1 çözümleri) · 7 (kümeleme) · 8 (anomali) · 9 (etik ve ayrımcılık) |

Adım 4 (OLAP / pivot özeti) Power BI dosyasındadır: `powerbi/BSM429_e1_OLAP.pbix`.

**Sızıntı önlemi:** Bölüm B veriyi ham hâlinden yeniden okur. Önce tabakalı eğitim / test bölmesi yapılır; tüm kodlama ve ölçekleme `Pipeline` içinde yalnızca eğitim verisine uydurulur; hiperparametre ve eşik eğitimde çapraz doğrulamayla seçilir; test kümesi tek bir hücrede (B20) bir kez kullanılır.

**Colab'da çalıştırma:** Proje klasöründeki yerel veri dosyası (`../veri/german.data.csv`) yoksa veri UCI'dan okunur; grafikler `../ekran_goruntuleri/` klasörüne kaydedilir (klasör yoksa oluşturulur). Karar numaraları (K11, K17 …) projenin karar kaydına (`docs/01_kararlar.md`) ve rapora gönderme yapar.""")
a_baslik = nbf.v4.new_markdown_cell("""---
# BÖLÜM A — Adım 1–2: İş problemi ve veri anlayışı
Bu bölüm veriyi okur ve özetler; veriye hiçbir dönüşüm uygulamaz (yalnızca kodların okunabilir etiketlere çevrilmesi).""")
b_baslik = nbf.v4.new_markdown_cell("""---
# BÖLÜM B — Adım 3–9: Ön işleme, modeller, değerlendirme, kümeleme, anomali, etik
Bu bölüm veriyi **ham hâlinden yeniden okur** ve kendi başına çalışır: Bölüm A'daki hiçbir sonuç model kurulumunda kullanılmaz. Her ön işleme adımı grubun bir kararına dayanır (K17–K26; gerekçeler raporun 3. bölümünde).""")

nb = nbf.v4.new_notebook()
nb.cells = [baslik, a_baslik] + a + [b_baslik] + b
nb.metadata = B.metadata
nbf.write(nb, "BSM429_e1_Proje.ipynb")
print("yazıldı:", len(nb.cells), "hücre")
