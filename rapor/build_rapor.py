"""Proje raporunu (Word + PDF) alt raporlardaki sonuçlardan üretir.
Çalıştırma:  python build_rapor.py
Çıktı: BSM429_e1_Rapor.docx ve BSM429_e1_Rapor.pdf (PDF ve içindekiler için Microsoft Word gerekir).
"""
import base64, os, sys
import nbformat
from PIL import Image
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BURADA = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.dirname(BURADA)
GORSEL = os.path.join(BURADA, "gorseller")
os.makedirs(GORSEL, exist_ok=True)
DOCX = os.path.join(BURADA, "BSM429_e1_Rapor.docx")
PDF = os.path.join(BURADA, "BSM429_e1_Rapor.pdf")

# ---------------------------------------------------------------- görseller
def defterden_gorsel(defter, hucre, ad):
    nb = nbformat.read(os.path.join(KOK, "notebooks", defter), 4)
    for o in nb.cells[hucre].outputs:
        if "image/png" in o.get("data", {}):
            yol = os.path.join(GORSEL, ad)
            open(yol, "wb").write(base64.b64decode(o["data"]["image/png"]))
            return yol
    raise ValueError(f"{defter} hücre {hucre}: görsel yok")

def ekran(ad):
    return os.path.join(KOK, "ekran_goruntuleri", ad)

G = {
    "hedef": defterden_gorsel("BSM429_e1_Adim1_2.ipynb", 13, "eda_hedef.png"),
    "surekli": defterden_gorsel("BSM429_e1_Adim1_2.ipynb", 18, "eda_surekli.png"),
    "hesap": defterden_gorsel("BSM429_e1_Adim1_2.ipynb", 19, "eda_hesap_gecmis.png"),
    "amac": defterden_gorsel("BSM429_e1_Adim1_2.ipynb", 20, "eda_amac.png"),
    "korelasyon": defterden_gorsel("BSM429_e1_Adim1_2.ipynb", 21, "eda_korelasyon.png"),
    "kutu": defterden_gorsel("BSM429_e1_Adim1_2.ipynb", 24, "eda_kutu.png"),
    "roc": defterden_gorsel("BSM429_e1_Adim3_ve_sonrasi.ipynb", 49, "roc.png"),
}
pbi = os.path.join(GORSEL, "powerbi_matris.png")
Image.open(ekran("powerbi_tum_amaclar.png")).crop((0, 0, 1459, 312)).save(pbi)
G["powerbi"] = pbi

# ---------------------------------------------------------------- belge ve biçim
doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.top_margin = sec.bottom_margin = Cm(2.2)
sec.left_margin = sec.right_margin = Cm(2.3)
GENISLIK = 16.4  # cm, yazı alanı

st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(5)
st.paragraph_format.line_spacing = 1.1
LACIVERT = RGBColor(0x1F, 0x3A, 0x5F)
for ad, boy, once, sonra in [("Heading 1", 15, 16, 6), ("Heading 2", 12.5, 10, 4), ("Heading 3", 11, 8, 3)]:
    h = doc.styles[ad]
    h.font.name, h.font.size, h.font.bold = "Calibri", Pt(boy), True
    h.font.color.rgb = LACIVERT
    h.element.rPr.rFonts.set(qn("w:ascii"), "Calibri"); h.element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(once), Pt(sonra)
    h.paragraph_format.keep_with_next = True

SEKIL, TABLO = [0], [0]

def metin_ekle(p, s, boyut=None, italik=False):
    """'**kalın**' işaretlerini çözerek paragrafa metin ekler."""
    for i, parca in enumerate(s.split("**")):
        if not parca:
            continue
        r = p.add_run(parca)
        r.bold = (i % 2 == 1)
        r.italic = italik
        if boyut:
            r.font.size = Pt(boyut)
    return p

def P(s, hiza=None, boyut=None, italik=False, sonra=None):
    p = metin_ekle(doc.add_paragraph(), s, boyut, italik)
    if hiza == "orta":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif hiza == "sol":
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    else:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if sonra is not None:
        p.paragraph_format.space_after = Pt(sonra)
    return p

def M(maddeler, numarali=False, sola=False):
    for s in maddeler:
        p = metin_ekle(doc.add_paragraph(style="List Number" if numarali else "List Bullet"), s)
        p.paragraph_format.space_after = Pt(2)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if sola else WD_ALIGN_PARAGRAPH.JUSTIFY

def H1(s): doc.add_heading(s, level=1)
def H2(s): doc.add_heading(s, level=2)

def golgele(hucre, renk):
    tcPr = hucre._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), renk)
    tcPr.append(shd)

def baslik_tekrarla(satir):
    trPr = satir._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)

def T(baslik, satirlar, genislik, boyut=9, kalin=(), alt_yazi=None, sol=(0,)):
    """Tablo: baslik = sütun adları, satirlar = liste listesi, genislik = cm (toplam ≈ GENISLIK)."""
    if alt_yazi:
        TABLO[0] += 1
        p = metin_ekle(doc.add_paragraph(), f"**Tablo {TABLO[0]}.** {alt_yazi}", 9.5)
        p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(baslik))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, b in enumerate(baslik):
        c = t.rows[0].cells[j]
        c.text = ""
        metin_ekle(c.paragraphs[0], f"**{b}**", boyut)
        golgele(c, "DCE6F0")
    baslik_tekrarla(t.rows[0])
    ortala = [j not in sol and all(len(str(s[j]).replace("**", "")) <= 16 for s in satirlar) for j in range(len(baslik))]
    for i, s in enumerate(satirlar):
        hucreler = t.add_row().cells
        for j, v in enumerate(s):
            v = str(v)
            if i in kalin and not v.startswith("**"):
                v = f"**{v}**"
            metin_ekle(hucreler[j].paragraphs[0], v, boyut)
            if ortala[j]:
                hucreler[j].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    son = len(t.rows) - 1
    for i, satir in enumerate(t.rows):
        for j, c in enumerate(satir.cells):
            c.width = Cm(genislik[j])
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.keep_with_next = (i < son and len(t.rows) <= 12)   # kısa tablolar bölünmesin
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def S(yol, en_cm, aciklama):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(yol, width=Cm(en_cm))
    SEKIL[0] += 1
    a = metin_ekle(doc.add_paragraph(), f"**Şekil {SEKIL[0]}.** {aciklama}", 9.5)
    a.alignment = WD_ALIGN_PARAGRAPH.CENTER

def S2(yol1, en1, yol2, en2, aciklama):
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, (y, e) in zip(t.rows[0].cells, [(yol1, en1), (yol2, en2)]):
        c.width = Cm(e + 0.4)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(y, width=Cm(e))
    SEKIL[0] += 1
    a = metin_ekle(doc.add_paragraph(), f"**Şekil {SEKIL[0]}.** {aciklama}", 9.5)
    a.alignment = WD_ALIGN_PARAGRAPH.CENTER

def alan(paragraf, kod):
    r = paragraf.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = kod
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    tx = OxmlElement("w:t"); tx.text = "İçindekiler için alanları güncelleyin."
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    for e in (f1, it, f2, tx, f3):
        r._r.append(e)

# sayfa numarası (altbilgi)
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tip, metin in [("begin", None), (None, "PAGE"), ("end", None)]:
    if tip:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tip)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = metin
    r._r.append(e)
sec.different_first_page_header_footer = True

# ================================================================ KAPAK
for _ in range(3):
    doc.add_paragraph()
P("Sakarya Üniversitesi · Bilgisayar Mühendisliği Bölümü", "orta", 12)
P("**BSM 429 Veri Madenciliği — Dönem Projesi**", "orta", 14)
doc.add_paragraph()
P("**Kredi Skorlama ve Risk**", "orta", 22)
P("**Varyant e1 · Maliyet Duyarlı Karar**", "orta", 16)
P("UCI Statlog German Credit verisiyle, veri belgesindeki 5:1 maliyet matrisine göre kredi kararı", "orta", 11.5, italik=True)
for _ in range(4):
    doc.add_paragraph()
P("**Proje Raporu**", "orta", 13)
doc.add_paragraph()
P("Selim Altın (G231210558) · Bilal Alsayad (G221210552)", "orta", 12)
P("Ders sorumlusu: Dr. Öğr. Üyesi Sümeyye Kaynak · Proje sorumlusu: Arş. Gör. Yusuf Özaslan", "orta", 10.5)
P("Aralık 2026", "orta", 11)
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================================================================ ÖZET + İÇİNDEKİLER
H1("Özet")
P("Bu projede bir kredi başvurusunun **verilip verilmeyeceğine** karar veren bir model kuruldu. Veri belgesine göre kötü bir müşteriye kredi vermek, iyi bir müşteriyi reddetmekten **5 kat pahalıdır**; bu yüzden başarı doğrulukla değil **başvuru başına ortalama maliyetle** ölçüldü. Karar ağacı ve lojistik regresyon kuruldu; e1 varyantının üç çözümü (eşik taraması, sınıf ağırlığı, iki model) eğitim kümesinde aynı 5 katmanla tek tabloda karşılaştırıldı.")
P("Kazanan yapılandırma (lojistik regresyon, sınıf ağırlığı 5:1, eşik 0,5) test açılmadan önce seçildi. Test kümesinde (200 başvuru) bir kez değerlendirildi: **başvuru başına maliyet 0,585**. Bu, \"herkesi reddet\" kuralından (0,70) %16, \"herkese ver\" kuralından (1,50) %61 daha ucuzdur. Asgari hedef (≤ 0,63) karşılandı, iyi hedef (≤ 0,525) karşılanmadı.")
P("Etik incelemede yaş modelden çıkarılmış olsa da modelin yaşı başka sütunlardan öğrenebildiği gösterildi (vekil testi ROC AUC 0,76): model, gerçekte iyi olan gençlerin %65'ini, 36 yaş üstü iyi başvuranların %40–43'ünü reddediyor. Verinin kendi kaynağının (UCI, 2019) bildirdiği kodlama hataları ve örnekleme biçimi, sonuçların sınırları arasında ayrıca tartışıldı.")
P("**İçindekiler**", sonra=2)
alan(doc.add_paragraph(), 'TOC \\o "1-1" \\h \\z \\u')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ================================================================ 1
H1("1. İş problemi ve başarı ölçütü")
P("**Hangi karar verilecek?** Bankaya gelen bir kredi başvurusu için krediyi **vermek ya da reddetmek**. Model her başvuru için bir geri ödememe olasılığı p(kötü) üretir; karar, bu olasılık bir eşikle karşılaştırılarak verilir.")
P("**Veri belgesi hata maliyetleri hakkında ne diyor?** (katalog sorusu 1) Veri belgesi (german.doc, §8) bu verinin bir maliyet matrisiyle kullanılmasını şart koşar: kötü bir müşteriyi iyi saymak 5 birim, iyi bir müşteriyi kötü saymak 1 birim maliyetlidir (Tablo 1). Bu matrise göre bir başvuru **p(kötü) > 1/6 ≈ 0,17** olduğunda reddedilmelidir, çünkü reddetmenin beklenen maliyeti 1·(1 − p), kredi vermenin beklenen maliyeti 5·p'dir.")
T(["Gerçek ↓ / Karar →", "Kredi ver (iyi)", "Reddet (kötü)"],
  [["İyi müşteri", "0", "1 (iyi müşteri kaybedilir)"], ["Kötü müşteri", "5 (kredi geri ödenmez)", "0"]],
  [4.2, 5.4, 5.4], alt_yazi="Veri belgesindeki maliyet matrisi (german.doc, §8).")
P("**Başarı neyle ölçülecek?** Başvuru başına ortalama maliyet (toplam maliyet ÷ başvuru sayısı). Karşılaştırma noktası iki basit kuraldır: herkese kredi vermek **1,50** (doğruluğu %70 olduğu hâlde en pahalı kural), herkesi reddetmek **0,70**. Hedefler hiçbir model kurulmadan önce yazıldı: **asgari hedef ≤ 0,63** (\"herkesi reddet\"ten %10 ucuz; 200 kişilik testte ≈ 14 maliyet puanı, yani yaklaşık 3 kötü müşteri — şansla kolayca açıklanamayacak bir fark) ve **iyi hedef ≤ 0,525** (%25 ucuz; aynı veri ve aynı matrisle Statlog projesindeki en iyi sonuçlar düzeyi: 0,535 ve 0,538).")
P("**Kısıtlar neler?**", sonra=2)
M(["**Veri küçük:** 1000 başvuru; testte yalnızca 60 kötü müşteri → sonuçlar şansa duyarlı, çapraz doğrulama ve temkinli yorum gerekir.",
   "**Veri eski ve başka bir ülkeye ait:** 1973–1975 Almanya'sı, tutarlar Alman markı → model bugüne doğrudan uygulanamaz.",
   "**Ayrımcılık yasağı (hukuk / etik):** yaş, cinsiyet ve uyrukluğa dayalı red kabul edilemez.",
   "**Red gerekçesi açıklanabilmeli:** reddedilen kişi nedenini öğrenebilmeli → en az bir açıklanabilir model.",
   "**Maliyet matrisi sabit (bütçe):** 5:1 oranı her kredi için aynı kabul ediliyor; gerçekte kayıp kredi tutarına bağlıdır."])

# ================================================================ 2
H1("2. Veri anlayışı")
H2("2.1 Veri kümesi ve neden bu veri")
P("UCI Statlog German Credit (`german.data`): **1000 başvuru, 20 öznitelik** (7 sayısal, 13 kategorik) ve hedef sütunu (iyi / kötü: 700 / 300). Veri katalogdaki e projesinin verisidir; belgesinde hazır bir 5:1 maliyet matrisi bulunur ve e1 varyantı doğrudan bunun üzerine kuruludur. Kredi kararı gerçek bir iş kararıdır ve etik boyutu vardır. Sayısal sürüm (`german.data-numeric`) yerine özgün kategorik kodlu sürüm kullanıldı; böylece kodlama kararlarını kendimiz verip gerekçelendirdik. Ham kodlar (A11, A12 …) belgedeki sözlükle Türkçe etiketlere çevrildi.".replace("`", ""))
H2("2.2 Veri sözlüğü")
sozluk = [
    ["hesap_durumu", "Vadesiz hesap bakiyesi", "DM aralığı", "sıralı (‘hesap yok’ sıra dışı)", "‘hesap yok’ ayrı kategori"],
    ["sure_ay", "Kredi süresi", "ay", "oran", "—"],
    ["kredi_gecmisi", "Geçmiş kredi ödeme durumu", "—", "nominal", "—"],
    ["amac", "Kredinin amacı", "—", "nominal", "—"],
    ["kredi_tutari", "Kredi tutarı", "DM", "oran", "—"],
    ["birikim", "Birikim hesabı / tahvil", "DM aralığı", "sıralı (‘bilinmiyor’ sıra dışı)", "‘bilinmiyor / yok’ ayrı kategori"],
    ["istihdam_suresi", "Mevcut işteki süre", "yıl aralığı", "sıralı", "—"],
    ["taksit_orani", "Taksitin harcanabilir gelire oranı", "1–4 kod", "sıralı", "—"],
    ["medeni_durum_cinsiyet", "Medeni durum ve cinsiyet (tek sütun)", "—", "nominal", "—"],
    ["diger_borclular", "Ortak başvuran / kefil", "—", "nominal", "—"],
    ["ikamet_suresi", "Mevcut adreste oturma süresi", "1–4 kod", "sıralı", "—"],
    ["mulk", "En değerli mülk", "—", "nominal", "‘bilinmiyor / yok’ ayrı kategori"],
    ["yas", "Yaş", "yıl", "oran", "—"],
    ["diger_taksitler", "Başka taksitli borçlar", "—", "nominal", "—"],
    ["konut", "Konut durumu", "—", "nominal", "—"],
    ["kredi_sayisi", "Bu bankadaki kredi sayısı", "adet", "oran (sayım)", "—"],
    ["meslek", "Meslek / nitelik düzeyi", "—", "sıralı", "—"],
    ["bakmakla_yukumlu", "Bakmakla yükümlü kişi sayısı", "kişi", "oran (sayım)", "—"],
    ["telefon", "Kayıtlı telefon", "—", "nominal (ikili)", "—"],
    ["yabanci_isci", "Yabancı işçi mi", "—", "nominal (ikili)", "—"],
    ["sinif", "HEDEF: kredi riski (iyi / kötü)", "—", "nominal (ikili)", "—"],
]
T(["Sütun", "Ne ölçüyor", "Birim", "Ölçek türü", "Eksik gösterimi"], sozluk, [3.4, 4.6, 1.9, 3.5, 3.0], boyut=8.5,
  alt_yazi="Veri sözlüğü. Hiçbir sütunda boş hücre yoktur; üç sütunda eksiğe benzeyen kategoriler ayrı cevap olarak kodlanmıştır.")
P("Ölçek türü değerlerin anlamından belirlendi. Bakiye ve birikim aralıkları doğal bir sıra taşır; ancak ‘hesap yok’ ve ‘bilinmiyor’ bu sıranın hiçbir yerine konamaz. Bu yüzden en dürüst tanım \"sıralı + sıra dışı bir kategori\"dir.")

H2("2.3 Keşifsel veri analizi (EDA)")
T(["Sütun", "En küçük", "Q1", "Medyan", "Q3", "En büyük", "Ortalama", "Çarpıklık"],
  [["sure_ay (ay)", "4", "12", "18", "24", "72", "20,9", "1,09"],
   ["kredi_tutari (DM)", "250", "1.366", "2.320", "3.972", "18.424", "3.271", "1,95"],
   ["yas (yıl)", "19", "27", "33", "42", "75", "35,5", "1,02"]],
  [3.2, 1.7, 1.7, 1.8, 1.7, 1.9, 2.0, 2.0], alt_yazi="Sürekli sütunların beş sayı özeti (tüm veri).")
S2(G["hedef"], 5.6, G["amac"], 9.6, "Hedef dağılımı (solda: 700 iyi / 300 kötü) ve kredi amacına göre kötü oranı (sağda).")
S(G["surekli"], 16.0, "Sürekli sütunların sınıfa göre dağılımı.")
S(G["hesap"], 16.0, "Vadesiz hesap durumu ve kredi geçmişine göre kötü oranı (kesikli çizgi: genel oran %30).")
S2(G["kutu"], 10.2, G["korelasyon"], 5.6, "Sınıfa göre kutu grafikleri (solda) ve sayısal sütunlar arası Spearman korelasyonu (sağda).")
P("**Bulgular:**", sonra=2)
M(["**Dengesiz hedef:** başvuruların %30'u kötü. Herkese kredi veren kural %70 doğrulukla en pahalı kuraldır; doğruluk bu problemde yanıltıcıdır.",
   "**Hesap durumu en güçlü ayrımı yapıyor:** kötü oranı ‘< 0 DM’ grubunda %49, ‘hesap yok’ grubunda %12. Süre uzadıkça kötü oranı artıyor.",
   "**Eksiğe benzeyen kategoriler bilgi taşıyor:** ‘hesap yok’ (394 kişi) %11,7; ‘birikim bilinmiyor / yok’ (183) %17,5; ‘mülk bilinmiyor / yok’ (154) %43,5 kötü oranı (genel %30).",
   "**Aykırı değer taraması (IQR kuralı):** süre 70 satır (bunlarda kötü oranı %57), tutar 72 satır (%54), yaş 23 satır (%26). Değerler gerçekçidir (uzun vadeli, yüksek tutarlı krediler); veri hatası görünmüyor.",
   "**Ters sezgi:** kredi geçmişi ‘kritik hesap / başka bankada kredi’ olanlarda kötü oranı %17, ‘kredi yok / hepsi ödendi’ olanlarda %62 (n = 40). Olası açıklama seçilim yanlılığıdır: banka riskli gördüğü başvuruları geçmişte zaten reddetmiş olabilir.",
   "**Korelasyon:** yalnızca süre ile tutar arasında belirgin ilişki var (Spearman 0,62); diğerleri |0,31|'in altında.",
   "**Nadir kategoriler (n < 25):** amaçta tamir 22, ev aletleri 12, diğer 12, yeniden eğitim 9; meslekte ‘işsiz / vasıfsız (yerleşik değil)’ 22. Veride ‘tatil’ amacı ve ‘kadın: bekâr’ kategorisi hiç yok."])

H2("2.4 Veri kalitesi — altı boyut")
T(["Boyut", "Değerlendirme"],
  [["Doğruluk", "Tüm değerler mümkün aralıkta (yaş 19–75, süre 4–72 ay, tutar 250–18.424 DM; 1–4 kodlu sütunlar 1–4); ancak kayıtlar dışarıdan doğrulanamıyor."],
   ["Bütünlük", "Boş hücre ve mükerrer satır yok; ‘hesap yok’, ‘birikim bilinmiyor’ ve ‘mülk bilinmiyor’ eksiğe benziyor ama bilgi taşıyan gerçek cevaplar."],
   ["Tutarlılık", "Kodlar tek biçimde yazılmış; ancak bazı kayıtlar kendi içinde çelişiyor (ör. istihdam ‘işsiz’ iken meslek ‘yönetici / serbest’). Ayrıntı: Bölüm 8."],
   ["Güncellik", "Veri 1973–1975 dönemine ait (UCI'ya 1994'te eklendi), Almanya'dan, tutarlar Alman markı; bugünkü başvuruları doğrudan temsil etmez."],
   ["İnanılırlık", "Çok kullanılan bir kıyas verisi; ancak kaynağın kendisi (UCI, 2019) kodlama bilgisinde ciddi hatalar olduğunu belirtiyor. Örneklem yalnızca verilmiş kredilerden alınmış ve kötü krediler kasıtlı olarak fazla alınmış: %30 gerçek kötü oranı değildir."],
   ["Yorumlanabilirlik", "Ham veri yalnızca kodlardan oluşuyor; anlamlar belgedeki sözlükle çözüldü. Bazı sütunlar birleşik (medeni durum + cinsiyet), bazı kategorilerin anlamı belirsiz (‘kritik hesap’)."]],
  [3.0, 13.4], boyut=9, alt_yazi="Veri kalitesinin altı boyutu (ders notu, Hafta 2).")

# ================================================================ 3
H1("3. Ön işleme")
P("Bu bölümdeki her adım bir karara dayanır; her kararın yanında neden o seçeneğin seçildiği ve diğerlerinin neden seçilmediği yazılmıştır. Ön işleme kodu defterin B bölümündedir ve tamamı scikit-learn `Pipeline` / `ColumnTransformer` içindedir.".replace("`", ""))
H2("3.1 Eksik değer envanteri ve kararı")
T(["Kılık", "Sayı", "Oran"],
  [["Boş hücre (NaN)", "0", "%0"], ["Sayısal sütunlarda sıfır değer", "0", "%0"], ["Nöbetçi değer (−1, 999 vb.)", "0", "%0"],
   ["Metin olarak eksiğe benzeyen kategori", "‘hesap yok’ 394 · ‘birikim bilinmiyor / yok’ 183 · ‘mülk bilinmiyor / yok’ 154", "%39,4 · %18,3 · %15,4"]],
  [5.2, 7.6, 3.6], alt_yazi="Eksik değer envanteri (tüm sütunlar).")
P("**Karar:** Eksiğe benzeyen üç kategori **anlamlı birer kategori** olarak bırakıldı; doldurulmadı. **Gerekçe:** Bunlar boş hücre değil, başvuranın gerçek durumunu anlatan cevaplardır (\"hesabım yok\") ve kötü oranları genel orandan belirgin biçimde farklıdır (%11,7 / %17,5 / %43,5; genel %30). **Neden en sık değerle doldurma değil:** hesap durumunda en sık değer zaten ‘hesap yok’tur; birikimde 183 kişi %36'lık ‘< 100 DM’ grubuna taşınır ve riskleri iki katına çıkmış görünürdü; mülkte en riskli 154 kişi %30,7'lik bir gruba taşınır ve gizlenirdi.")
H2("3.2 Aykırı değerler")
P("**Karar:** Hiçbir satır silinmedi. Çarpıklığı 1'den büyük olan sürekli sütunlara (süre, tutar; yaş modele girmediği için yalnızca bu ikisi) **log dönüşümü** uygulandı. **Gerekçe:** Aykırı değerler gerçekçidir ve en riskli başvuruları içerir (kötü oranı %57 ve %54). Ders notunun sağa çarpıklık testi de aynı yönü gösterir: ortalama ÷ medyan oranı tutar 1,41, süre 1,16. Log dönüşümü sıralamayı korur, geri alınabilir ve çarpıklığı belirgin biçimde azaltır (tutar 1,95 → 0,13; süre 1,09 → −0,13). Veriden parametre öğrenmez, bu yüzden sızıntı riski taşımaz; yine de her veriye aynı biçimde uygulanması için hattın içindedir. Karar ağacı yalnızca sıralamaya baktığı için etkilenmez; etkisi lojistik regresyondadır. **Neden silme değil:** süre veya tutar aykırısı 116 satırın 67'si kötü müşteridir (tüm kötülerin ≈ %22'si); model, yüksek tutarlı uzun kredilerin riskli olduğunu öğrenemezdi. **Neden kırpma değil:** satırı tutar ama \"kredi çok büyük\" bilgisini siler.")
H2("3.3 Hassas sütunlar")
P("**Karar:** `yas`, `medeni_durum_cinsiyet` ve `yabanci_isci` ana modelde **kullanılmadı**. Yaş yalnızca başvuru öncesi yasal uygunluk kuralında (18 yaş ve üzeri; veride en küçük yaş 19) kullanılır. **Gerekçe:** Ham veride bu gruplar arasında kötü oranı farkı vardır (18–25 yaş %42, 35–50 yaş %24); sütunlar modele girerse model kişiyi kendi davranışıyla değil grubuyla yargılar. Bunlar kişinin değiştiremeyeceği özelliklerdir ve \"yaşınız nedeniyle reddedildiniz\" kabul edilebilir bir red gerekçesi değildir (kısıt 3 ve 4). ‘Yabancı işçi değil’ grubu yalnızca 37 kişidir. Medeni durum sütunu da tamamen çıkarıldı, çünkü her değeri cinsiyeti açığa çıkarır ve kadınlarda medeni durumlar tek kategoride birleşik olduğu için cinsiyetten arındırılamaz. **Bedeli:** maliyet artabilir ve model aynı bilgiyi başka sütunlardan öğrenebilir; ikisi Bölüm 9'da ölçüldü.".replace("`", ""))
H2("3.4 Kodlama ve nadir kategoriler")
P("**Karar:** Kategorik sütunlar **one-hot** kodlandı. Sıralı oldukları hâlde hesap durumu, birikim, istihdam süresi ve meslek de one-hot kodlandı. **Gerekçe (ders notundaki genel kuraldan bilinçli sapma):** Ders notu sıralı sütunlar için etiket (sıra sayısı) kodlamayı önerir. Bu dört sütunda veri, etiket kodlamanın iki varsayımını bozuyor: (1) ‘hesap yok’ ve ‘bilinmiyor’ sıranın hiçbir yerine konamıyor; (2) risk basamaklar boyunca eşit adımlarla değişmiyor (aşağıdaki tablo). Bedeli 4 yerine 18 sütundur; 1000 satır için kabul edilebilir. Kuralın uygulanabildiği yerde kural izlendi: `taksit_orani` ve `ikamet_suresi` (sıralı, sıra dışı değeri yok, belgede sayısal tanımlı) sayısal olarak kullanıldı; taksit oranında kötü oranı düzenli artıyor (%25 → %33).".replace("`", ""))
T(["Sütun", "Basamaklara göre kötü oranı", "Sorun"],
  [["hesap_durumu", "< 0: %49 → 0–200: %39 → ≥ 200: %22; hesap yok: %12", "‘hesap yok’ hiçbir sıra numarasına konamaz"],
   ["birikim", "%36 → %33 → %18 → %13; bilinmiyor: %18", "aynı sorun"],
   ["istihdam_suresi", "işsiz %37 → < 1 yıl %41 → 1–4 %31 → 4–7 %22 → ≥ 7 %25", "ilk iki ve son iki basamak ters"],
   ["meslek", "%32 → %28 → %30 → %35", "risk sırayı izlemiyor"]],
  [3.0, 8.4, 5.0], alt_yazi="Sıralı sütunlarda risk basamaklar boyunca eşit adımlarla değişmiyor.")
P("**Nadir kategoriler:** eğitim verisinde **20'den az** görülen kategoriler hattın içinde otomatik olarak tek bir \"nadir\" kategorisinde birleştirildi (`OneHotEncoder(min_frequency=20)`). **Gerekçe:** 7–10 kişilik gruplardan öğrenilen oranlar şansa bağlıdır (ör. ‘yeniden eğitim’: 9 kişi, 1 kötü); dört nadir amaç birleşince ≈ 55 kişilik güvenilir bir grup oluşur. **Neden bölmeden önce elle birleştirme değil:** sayımlar tüm veriden yapılırdı; bu, \"her şey yalnızca eğitimden öğrenilir\" kuralına aykırıdır.".replace("`", ""))
H2("3.5 Ölçekleme ve bölme")
P("**Ölçekleme:** sayısal sütunlar **StandardScaler** (z-skoru) ile ölçeklendi; one-hot (0/1) sütunlar ölçeklenmedi. Yalnızca lojistik regresyon için gereklidir ve katsayıları karşılaştırılabilir kılar. Log dönüşümünden sonra çarpıklık küçük olduğu için ortalama / standart sapma uygundur. **Neden MinMax değil:** tek bir uç değer diğer tüm değerleri sıkıştırır. **Neden Robust değil:** güçlü aykırılar log ile zaten giderildi.")
P("**Bölme:** **%80 eğitim / %20 test**, hedefe göre tabakalı, `random_state=42` (eğitim 800 / 240 kötü, test 200 / 60 kötü). **Gerekçe:** hiperparametre ve eşik seçimi eğitimde çapraz doğrulamayla yapıldığı için eğitim kümesinin büyük olması önemlidir. **Neden 70/30 değil:** eğitim 700'e düşerdi. Sonuçta 17 sütun → 51 model girdisi.".replace("`", ""))
H2("3.6 Sızıntı önlemi — adımların sırası")
T(["Sıra", "Adım", "Bölmeye göre", "Neden güvenli"],
  [["1", "Veriyi okuma, kodları etiketlere çevirme", "önce", "Satır bazlı; veriden bir şey öğrenilmez"],
   ["2", "Hassas sütunları modelden çıkarma", "önce", "Sütun seçimi; istatistik hesaplanmaz"],
   ["3", "Tabakalı %80 / %20 bölme", "bölme", "—"],
   ["4", "Log dönüşümü", "sonra, hat içinde", "Parametresi yok"],
   ["5", "StandardScaler", "sonra, hat içinde", "Ortalama ve std yalnızca eğitimden"],
   ["6", "One-hot + nadir birleştirme", "sonra, hat içinde", "Kategori listesi ve sıklıklar yalnızca eğitimden"],
   ["7", "Model, hiperparametre ve eşik seçimi", "sonra", "Eğitimde 5 katlı çapraz doğrulama; test kullanılmaz"],
   ["8", "Test kümesinde değerlendirme", "en sonda, bir kez", "Kazanan önceden seçilip yazıldı"]],
  [1.1, 5.6, 3.0, 6.7], alt_yazi="Ön işleme adımlarının sırası. Çapraz doğrulamada hat ve model aynı Pipeline içinde olduğu için her katmanda yalnızca o katmanın eğitim kısmına yeniden uydurulur.")

# ================================================================ 4
H1("4. Denetimsiz analiz — OLAP / pivot özeti")
P("**Karar:** Birliktelik kuralı yerine **OLAP küpü / pivot özeti**, **Power BI** ile. **Gerekçe:** Yönerge Power BI'ı \"rapor ve OLAP\" aracı olarak tanımlar ve `.pbix` teslim paketinde zorunludur; pivot, kötü oranının birden fazla boyutta nasıl değiştiğini tek bakışta gösterir. **Neden birliktelik kuralı değil:** sayısal sütunların aralıklara bölünmesini gerektirir ve `.pbix` yine ayrıca hazırlanmak zorunda kalırdı. **Boyutlar:** satırlarda hesap durumu, sütunlarda süre grubu (≤ 12 · 13–24 · 25–36 · > 36 ay), dilimleyicide kredi amacı; ölçüler kişi sayısı ve kötü oranı (DAX: `Kötü Oranı = DIVIDE([Kötü Sayısı], [Kişi Sayısı])`). Bu iki boyut EDA'da kötü oranıyla en güçlü ilişkiyi gösteren iki sütundur. Analiz betimleyicidir, tüm veride yapıldı ve hiçbir model seçiminde kullanılmadı. Matristeki sayılar Python'daki kontrol tablosuyla birebir aynıdır.".replace("`", ""))
S(G["powerbi"], 16.2, "Power BI matrisi: hesap durumu × kredi süresi; kötü oranı (renkli) ve kişi sayısı. Renk: yeşil düşük, kırmızı yüksek oran.")
P("**Bulgular:**", sonra=2)
M(["**Hesap durumu en belirgin ayrımı yapıyor:** kötü oranı ‘< 0 DM’ grubunda %49,3, ‘hesap yok’ grubunda %11,7. Bu sıra, 2 kişilik bir hücre dışında her süre grubunda aynı kalıyor.",
   "**Süre uzadıkça risk düzenli artıyor:** %21,2 → %29,7 → %39,9 → %51,7. En riskli kesişim ‘< 0 DM × > 36 ay’ (%76,9; 26 kişi), en güvenli ‘hesap yok × ≤ 12 ay’ (%7,5; 146 kişi).",
   "**Dilimleme ve küçük hücreler:** ‘araba (yeni)’ filtresiyle kötü oranı %38,0'a çıkıyor; ancak filtreyle bazı hücreler çok küçülüyor (ör. 4 kişide %75). Oran her zaman kişi sayısıyla birlikte okunmalı."])

# ================================================================ 5
H1("5. Sınıflandırma")
H2("5.1 Model seçimi")
P("**Karar:** **Karar ağacı** ve **lojistik regresyon**. **Gerekçe:** Veri tablo biçimindedir (seyrek metin değil), sayısal ve kategorik sütunlar karışıktır. İki model de her başvuru için bir **olasılık** üretir; e1'in eşik taraması bu olasılığa dayanır. İkisi de açıklanabilirdir: ağaç her dalı bir kural cümlesine, lojistik regresyon her özelliği bir risk yönüne ve büyüklüğüne çevirir. Karar ağacı dersin kapsamındadır (Hafta 6–7); lojistik regresyon Hafta 1–10 notlarında işlenmedi, ancak yönerge açıklanabilir model için lojistik regresyon katsayılarını açıkça anar; modelin çalışma biçimi defterde (bölüm B10) açıklandı. **Neden diğerleri değil:** Naive Bayes sütunları bağımsız varsayar (süre–tutar 0,62); rastgele ormanın red gerekçesi üretmesi zordur; SVM ve yapay sinir ağı ders kapsamı dışındadır.")
H2("5.2 Hiperparametre seçimi")
P("Yalnızca eğitim kümesinde, **5 katlı tabakalı çapraz doğrulama** (her doğrulama katmanında 160 başvuru, 48 kötü) ve **GridSearchCV** ile; ölçüt **ROC AUC**. Ağaçta derinlik 2–6 × yaprakta en az 10 / 20 / 40 kişi; lojistik regresyonda C = 0,01 / 0,1 / 1 / 10 denendi. **Neden ROC AUC:** iş iki adıma ayrıldı — bu aşamada model başvuruları riske göre doğru **sıralamalı**; sıralamanın **nereden kesileceği** (eşik) Bölüm 6'da maliyete göre seçilir. **Neden 10 kat değil:** her katmanda yalnızca ≈ 24 kötü kalırdı. 6'dan derin ağaç okunabilir olmaktan çıkacağı için denenmedi.")
T(["Model", "En iyi ayar", "CV ROC AUC (ort. ± std)", "Not"],
  [["Karar ağacı", "derinlik 6, yaprakta en az 40", "0,732 ± 0,063", "derinlik 4'ten sonra fark küçük (0,72–0,73); 16 yaprak"],
   ["Lojistik regresyon", "C = 0,1", "0,779 ± 0,056", "C = 0,01 / 1 / 10: 0,769 / 0,771 / 0,765"]],
  [3.3, 4.4, 3.5, 5.2], alt_yazi="Hiperparametre seçimi sonuçları (eğitim, 5 katlı CV).")
P("Lojistik regresyon başvuruları daha iyi sıralıyor; ancak fark (0,047) katmanlar arası standart sapmayla aynı büyüklüktedir, bu yüzden üstünlük kesin değildir.")
H2("5.3 Modeller insan diliyle")
S(ekran("karar_agaci.png"), 16.4, "Seçilen karar ağacı (eğitim verisi; sayılar özgün birimlerde).")
P("**Karar ağacından iki kural** (eğitim verisi yaprakları):", sonra=2)
M(["**Red kuralı:** Hesap durumu ‘hesap yok’ değilse, kredi süresi 15,5 aydan uzunsa, birikim 100 DM'nin altındaysa, taksit oranı 3 veya 4 ise ve tutar 3.697 DM'nin üzerindeyse model \"kötü\" diyor; **çünkü** eğitim verisinde bu özellikleri taşıyan 40 başvurunun 31'i (%78) krediyi geri ödememiş.",
   "**Kabul kuralı:** Hesap durumu ‘hesap yok’, başka taksitli borcu yok, kredi geçmişi ‘kritik hesap / başka bankada kredi’ ve süre 16,5 ay veya kısaysa model \"iyi\" diyor; **çünkü** bu gruptaki 52 başvurunun hiçbiri temerrüde düşmemiş."])
T(["Riski artıran", "Katsayı", "Odds × ", "Riski azaltan", "Katsayı", "Odds ×"],
  [["hesap: < 0 DM", "+0,51", "1,66", "hesap: hesap yok", "−0,71", "0,49"],
   ["kredi süresi (log, ölçekli)", "+0,48", "1,62", "geçmiş: kritik hesap", "−0,54", "0,59"],
   ["birikim: < 100 DM", "+0,46", "1,59", "amaç: araba (ikinci el)", "−0,42", "0,66"],
   ["amaç: eğitim", "+0,41", "1,50", "istihdam: 4–7 yıl", "−0,35", "0,70"],
   ["istihdam: < 1 yıl", "+0,36", "1,43", "birikim: bilinmiyor / yok", "−0,33", "0,72"]],
  [4.2, 1.6, 1.6, 4.6, 1.6, 1.6], alt_yazi="Lojistik regresyonun en büyük katsayıları (eğitim verisi).")
P("**Lojistik regresyon bir cümleyle:** Hesabı eksi bakiyede olan başvuru için model riski artırıyor — **çünkü** katsayı +0,51; diğer her şey aynıyken kötü olma oddsu yaklaşık 1,66 katına çıkıyor. Bu bankada hesabı olmayan başvuru için ise odds yaklaşık yarıya iniyor (−0,71), bu da EDA'daki %11,7 kötü oranıyla tutarlıdır. Katsayılar düzenlileştirilmiş ve tüm kategoriler ayrı sütun olduğu için yaklaşık etki olarak okunmalıdır. ‘Kritik hesap’ katsayısının negatif çıkması, EDA'daki ters sezgi bulgusuyla aynı yöndedir.")

# ================================================================ 6
H1("6. Değerlendirme ve e1 çözümleri")
H2("6.1 Ölçüt seçimi")
P("**Ana ölçüt:** toplam maliyet (ve başvuru başına maliyet). **İkincil ölçüt:** kötüler için **duyarlılık** (kötü müşterilerin ne kadarını yakaladık?); her zaman yanında **kesinlik** (reddettiklerimizin ne kadarı gerçekten kötü?) ve **seçicilik** (iyilerin ne kadarına kredi verdik?) verildi. Pozitif sınıf **kötü = 1**'dir, çünkü pahalı hata (5) kötü müşteriyle ilgilidir. **Neden doğruluk değil:** aşağıdaki tabloda varsayılan eşik %76 doğrulukla 763 maliyet, teorik eşik %58 doğrulukla 415 maliyet veriyor — maliyet yarıya inerken doğruluk düşüyor. **Neden F1 değil:** iki hataya eşit ağırlık verir, 5:1 farkını yansıtmaz (F1 ve F2 defterde karşılaştırma için verildi).")
T(["Eşik", "Toplam maliyet", "Doğruluk", "Duyarlılık (kötü)", "Kesinlik"],
  [["0,5 (varsayılan)", "763", "%76", "%41", "%65"], ["1/6 ≈ 0,17 (teorik)", "415", "%58", "%92", "%41"]],
  [4.0, 3.0, 2.8, 3.4, 3.2], alt_yazi="Doğruluk neden yanlış yönü gösterir (lojistik regresyon, eğitim OOF).")
H2("6.2 Değerlendirme kurulumu")
M(["Tüm deneyler **eğitim kümesinde aynı 5 katmanla** yapıldı. Her başvuru için olasılık, o başvuruyu görmemiş bir modelden alındı (**out-of-fold, OOF**).",
   "**Eşik OOF olasılıklarında seçildi**; 0,01–0,99 arası 0,01 adımla 99 eşik tarandı ve maliyeti en düşük eşik seçildi. Teorik eşik 1/6 ayrı bir satır olarak eklendi. **Neden ayrı doğrulama kümesi değil:** eğitimden 200 kişi ayrılsaydı eşik ≈ 60 kötü üzerinden seçilirdi.",
   "**Sınıf ağırlığı:** veri belgesinden **5:1** (ana çözüm) ve karşılaştırma için **balanced** (yalnızca sınıf sıklığını dengeler, maliyeti bilmez). Ağırlık ve eşik birlikte de denendi. Her deneyde yalnızca bir şey değişti; hiperparametreler sabit tutuldu.",
   "**Test kümesi yalnızca kazanan için ve bir kez** kullanıldı. Kazanan, test açılmadan önce OOF maliyeti en düşük satır olarak seçilip yazdırıldı."])
S(G["roc"], 5.8, "ROC eğrileri (eğitim, OOF, ağırlıksız): lojistik regresyon AUC 0,778, karar ağacı AUC 0,738.")
H2("6.3 Eşik × toplam maliyet (e1 ek çıktısı)")
S(ekran("esik_maliyet.png"), 16.4, "Eşik × toplam maliyet (eğitim, OOF, 800 başvuru). İki model × üç ağırlık; seçilen eşikler, teorik eşik (1/6) ve taban çizgileri işaretli.")
P("**Seçilen eşik ve maliyeti:** kazanan yapılandırmada (lojistik regresyon, ağırlık 5:1) seçilen eşik **0,5**, OOF toplam maliyet **394** (başvuru başına **0,492**). Ağırlıksız lojistik regresyonda eşik taramasıyla bulunan eşik **0,21** (maliyet 404); teorik eşik 1/6 ile 415. Eğrinin dibi düzdür: 0,17–0,21 arasındaki tüm eşikler en düşük maliyetin 10 puan yakınındadır.")
H2("6.4 Tek karşılaştırma tablosu")
k = [
 ["—", "Taban: herkese ver", "—", "—", "1200", "1,500", "1,500 ± 0,000", "0,000", "—", "1,000", "0,700"],
 ["—", "Taban: herkesi reddet", "—", "—", "560", "0,700", "0,700 ± 0,000", "1,000", "0,300", "0,000", "0,300"],
 ["LR", "Varsayılan", "yok", "0,50", "763", "0,954", "0,954 ± 0,205", "0,408", "0,649", "0,905", "0,756"],
 ["LR", "Teorik eşik", "yok", "0,167", "415", "0,519", "0,519 ± 0,072", "0,921", "0,409", "0,429", "0,576"],
 ["LR", "1) Eşik taraması", "yok", "0,21", "404", "0,505", "0,505 ± 0,068", "0,879", "0,449", "0,538", "0,640"],
 ["LR", "2) Sınıf ağırlığı", "balanced", "0,50", "555", "0,694", "0,694 ± 0,144", "0,675", "0,495", "0,705", "0,696"],
 ["**LR**", "**2) Sınıf ağırlığı**", "**5:1**", "**0,50**", "**394**", "**0,492**", "**0,493 ± 0,064**", "**0,896**", "**0,444**", "**0,520**", "**0,632**"],
 ["LR", "Ağırlık + eşik", "balanced", "0,34", "397", "0,496", "0,496 ± 0,082", "0,900", "0,438", "0,505", "0,624"],
 ["LR", "Ağırlık + eşik", "5:1", "0,48", "394", "0,492", "0,492 ± 0,079", "0,904", "0,438", "0,502", "0,622"],
 ["Ağaç", "Varsayılan", "yok", "0,50", "759", "0,949", "0,949 ± 0,237", "0,442", "0,544", "0,841", "0,721"],
 ["Ağaç", "Teorik eşik", "yok", "0,167", "464", "0,580", "0,580 ± 0,090", "0,883", "0,396", "0,421", "0,560"],
 ["Ağaç", "1) Eşik taraması", "yok", "0,07", "475", "0,594", "0,594 ± 0,064", "0,962", "0,349", "0,232", "0,451"],
 ["Ağaç", "2) Sınıf ağırlığı", "balanced", "0,50", "595", "0,744", "0,744 ± 0,168", "0,642", "0,483", "0,705", "0,686"],
 ["Ağaç", "2) Sınıf ağırlığı", "5:1", "0,50", "485", "0,606", "0,606 ± 0,084", "0,879", "0,383", "0,393", "0,539"],
 ["Ağaç", "Ağırlık + eşik", "balanced", "0,31", "454", "0,568", "0,568 ± 0,103", "0,912", "0,386", "0,377", "0,538"],
 ["Ağaç", "Ağırlık + eşik", "5:1", "0,47", "464", "0,580", "0,580 ± 0,103", "0,904", "0,383", "0,377", "0,535"]]
T(["Model", "Çözüm", "Ağırlık", "Eşik", "Toplam maliyet", "Başvuru başına", "Katman ort. ± std", "Duyarlılık", "Kesinlik", "Seçicilik", "Doğruluk"],
  k, [1.1, 2.6, 1.5, 1.1, 1.4, 1.4, 2.2, 1.3, 1.3, 1.3, 1.2], boyut=7.5,
  alt_yazi="e1 karşılaştırma tablosu: üç çözüm, iki model ve taban çizgileri — eğitim, OOF, 800 başvuru, aynı 5 katman. Kalın satır: kazanan.")
P("LR: lojistik regresyon. Başvuru başına maliyet ≤ 0,525 olan tüm lojistik regresyon satırları (teorik eşik, eşik taraması, 5:1, ağırlık + eşik) eğitimde iyi hedefin altındadır; ağaç satırları asgari hedefin altındadır. Katmanlar arası standart sapma (≈ 0,06–0,10) en iyi satırlar arasındaki farklardan (394 ile 404 arası = 0,013) çok büyüktür: **en iyi lojistik regresyon yapılandırmaları istatistiksel olarak ayırt edilemez.**", boyut=10)
H2("6.5 Kazanan ve test sonucu")
P("**Kazanan (test açılmadan önce seçildi):** lojistik regresyon · sınıf ağırlığı 5:1 · eşik 0,5. Seçim kuralı: en düşük OOF maliyeti; eşitlikte daha az ayar yapılan satır (\"ağırlık + eşik 0,48\" satırı da 394'tür). Karışıklık matrisleri ders düzenindedir (satır gerçek, sütun tahmin, pozitif sınıf önce).")
T(["", "Eğitim OOF: tahmin kötü (reddet)", "Eğitim OOF: tahmin iyi (ver)", "Test: tahmin kötü (reddet)", "Test: tahmin iyi (ver)"],
  [["Gerçek: kötü", "DP = 215", "YN = 25", "DP = 51", "YN = 9"], ["Gerçek: iyi", "YP = 269", "DN = 291", "YP = 72", "DN = 68"]],
  [2.6, 3.5, 3.4, 3.5, 3.4], alt_yazi="Kazananın karışıklık matrisleri (solda eğitim OOF, sağda test).")
T(["Satır", "Toplam maliyet", "Başvuru başına", "Duyarlılık", "Kesinlik", "Seçicilik", "Doğruluk", "Hedef"],
  [["Taban: herkese ver", "300", "1,500", "0,00", "—", "1,000", "0,700", "—"],
   ["Taban: herkesi reddet", "140", "0,700", "1,00", "0,300", "0,000", "0,300", "—"],
   ["**Kazanan: LR · 5:1 · eşik 0,5**", "**117**", "**0,585**", "**0,85**", "**0,415**", "**0,486**", "**0,595**", "**asgari ✓**"]],
  [4.6, 1.8, 1.8, 1.6, 1.6, 1.6, 1.6, 1.8], alt_yazi="Test kümesinde tek değerlendirme (200 başvuru, 60 kötü). Test ROC AUC: 0,786.")
H2("6.6 Yorum ve modellerin karşılaştırması")
M(["**Asgari hedef karşılandı, iyi hedef karşılanmadı.** Kazanan, \"herkesi reddet\"ten %16, \"herkese ver\"den %61 daha ucuzdur. Aynı modelin varsayılanı 142 kötü başvuruya kredi veriyordu (OOF); kazanan 25'e indirdi.",
   "**OOF ile test arasındaki fark (0,492 → 0,585):** OOF iyimserdir, çünkü aynı katmanlar hem hiperparametre hem kazanan seçiminde kullanıldı. Test küçüktür: kaçırılan tek bir kötü başvuru maliyeti 0,025 değiştirir; test sonucu katman sonuçlarının (0,493 ± 0,064) yaklaşık 1,4 standart sapma üstündedir. Sıralama kalitesi korundu (test AUC 0,786; CV AUC 0,779).",
   "**Eşik ve ağırlık birbirinin yerine geçiyor:** 5:1 ağırlıklı modelde en iyi eşik 0,48 ≈ 0,5 — ağırlık, eşiğin yapacağı kaydırmayı zaten yapıyor (teoriyle uyumlu).",
   "**balanced ağırlık eşik 0,5'te yetersiz** (LR 555, ağaç 595): maliyeti değil, yalnızca sınıf sıklığını dengeler.",
   "**Teorik eşik veriden bulunan eşiğe yakın:** LR'de 1/6 → 415, en iyi eşik 0,21 → 404.",
   "**Hangi model neden daha iyi?** Varsayılan eşik dışındaki tüm yapılandırmalarda lojistik regresyon ağaçtan ucuzdur (en iyi 394'e karşı 454) ve başvuruları daha iyi sıralar (AUC 0,778'e karşı 0,738). Ağaç yalnızca 16 yaprak, yani birkaç farklı olasılık değeri üretir; bu yüzden eşiği ince ayarlanamaz (ör. 0,07 eşiği 1/6'dan pahalı). Lojistik regresyon her başvuruya ayrı bir olasılık verir.",
   "**Karşılaştırma:** aynı veri ve matrisle Statlog projesinin en iyi sonuçları 0,535 ve 0,538 (10 katlı CV). Bizim sonucumuz OOF 0,492, test 0,585 — aynı büyüklüktedir."])

# ================================================================ 7
H1("7. Kümeleme")
P("**Sütunlar:** kredinin yapısını anlatan üç sayısal sütun — süre, tutar (ikisi log) ve taksit oranı — z-skoru ile ölçeklendi. Hedef kümelemeye girmedi; yalnızca profilde kullanıldı. **Gerekçe:** ders notuna göre uzaklıkla çalışan yöntemlerden önce ölçeklenmeli ve k-ortalamalar kategorik sütunlarla anlamsız ortalamalar üretir. İki değerli `bakmakla_yukumlu` ve çoğunlukla 1–2 olan `kredi_sayisi` uzaklığı bölüp yapay kümeler oluşturuyordu. Siluet: altı sayısal sütunla 0,18–0,23, bu üç sütunla 0,29–0,36, one-hot ile tüm sütunlar 0,07–0,10. Hassas sütunlar kümelemeye girmedi (Strava örneği: kümeleme göstermek istemediğiniz grupları da bulur). Kümeleme tüm veride (1000) yapıldı ve hiçbir model seçiminde kullanılmadı.".replace("`", ""))
P("**Yöntem:** k-ortalamalar (k-means++, n_init = 10). **Kararlılık testi:** Ward bağlantılı hiyerarşik kümeleme, min-maks ölçekleme ve farklı tohum; benzerlik düzeltilmiş Rand indeksiyle (ARI) ölçüldü. **Neden DBSCAN değil:** sonuç parametreye çok duyarlıydı (eps 1,0 → 240 gürültü noktası; eps 1,5 → 52).")
S(ekran("kume_secimi.png"), 16.0, "Küme sayısı seçimi: dirsek (SSE) ve siluet, k = 2–8.")
T(["k", "Siluet ↑", "Davies–Bouldin ↓", "Calinski–Harabasz ↑", "ARI: Ward", "ARI: min-maks", "ARI: tohum"],
  [["2", "0,327", "1,22", "584", "0,76", "0,03", "1,00"], ["3", "**0,363**", "0,95", "664", "0,60", "0,55", "1,00"],
   ["**4**", "**0,356**", "**0,94**", "**682**", "**0,92**", "**0,92**", "**1,00**"], ["5", "0,326", "0,96", "654", "0,51", "0,55", "1,00"],
   ["6", "0,324", "1,00", "640", "0,47", "0,48", "0,97"], ["7–8", "0,303 / 0,287", "1,10 / 1,13", "602 / 567", "0,53 / 0,52", "0,37 / 0,46", "0,99 / 0,78"]],
  [1.4, 2.4, 2.4, 2.8, 2.4, 2.6, 2.4], alt_yazi="k seçimi ölçütleri ve kararlılık testi (ARI: 1 = aynı kümeler).")
P("**Seçilen k = 4:** dirsekte belirgin bir kırılma yok. Siluet en yüksek değere çok yakın (0,356 / 0,363), Davies–Bouldin ve Calinski–Harabasz en iyi, üç kararlılık testinin üçünde de ARI ≥ 0,92 (k = 3'te yalnızca 0,55–0,60) ve dört küme yorumlanabilir.")
S(ekran("kumeler.png"), 16.0, "Kümeler (süre × tutar) ve kümelere göre kötü oranı.")
T(["Küme", "Kişi", "Süre (medyan)", "Tutar (medyan)", "Taksit oranı", "Kötü oranı", "Tarif"],
  [["K1", "195", "12 ay", "2.039 DM", "2", "%19", "Kısa vadeli, orta tutarlı, taksiti gelirine göre hafif kredi alanlar — en güvenli segment"],
   ["K2", "345", "12 ay", "1.287 DM", "4", "%28", "Kısa vadeli küçük kredi alan ama taksiti gelirine göre ağır olanlar"],
   ["K3", "183", "24 ay", "5.866 DM", "2", "%35", "Uzun vadeli, çok yüksek tutarlı ama taksiti hafif kredi alanlar"],
   ["K4", "277", "27 ay", "3.552 DM", "4", "%37", "Uzun vadeli ve taksiti gelirine göre ağır olanlar — en riskli segment"]],
  [1.2, 1.1, 1.8, 2.0, 1.6, 1.6, 7.1], boyut=8.5, alt_yazi="Segment profilleri (kümeler kötü oranına göre adlandırıldı).", sol=(0, 6))
P("**Yorum:** Kümeleme iyi / kötü bilgisini görmediği hâlde kümelerin kötü oranı %19 ile %37 arasında değişiyor: vade uzadıkça risk artıyor, aynı vadede taksit yükü ağır olan segment daha riskli. **Dürüstlük notu:** ortalama siluet ≈ 0,36; kümeler **zayıf ayrılmış**tır. Başvurular dört ayrık grup değil, sürekli bir bulut oluşturuyor; segmentler bu bulutun **kararlı bir bölünmesidir, doğal sınırlar değildir.**")

# ================================================================ 8
H1("8. Anomali tespiti")
P("**Karar:** Aykırılık **mantık kurallarıyla** arandı (bağlamsal aykırılık: bir kayıtta birlikte doğru olamayacak bilgiler). Isolation Forest ve LOF yalnızca kısa bir kontrol olarak denendi. **Gerekçe:** ön kontrolde gerçek çelişkiler bulundu, bu yüzden \"veri uygun değil\" demek verinin durumunu yansıtmazdı; kurallar açık ve tek tek doğrulanabilir. **Neden istatistiksel yöntemler ana yöntem değil:** iki yöntem birbiriyle ve farklı tohumlarla tutarsızdı, doğrulayacak bir etiket yok ve aykırı oranı için bir dayanak olmadığından eşik keyfî olurdu. Temel denetimler temizdir: imkânsız değer, mükerrer başvuru ve aynı özelliklerle farklı etiket yok.")
T(["Kural (birlikte doğru olamaz)", "Çelişen", "İlgili grupta payı", "Kötü oranı"],
  [["1) yaş − çalışma süresinin alt sınırı < 15 (20 yaşında, ≥ 7 yıldır çalışıyor)", "3", "253'te %1", "%0"],
   ["2) istihdam ‘işsiz’ ama meslek ‘vasıflı / yönetici’", "45", "62'de %73", "%40"],
   ["3) kredi geçmişi ‘kredi yok / hepsi ödendi’ ama bu bankada ≥ 2 kredi", "27", "40'ta %68", "%67"],
   ["4) konut ‘kendi evi’ ama mülk ‘bilinmiyor / yok’", "32", "713'te %4", "%50"]],
  [9.4, 1.8, 2.8, 2.4], alt_yazi="Mantık kurallarıyla bulunan çelişkiler (tüm veri). En az bir kurala takılan farklı başvuru: 102 (%10).")
P("**Hata mı, keşif mi? Büyük olasılıkla hata.** Verinin UCI sayfası (South German Credit, 2019), bu verinin kodlama bilgisinde **ciddi hatalar** olduğunu belirtir ve düzeltilmiş bir sürüm yayımlar. Aynı kaynağa göre veri 1973–1975 dönemine aittir, örneklemde kötü krediler kasıtlı olarak fazla alınmıştır ve cinsiyet medeni durum sütunundan güvenilir biçimde çıkarılamaz. Kural 3'ün grubu, EDA'daki ters sezgi bulgusunun (%62) grubudur; bu bulgu kodlama hatasıyla da açıklanabilir. **Ne yapıldı?** Satırlar silinmedi ve düzeltilmedi: doğru değer bilinmiyor ve silmek verinin %10'unu atardı. Bu yüzden özellikle kredi geçmişi kategorilerinin yorumu güvenilir değildir (Bölüm 10). **İstatistiksel kontrol:** Isolation Forest ve LOF'un seçtiği en aykırı 20'şer başvurudan yalnızca 3'ü ortak; Isolation Forest farklı tohumla 20'nin 11'ini aynı seçti → istatistiksel bir aykırılık bulgusu raporlanmadı.")
H2("8b. Metin madenciliği")
P("Uygulanmadı: veri metin sütunu içermiyor (yalnızca kodlanmış kategoriler ve sayılar).")

# ================================================================ 9
H1("9. Etik ve ayrımcılık")
P("Bu bölüm katalogdaki iki soruyu ve yönergenin sorusunu cevaplar: yaş ve cinsiyet modelde olmalı mı, çıkarılırsa model bunları başka sütunlardan öğrenir mi (**varsaymadan, kontrol ederek**)? Reddedilen kişiye ne denir? Bu model sahaya çıksa kimi mağdur edebilir? Tüm sayılar **eğitim kümesinden** ve Bölüm 6'daki **aynı OOF** olasılıklarındandır; test kümesi bir kez kullanıldığı için tekrar açılmadı (ayrıca testte 25 yaş ve altı yalnızca 44 kişidir).")
H2("9.1 Vekil (proxy) testi: model yaşı öğrenebilir mi?")
P("Ders notundaki Amazon işe alım örneğinde model cinsiyet sütunu olmadan cinsiyeti başka sözcüklerden öğrenmişti. Bunu bizim verimizde test etmek için modelin gördüğü **17 sütundan \"yaş ≤ 25 mi?\"** sorusunu tahmin eden ayrı bir lojistik regresyon kuruldu (aynı hat, aynı 5 katman). Tek tek korelasyon yerine model kullanıldı, çünkü vekillik çoğu zaman birkaç sütunun birlikte taşıdığı bilgidir. **Sonuç: OOF ROC AUC = 0,764** (0,5 = vekil yok, 1 = yaş tamamen çıkarılabilir). Yaşı en çok taşıyan sütunlar: **kirada oturmak** (+1,08), vasıflı meslek (+0,63) ve uzun kredi süresi (+0,36) gençliğe; **aynı işte ≥ 7 yıl** (−0,86), yönetici meslek (−0,65), ücretsiz konut (−0,64) ve bakmakla yükümlü kişi sayısı (−0,51) yaşlılığa işaret ediyor. **Yaş sütununu silmek, modelin yaşa göre ayrım yapmasını tek başına engellemez.**")
H2("9.2 Yaş gruplarına göre red ve hata oranları")
T(["Yaş grubu", "Kişi", "Gerçek kötü oranı", "Red oranı", "İyilerin reddedilme oranı", "Kötülerin kaçırılma oranı"],
  [["19–25", "146", "0,41", "**0,75**", "**0,65**", "0,10"], ["26–35", "332", "0,29", "0,60", "0,48", "0,10"],
   ["36–50", "238", "0,24", "0,54", "0,43", "0,09"], ["51+", "84", "0,31", "0,54", "0,40", "0,15"]],
  [2.4, 1.6, 2.8, 2.2, 3.8, 3.6], alt_yazi="Kazanan modelin yaş gruplarına göre kararları (eğitim, OOF; yaş modele girmedi, yalnızca sonradan gruplamada kullanıldı).")
S(ekran("yas_red_oranlari.png"), 10.5, "Yaş gruplarına göre red oranı ve iyilerin reddedilme oranı.")
P("Gençler belirgin biçimde daha çok reddediliyor (%75'e karşı %54). Farkın bir kısmı gerçektir: gençlerde gerçek kötü oranı %41'dir. Ancak **gerçekten iyi olan gençlerin %65'i** reddediliyor; bu oran 36–50 yaşta %43, 51 yaş üstünde %40. Yani **haksız red yükü gençlerde daha ağırdır.** Kötülerin kaçırılma oranı ise gruplar arasında yakındır.")
H2("9.3 Yaş modele eklenseydi?")
T(["Model (aynı ayarlar, aynı 5 katman)", "Toplam maliyet", "Başvuru başına", "ROC AUC", "Red oranı 19–25 / 26–35 / 36–50 / 51+"],
  [["Kazanan (yaş yok)", "394", "0,492", "0,774", "%75 / %60 / %54 / %54"], ["Aynı model + yaş", "406", "0,507", "0,772", "%77 / %61 / %54 / %48"]],
  [4.6, 2.2, 2.2, 1.8, 5.6], alt_yazi="Yaşın modele eklenmesinin etkisi (eğitim, OOF; yalnızca karşılaştırma, kazanan değişmedi).")
P("Yaşı eklemek maliyeti düşürmedi (fark katmanlar arası oynamanın içinde). Yani yaşı çıkarmanın **maliyet bedeli yok**; ama yaşı çıkarmak gençlere karşı farkı da **ortadan kaldırmadı**, çünkü model yaş bilgisini vekillerden zaten alıyor. **Cevap (katalog sorusu 2):** yaş ve cinsiyet modelde olmamalı; ancak çıkarmak yetmez, sonuç gruplara göre ölçülmelidir.")
H2("9.4 Cinsiyet ve yabancı işçi neden incelenmedi?")
P("**Cinsiyet:** UCI (2019) kaynağına göre cinsiyet medeni durum sütunundan güvenilir biçimde çıkarılamaz: bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir. Bu sütundan türetilen cinsiyetle hesaplanan oranlar yanlış gruplara dayanırdı; bu veriyle cinsiyete göre ayrımcılık inceleyen çalışmaların sonuçları da bu yüzden şüphelidir. **Yabancı işçi:** ‘yabancı işçi değil’ grubu eğitimde yalnızca 31 kişidir; oran birkaç kişiyle değişir.")
H2("9.5 Reddedilen kişiye ne denir?")
P("Red gerekçesi, kararı **gerçekten veren** modelden (kazanan lojistik regresyon) üretildi: her sütunun riske katkısı = katsayı × (kişinin ölçeklenmiş değeri − eğitim ortalaması); kişinin **kendi sahip olduğu** özelliklerden riski en çok artıran 3 tanesi cümleye yazıldı. **Neden ağaç kuralı değil:** ağaç kazanan model değildir, kuralı kazananın kararını açıklamaz. Eğitim kümesinden üç örnek:")
T(["Başvuru", "p(kötü)", "Gerçek", "Kararı en çok etkileyen 3 bilgi"],
  [["538", "0,99", "kötü", "kredi süresi 48 ay (ortanca 18) · çek hesabı < 0 DM · başka yerde banka taksiti"],
   ["555", "0,76", "kötü", "mevcut işte < 1 yıl · çek hesabı 0–200 DM · birikim < 100 DM"],
   ["516", "0,50", "iyi", "çek hesabı < 0 DM · mevcut işte < 1 yıl · amaç: araba (yeni)"]],
  [1.8, 1.6, 1.6, 11.4], alt_yazi="Üç gerçek reddedilen başvuru için model tarafından üretilen gerekçeler.", sol=(0, 3))
P("**Örnek cümle (başvuru 555):** \"Sayın başvuru sahibi, kredi başvurunuz olumlu sonuçlanmadı. Kararı en çok etkileyen bilgiler: 1) Mevcut işteki süre: 1 yıldan az, 2) Çek hesabı durumu: 0–200 DM, 3) Birikim: 100 DM'den az. Bu bilgilerden biri yanlışsa veya durumunuz değiştiyse kararın bir çalışan tarafından yeniden incelenmesini isteyebilirsiniz.\"", italik=False)
P("**Cevap (katalog sorusu 3): evet, model bu cümleyi üretebilir.** Sınırları: gerekçe bir **ilişkidir**, neden-sonuç değildir; veride kodlama hataları olduğu için gerekçedeki bir bilgi yanlış kaydedilmiş olabilir (cümle bu yüzden yeniden inceleme hakkını söyler); başvuru 516 gerçekte iyidir ve eşiğe çok yakın olduğu için reddedilmiştir — 5:1 matrisi sınırdaki başvuruların reddedilmesine yol açar.")
H2("9.6 Bu model kimi mağdur edebilir?")
M(["**Gençler, kirada oturanlar, işe yeni başlayanlar:** model yaşı vekillerden öğreniyor; iyi gençlerin %65'i reddediliyor. Bu projede bir adalet düzeltmesi (ör. gruba göre eşik) uygulanmadı; bu fark modelin bilinen bir zayıflığıdır.",
   "**Genel olarak iyi başvuranlar:** maliyet matrisi bankanın zararını ölçer; model iyi başvuranların yaklaşık yarısını reddediyor (seçicilik: OOF 0,52, test 0,49). Kredi; konut, eğitim ve sağlığa erişimi etkiler — bankanın \"1 birim\" saydığı hatanın kişi için bedeli çok daha büyük olabilir.",
   "**Geçmiş kararlar:** veride yalnızca kredi almış kişiler var. Ders notundaki uyarıya göre eğitim verisi geçmişteki insan kararlarından geliyorsa model o kararların önyargısını da öğrenir.",
   "**Modelin gerçek hayatta kullanılması için gerekenler:** her red kararını bir çalışan incelemeli (model yalnızca öneri vermeli); reddedilen kişiye gerekçe cümlesi verilmeli, itiraz ve bilgi düzeltme hakkı tanınmalı; red oranları ve iyilerin reddedilme oranları yaş gruplarına göre düzenli izlenmeli; 18 yaş altına kredi verilmemesi modelin dışında bir kural olarak uygulanmalı."])

# ================================================================ 10
H1("10. Bulgular, sınırlar ve neye güvenmiyoruz")
H2("10.1 Ana bulgular")
M(["Maliyete göre ayarlanmış model, varsayılan modelin maliyetini **yaklaşık yarıya** indirdi (OOF 763 → 394). Doğruluk bu sırada %76'dan %63'e düştü: bu problemde doğruluk yanlış ölçüttür.",
   "e1'in üç çözümü aynı sonuca götürüyor: eşik taraması ile 5:1 sınıf ağırlığı birbirinin yerine geçiyor; varsayılan eşik dışındaki her yapılandırmada lojistik regresyon ağaçtan ucuz. `balanced` ağırlık maliyeti bilmediği için yetersiz.".replace("`", ""),
   "Test sonucu 0,585: **asgari hedef karşılandı, iyi hedef karşılanmadı.**",
   "Riskin en güçlü işaretleri vadesiz hesap durumu ve kredi süresidir (EDA, pivot, ağaç ve katsayılar aynı yönü gösteriyor).",
   "Yaşı modelden çıkarmak maliyet artırmadı ama gençlere karşı farkı kaldırmadı (vekil testi 0,76)."], numarali=False)
H2("10.2 Neye güvenmiyoruz?")
M(["**Verinin kodlaması.** Başvuruların %10'u kendi içinde çelişiyor ve verinin kaynağı kodlama bilgisinde ciddi hatalar olduğunu söylüyor. Özellikle kredi geçmişi kategorilerinin yorumuna (ör. ‘kritik hesap’ grubunun düşük riskli görünmesi) güvenmiyoruz.",
   "**%30'luk kötü oranı.** Örneklemde kötü krediler kasıtlı olarak fazla alınmış; gerçek portföyde kötü oranı daha düşüktür. En iyi eşik bu orana bağlı olduğu için, model gerçek bir bankada **gereğinden fazla red** verebilir ve başvuru başına maliyet rakamları gerçek bir bankanın maliyeti değildir.",
   "**Yalnızca kredi almış kişiler.** Reddedilen başvuruların ne yapacağı bilinmiyor; model geçmiş banka kararlarının süzgecinden geçmiş bir veriden öğrendi (seçilim yanlılığı). EDA'daki ters sezgi bulgusu bunun bir izi olabilir.",
   "**Test sonucunun kesinliği.** Test 200 başvuru ve 60 kötüden oluşuyor; tek bir kötü başvuru sonucu 0,025 oynatıyor. OOF sonucu (0,492) iyimserdi, test sonucu (0,585) ise küçük bir örneğe dayanıyor; ikisi arasındaki fark, maliyet tahminindeki belirsizliğin büyüklüğünü gösteriyor.",
   "**\"Kazanan\" seçimi.** En iyi lojistik regresyon satırları istatistiksel olarak ayırt edilemiyor; 5:1 ağırlığın eşik taramasından gerçekten daha iyi olduğunu söyleyemeyiz.",
   "**Sabit 5:1 maliyet.** Gerçekte kayıp kredi tutarına bağlıdır; 18.424 DM'lik bir kredi ile 250 DM'lik bir kredi aynı maliyetle sayıldı.",
   "**Zaman ve yer.** Veri 1973–1975 Almanya'sına ait; bugünkü başvuranlara geçerliliği bilinmiyor.",
   "**Kümeler.** Siluet ≈ 0,36; segmentler kararlı ama doğal sınırlar değil.",
   "**Adalet.** Model gençleri daha çok reddediyor ve bunu düzeltmedik; cinsiyete göre adaleti ise veri kodlaması nedeniyle hiç ölçemedik.",
   "**‘Hesap yok’ grubu.** Bu grubun neden en düşük riskli olduğu veriden anlaşılamıyor (başka bankada hesap? bankanın seçiciliği?); model bu gruba en güçlü olumlu katsayıyı veriyor."])

# ================================================================ NOTLAR
H1("Grup içi iş bölümü")
P("Hazırlık ve iş problemi (Adım 1) ile ilk veri incelemesi defteri Selim Altın tarafından yürütüldü. 7 Aralık 2026'dan itibaren Adım 2–10 Selim Altın ve Bilal Alsayad tarafından çevrim içi ortak toplantılarda birlikte yürütüldü; kararlar birlikte verildi ve bir karar kaydında (karar + gerekçe + tarih) tutuldu.")
H1("Yapay zekâ kullanım notu")
P("Projede Anthropic'in **Claude** asistanı kullanıldı (Ekim–Kasım 2026'da claude.ai, Aralık 2026'da Claude Code).", sonra=2)
M(["**Hangi aşamada, ne için:** konu seçimi ve onay e-postası taslağı; çalışma planı; iki defterin ve rapor üreticisinin **kodunun tamamı**; Power BI için veri dosyası ve kurulum adımları (asistan, ekibin bilgisayarında ekran kontrolüyle adımları uyguladı); her karar için seçeneklerin ve sayısal kanıtların hazırlanması; aşama alt raporlarının ve bu raporun taslağı; kararların ders notlarıyla karşılaştırılması; defterin hücre hücre açıklaması.",
   "**Kararlar:** grup tarafından verildi; asistan seçenekleri ve kanıtları sundu. Bazı kararlarda grup asistanın önerisini benimsedi: taksit oranı ve ikamet süresinin sayısal kodlanması, sınıf ağırlığı ve ağırlık + eşik denemeleri, kümeleme kararlarının tamamı ve etik incelemesinin kapsamı. Bu kararlar karar kaydında ayrıca işaretlidir.",
   "**Asistanın hataları ve düzeltmeler:** kararlar ders notlarıyla karşılaştırıldığında dört düzeltme yapıldı: veri kalitesi boyutları ders listesine göre yeniden yazıldı; lojistik regresyonun ders kapsamında olduğu yönündeki yanlış ifade düzeltildi; sıralı sütunlarda ders kuralından sapmanın gerekçesi eklendi; değerlendirme tablosuna katman ortalaması ± standart sapma ve seçicilik eklendi. Test sonucu ve kazanan bu düzeltmelerden etkilenmedi.",
   "**Sızıntı kontrolü:** asistana baştan sızıntı kuralları verildi (önce bölme, tüm ön işleme Pipeline içinde, eşik OOF'ta, test bir kez). Defterde eğitim–test ayrıklığı ve hassas sütunların model girdisinde olmadığı otomatik olarak kontrol edilir; test kümesi tek bir hücrede kullanılır."])
H1("Kaynaklar")
M(["Hofmann, H. (1994). Statlog (German Credit Data). UCI Machine Learning Repository. https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data (veri belgesi: german.doc).",
   "Grömping, U. (2019). South German Credit Data: Correcting a Widely Used Data Set. Report 4/2019, Beuth University of Applied Sciences Berlin; UCI South German Credit: https://archive.ics.uci.edu/dataset/522/south+german+credit",
   "Michie, D., Spiegelhalter, D. J. ve Taylor, C. C. (1994). Machine Learning, Neural and Statistical Classification. Ellis Horwood (Statlog sonuçları).",
   "Pedregosa, F. vd. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
   "BSM 429 Veri Madenciliği ders notları, Hafta 1–10 (2026) ve Dönem Projesi Yönerge ve Katalog."], sola=True)
H1("Teslim dosyaları")
P("GitHub deposu: https://github.com/SelimAltn/BSM429-e1-kredi-skorlama · Colab: https://colab.research.google.com/github/SelimAltn/BSM429-e1-kredi-skorlama/blob/main/notebooks/BSM429_e1_Proje.ipynb", hiza="sol", boyut=9.5)
T(["Dosya", "İçerik"],
  [["notebooks/BSM429_e1_Proje.ipynb", "Adım 1–9'un tüm kodu; baştan sona tek seferde çalışır (Bölüm A: Adım 1–2, Bölüm B: Adım 3–9)"],
   ["powerbi/BSM429_e1_OLAP.pbix", "Adım 4: OLAP / pivot raporu"],
   ["rapor/BSM429_e1_Rapor.pdf", "Bu rapor"]],
  [7.6, 8.8], boyut=9)

doc.save(DOCX)
print("Word yazıldı:", DOCX)

# ---------------------------------------------------------------- Word ile içindekiler + PDF
if "--pdf-yok" not in sys.argv:
    import win32com.client as win32
    word = win32.DispatchEx("Word.Application"); word.Visible = False
    try:
        d = word.Documents.Open(DOCX)
        for toc in d.TablesOfContents:
            toc.Update()
        d.Fields.Update()
        d.Save()
        d.ExportAsFixedFormat(PDF, 17)  # 17 = PDF
        print("Sayfa sayısı:", d.ComputeStatistics(2))
        d.Close(False)
    finally:
        word.Quit()
    print("PDF yazıldı:", PDF)
