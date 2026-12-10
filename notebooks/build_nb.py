import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# BSM 429 Veri Madenciliği — Dönem Projesi
## e1 · Kredi Skorlama — Maliyet Duyarlı Karar
**Grup:** Selim Altın (G231210558) · Bilal Alsayad (G221210552)
**Veri:** UCI Statlog German Credit (`german.data`) — 1.000 satır, 20 öznitelik + 1 hedef

Bu defter **Adım 1 (iş problemi)** ve **Adım 2 (veri anlayışı)** için hazırlanmıştır.
Ön işleme ve modelleme (Adım 3+) henüz yapılmamıştır; bu defterde **veriye hiçbir dönüşüm uygulanmaz** (yalnızca kodların okunabilir etiketlere çevrilmesi).

> 🔶 ile işaretli yerler **grubun vermesi gereken kararlardır** — kod bu kararları vermez, yalnızca karar için gereken sayıları üretir.""")

md("## 0 · Kurulum")
code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 200)
sns.set_theme(style="whitegrid")

RANDOM_STATE = 42   # Tüm proje boyunca aynı bölme ve aynı CV katmanları için tek sabit""")

md("""## 1 · Veriyi yükleme
`german.data` boşlukla ayrılmış, başlıksız bir dosyadır. Önce UCI'nin özgün adresinden okunur; erişilemezse aynı dosyanın virgüllü bir kopyası kullanılır.""")
code("""UCI_URL    = "https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/german/german.data"
MIRROR_URL = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/german.csv"

# 🔶 Sütun adlarının dili (Türkçe / İngilizce) grubun kararıdır — yalnızca bu listeyi değiştirmek yeterli
COLS = [
    "hesap_durumu",        # 1
    "sure_ay",             # 2
    "kredi_gecmisi",       # 3
    "amac",                # 4
    "kredi_tutari",        # 5
    "birikim",             # 6
    "istihdam_suresi",     # 7
    "taksit_orani",        # 8
    "medeni_durum_cinsiyet",  # 9
    "diger_borclular",     # 10
    "ikamet_suresi",       # 11
    "mulk",                # 12
    "yas",                 # 13
    "diger_taksitler",     # 14
    "konut",               # 15
    "kredi_sayisi",        # 16
    "meslek",              # 17
    "bakmakla_yukumlu",    # 18
    "telefon",             # 19
    "yabanci_isci",        # 20
    "sinif",               # 21 — hedef
]

import os
LOCAL_PATH = "../veri/german.data.csv"   # proje klasöründeki yerel kopya (Colab'da yoksa internetten okunur)

if os.path.exists(LOCAL_PATH):
    raw = pd.read_csv(LOCAL_PATH, header=None, names=COLS)
    kaynak = "yerel dosya"
else:
    try:
        raw = pd.read_csv(UCI_URL, sep=r"\s+", header=None, names=COLS)
        kaynak = "UCI"
    except Exception as e:
        raw = pd.read_csv(MIRROR_URL, header=None, names=COLS)
        kaynak = "mirror"

print("Kaynak:", kaynak, "| Boyut:", raw.shape)
raw.head()""")

md("""## 2 · Kodları okunabilir etiketlere çevirme
Kategorik sütunlar `A11`, `A12` … gibi kodlarla gelir. Anlamları veri kümesinin kendi belgesindedir (`german.doc`).
Bu adım **bir ön işleme değil, okuma kolaylığıdır**; hiçbir satır veya bilgi değişmez. Ham kodlar `raw` içinde korunur.""")
code("""KOD = {
    "hesap_durumu": {"A11": "< 0 DM", "A12": "0–200 DM", "A13": ">= 200 DM / maaş", "A14": "hesap yok"},
    "kredi_gecmisi": {"A30": "kredi yok / hepsi ödendi", "A31": "bu bankadakiler ödendi",
                      "A32": "mevcutlar düzenli ödeniyor", "A33": "geçmişte gecikme",
                      "A34": "kritik hesap / başka bankada kredi"},
    "amac": {"A40": "araba (yeni)", "A41": "araba (ikinci el)", "A42": "mobilya/ekipman",
             "A43": "radyo/TV", "A44": "ev aletleri", "A45": "tamir", "A46": "eğitim",
             "A47": "tatil", "A48": "yeniden eğitim", "A49": "iş", "A410": "diğer"},
    "birikim": {"A61": "< 100 DM", "A62": "100–500 DM", "A63": "500–1000 DM",
                "A64": ">= 1000 DM", "A65": "bilinmiyor / birikim yok"},
    "istihdam_suresi": {"A71": "işsiz", "A72": "< 1 yıl", "A73": "1–4 yıl",
                        "A74": "4–7 yıl", "A75": ">= 7 yıl"},
    "medeni_durum_cinsiyet": {"A91": "erkek: boşanmış/ayrı", "A92": "kadın: boşanmış/ayrı/evli",
                              "A93": "erkek: bekâr", "A94": "erkek: evli/dul", "A95": "kadın: bekâr"},
    "diger_borclular": {"A101": "yok", "A102": "ortak başvuran", "A103": "kefil"},
    "mulk": {"A121": "gayrimenkul", "A122": "yapı tasarrufu / hayat sigortası",
             "A123": "araba veya diğer", "A124": "bilinmiyor / mülk yok"},
    "diger_taksitler": {"A141": "banka", "A142": "mağaza", "A143": "yok"},
    "konut": {"A151": "kira", "A152": "kendi evi", "A153": "ücretsiz"},
    "meslek": {"A171": "işsiz / vasıfsız (yerleşik değil)", "A172": "vasıfsız (yerleşik)",
               "A173": "vasıflı çalışan / memur", "A174": "yönetici / serbest / yüksek nitelikli"},
    "telefon": {"A191": "yok", "A192": "var"},
    "yabanci_isci": {"A201": "evet", "A202": "hayır"},
}

df = raw.copy()
for col, m in KOD.items():
    df[col] = df[col].map(m)

# Hedef: 1 = iyi, 2 = kötü  (belgedeki tanım)
df["sinif"] = df["sinif"].map({1: "iyi", 2: "kötü"})

# Kontrol: eşlenemeyen kod kaldı mı?
eslenmeyen = {c: int(df[c].isna().sum()) for c in KOD}
print("Eşlenemeyen kod sayısı:", {k: v for k, v in eslenmeyen.items() if v} or "yok")
df.head()""")

md("""## 3 · Adım 1 için: hiçbir şey yapmayan karar kurallarının maliyeti
Veri kümesinin belgesindeki **maliyet matrisi** (satır = gerçek, sütun = tahmin):

| | tahmin: iyi | tahmin: kötü |
|---|---|---|
| **gerçek: iyi** | 0 | **1** |
| **gerçek: kötü** | **5** | 0 |

Model kurmadan önce iki basit kuralın maliyeti hesaplanır. Modelin işe yaraması için bunlardan **ucuz olanı** geçmesi gerekir.""")
code("""COST_FN = 5   # kötü müşteriye "iyi" demek (kredi verildi, geri ödenmedi)
COST_FP = 1   # iyi müşteriye "kötü" demek (kredi reddedildi, faiz geliri kaybı)

n_iyi  = (df["sinif"] == "iyi").sum()
n_kotu = (df["sinif"] == "kötü").sum()

taban = pd.DataFrame({
    "kural": ["Herkese kredi ver", "Herkesi reddet"],
    "toplam_maliyet": [n_kotu * COST_FN, n_iyi * COST_FP],
    "doğruluk": [n_iyi / len(df), n_kotu / len(df)],
})
taban["kişi_başı_maliyet"] = taban["toplam_maliyet"] / len(df)
taban""")
md("""**Gözlem:** "Herkese kredi ver" kuralı %70 doğruluk alır ama en pahalı kuraldır. Bu, neden **doğruluk yerine toplam maliyetin** ölçüt olduğunu tek tabloda gösterir.

**Teorik karar eşiği:** Bir başvuruyu reddetmek, kabul etmekten ucuzsa reddederiz:
$p(\\text{kötü}) \\cdot 5 > (1 - p(\\text{kötü})) \\cdot 1 \\;\\Rightarrow\\; p(\\text{kötü}) > 1/6 \\approx 0{,}17$

> 🔶 Adım 1'deki **başarı hedefi** (ör. "Herkesi reddet" maliyetinin altında kalmak, ya da belirli bir oranda altında kalmak) grubun kararıdır.""")

md("""## 4 · Adım 2: Veri sözlüğü
Her sütun için: ne ölçüyor · birimi · ölçek türü · eksikler nasıl işaretlenmiş · benzersiz değer sayısı.
Ölçek türleri veri belgesine dayanır; sınırdaki üç sütun (`hesap_durumu`, `birikim`, `meslek`) için ölçek türü grup kararıdır (K15, 08.12.2026). Ölçek türü verinin **anlamını** tanımlar; modelde nasıl kodlanacağı Adım 3'te ayrıca kararlaştırılır.""")
code("""sozluk = pd.DataFrame([
    ("hesap_durumu", "Mevcut vadesiz hesap bakiyesi", "DM aralığı", "sıralı (‘hesap yok’ sıra dışı)", "boş yok · ‘hesap yok’ ayrı kategori"),
    ("sure_ay", "Kredi süresi", "ay", "oran", "boş yok"),
    ("kredi_gecmisi", "Geçmiş kredi ödeme durumu", "—", "nominal", "boş yok"),
    ("amac", "Kredinin amacı", "—", "nominal", "boş yok"),
    ("kredi_tutari", "Kredi tutarı", "DM", "oran", "boş yok"),
    ("birikim", "Birikim hesabı / tahvil", "DM aralığı", "sıralı (‘bilinmiyor / yok’ sıra dışı)", "boş yok · ‘bilinmiyor / yok’ ayrı kategori"),
    ("istihdam_suresi", "Mevcut işteki süre", "yıl aralığı", "sıralı", "boş yok"),
    ("taksit_orani", "Taksitin harcanabilir gelire oranı", "1–4 kod", "sıralı", "boş yok"),
    ("medeni_durum_cinsiyet", "Medeni durum ve cinsiyet (tek sütunda)", "—", "nominal", "boş yok"),
    ("diger_borclular", "Ortak başvuran / kefil", "—", "nominal", "boş yok"),
    ("ikamet_suresi", "Mevcut adreste oturma süresi", "1–4 kod", "sıralı", "boş yok"),
    ("mulk", "En değerli mülk", "—", "nominal", "boş yok · ‘bilinmiyor / yok’ ayrı kategori"),
    ("yas", "Yaş", "yıl", "oran", "boş yok"),
    ("diger_taksitler", "Başka taksitli borçlar", "—", "nominal", "boş yok"),
    ("konut", "Konut durumu", "—", "nominal", "boş yok"),
    ("kredi_sayisi", "Bu bankadaki mevcut kredi sayısı", "adet", "oran (sayım)", "boş yok"),
    ("meslek", "Meslek / nitelik düzeyi", "—", "sıralı (nitelik düzeyi)", "boş yok"),
    ("bakmakla_yukumlu", "Bakmakla yükümlü olunan kişi sayısı", "kişi", "oran (sayım)", "boş yok"),
    ("telefon", "Kayıtlı telefon", "—", "nominal (ikili)", "boş yok"),
    ("yabanci_isci", "Yabancı işçi mi", "—", "nominal (ikili)", "boş yok"),
    ("sinif", "HEDEF — kredi riski", "—", "nominal (ikili)", "boş yok"),
], columns=["sütun", "ne ölçüyor", "birim", "ölçek türü", "eksik gösterimi"])

sozluk["benzersiz_değer"] = sozluk["sütun"].map(df.nunique())
sozluk""")

md("## 5 · Adım 2: Hedefin dağılımı")
code("""sayim = df["sinif"].value_counts()
print(sayim, "\\n")
print((sayim / len(df)).round(3))

fig, ax = plt.subplots(figsize=(4, 3))
sayim.plot.bar(ax=ax, color=["#4C72B0", "#C44E52"], rot=0)
ax.set_title("Hedef dağılımı (iyi / kötü)")
ax.set_ylabel("başvuru sayısı")
for i, v in enumerate(sayim):
    ax.text(i, v + 10, str(v), ha="center")
plt.tight_layout(); plt.show()""")

md("""## 6 · Adım 2: Özet istatistikler ve beş sayı özeti
Sayısal sütunlar. `taksit_orani` ve `ikamet_suresi` sayı gibi görünür ama 1–4 arası **kodlardır**; ortalamaları dikkatle yorumlanmalıdır.""")
code("""SAYISAL = ["sure_ay", "kredi_tutari", "yas", "taksit_orani", "ikamet_suresi",
           "kredi_sayisi", "bakmakla_yukumlu"]

ozet = df[SAYISAL].describe().T
ozet["çarpıklık"] = df[SAYISAL].skew()
ozet.round(2)""")
code("""# Beş sayı özeti: min · Q1 · medyan · Q3 · max
bes_sayi = df[SAYISAL].quantile([0, .25, .5, .75, 1]).T
bes_sayi.columns = ["min", "Q1", "medyan", "Q3", "max"]
bes_sayi""")

md("""## 7 · Adım 2: Görseller
Yönerge **en az 4 görsel** istiyor. Bu bölümdeki görseller ile hedef dağılımı ve kutu grafikleri, toplam altı görselin hepsi rapora girer (K16, 08.12.2026).""")
code("""# Görsel A — sürekli sütunların dağılımı, sınıfa göre
fig, axes = plt.subplots(1, 3, figsize=(14, 3.5))
for ax, col, baslik in zip(axes, ["sure_ay", "kredi_tutari", "yas"],
                           ["Kredi süresi (ay)", "Kredi tutarı (DM)", "Yaş (yıl)"]):
    sns.histplot(data=df, x=col, hue="sinif", bins=30, ax=ax, element="step",
                 palette={"iyi": "#4C72B0", "kötü": "#C44E52"})
    ax.set_title(baslik); ax.set_xlabel("")
plt.tight_layout(); plt.show()""")
code("""# Görsel B — kategoriye göre kötü kredi oranı
def kotu_orani(col):
    t = df.groupby(col)["sinif"].agg(n="size", kotu_orani=lambda s: (s == "kötü").mean())
    return t.sort_values("kotu_orani", ascending=False)

fig, axes = plt.subplots(1, 2, figsize=(14, 4))
for ax, col, baslik in zip(axes, ["hesap_durumu", "kredi_gecmisi"],
                           ["Vadesiz hesap durumuna göre", "Kredi geçmişine göre"]):
    t = kotu_orani(col)
    ax.barh(t.index, t["kotu_orani"], color="#C44E52")
    ax.axvline(0.30, ls="--", c="gray", lw=1)  # genel kötü oranı
    ax.set_title(f"Kötü kredi oranı — {baslik}"); ax.set_xlabel("kötü oranı")
    for y, (v, n) in enumerate(zip(t["kotu_orani"], t["n"])):
        ax.text(v + 0.005, y, f"{v:.0%}  (n={n})", va="center", fontsize=9)
    ax.invert_yaxis()
plt.tight_layout(); plt.show()""")
code("""# Görsel C — kredi amacına göre kötü oranı (n küçük kategorilere dikkat)
t = kotu_orani("amac")
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(t.index, t["kotu_orani"], color="#C44E52")
ax.axvline(0.30, ls="--", c="gray", lw=1)
for y, (v, n) in enumerate(zip(t["kotu_orani"], t["n"])):
    ax.text(v + 0.005, y, f"{v:.0%}  (n={n})", va="center", fontsize=9)
ax.invert_yaxis(); ax.set_title("Kötü kredi oranı — kredi amacına göre"); ax.set_xlabel("kötü oranı")
plt.tight_layout(); plt.show()""")
code("""# Görsel D — sayısal sütunlar arası korelasyon (Spearman: çarpık dağılımlara dayanıklı)
corr = df[SAYISAL].corr(method="spearman")
fig, ax = plt.subplots(figsize=(6.5, 5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
ax.set_title("Spearman korelasyonu (sayısal sütunlar)")
plt.tight_layout(); plt.show()""")

md("""## 8 · Adım 2: Aykırı değer taraması
Burada aykırı değerler yalnızca **tespit edilir**. Silinmesi / saklanması / dönüştürülmesi 🔶 Adım 3'te verilecek bir karardır.
Yöntem: IQR kuralı (Q1 − 1,5·IQR, Q3 + 1,5·IQR).""")
code("""def iqr_tarama(s):
    q1, q3 = s.quantile([.25, .75]); iqr = q3 - q1
    alt, ust = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    m = (s < alt) | (s > ust)
    return pd.Series({"alt_sınır": alt, "üst_sınır": ust, "aykırı_sayısı": int(m.sum()),
                      "aykırı_oranı": m.mean(),
                      "aykırılarda_kötü_oranı": (df.loc[m, "sinif"] == "kötü").mean() if m.any() else np.nan})

aykiri = df[["sure_ay", "kredi_tutari", "yas"]].apply(iqr_tarama).T
aykiri.round(3)""")
code("""fig, axes = plt.subplots(1, 3, figsize=(14, 3.5))
for ax, col in zip(axes, ["sure_ay", "kredi_tutari", "yas"]):
    sns.boxplot(data=df, x="sinif", y=col, ax=ax, hue="sinif",
                palette={"iyi": "#4C72B0", "kötü": "#C44E52"}, legend=False)
    ax.set_title(col); ax.set_xlabel("")
plt.tight_layout(); plt.show()""")
md("""**Karar için ipucu (karar değil):** Aykırı değerlerin fiziksel olarak mümkün olup olmadığına ve aykırı satırlarda kötü oranının genelden (%30) farklı olup olmadığına bakın. Fark büyükse bu satırlar modele bilgi taşıyor olabilir.""")

md("""## 9 · Adım 3'e hazırlık: Eksik değer envanteri
Yönerge eksiklerin **hangi kılıkta** olduğunu soruyor: boş · sıfır · nöbetçi değer · metin.
Bu veride boş hücre yoktur, ama bazı kategoriler **eksik bilgiye benzer**.""")
code("""# a) Gerçek boş hücreler
print("Toplam boş hücre:", int(raw.isna().sum().sum()))

# b) Sıfır değerleri (sayısal sütunlarda anlamsız sıfır var mı?)
print("\\nSıfır değer sayısı:")
print((df[SAYISAL] == 0).sum())""")
code("""# c) 'Eksik bilgiye benzeyen' kategoriler
supheli = [("hesap_durumu", "hesap yok"),
           ("birikim", "bilinmiyor / birikim yok"),
           ("mulk", "bilinmiyor / mülk yok")]

rows = []
for col, kat in supheli:
    m = df[col] == kat
    rows.append({"sütun": col, "kategori": kat, "satır": int(m.sum()), "oran": m.mean(),
                 "bu kategoride kötü oranı": (df.loc[m, "sinif"] == "kötü").mean()})
pd.DataFrame(rows).round(3)""")
md("""🔶 **Karar (Adım 3):** Bu kategoriler *eksik değer* olarak mı doldurulacak, yoksa *anlamlı bir kategori* olarak mı tutulacak?
Karar için yukarıdaki tablodaki **"bu kategoride kötü oranı"** sütununu genel orana (%30) karşı okuyun.""")
code("""# d) Belgede tanımlı ama veride hiç görünmeyen kategoriler + nadir kategoriler (n < 25)
for col, m in KOD.items():
    eksik_kat = set(m.values()) - set(df[col].unique())
    nadir = df[col].value_counts()
    nadir = nadir[nadir < 25]
    if eksik_kat or len(nadir):
        print(f"{col}:")
        if eksik_kat: print("   veride hiç yok  →", sorted(eksik_kat))
        if len(nadir): print("   nadir (n<25)    →", dict(nadir))""")
md("""🔶 **Karar (Adım 3):** Nadir kategoriler olduğu gibi mi kalacak, yoksa "diğer" altında mı birleştirilecek? (Not: çapraz doğrulamanın bazı katmanlarında bu kategoriler hiç görünmeyebilir.)""")

md("""## 10 · Adım 2: Veri kalitesi — altı boyut için kanıtlar
Altı boyut, ders notundaki (Hafta 2, §4) listedir: **Doğruluk, Bütünlük, Tutarlılık, Güncellik, İnanılırlık, Yorumlanabilirlik**. Son ikisi teknik değil kurumsaldır; kanıtları veri belgesinden gelir.""")
code("""print("Doğruluk          — yaş aralığı:", df['yas'].min(), "–", df['yas'].max(),
      "| süre:", df['sure_ay'].min(), "–", df['sure_ay'].max(), "ay",
      "| tutar:", df['kredi_tutari'].min(), "–", df['kredi_tutari'].max(), "DM")
print("Doğruluk          — 1–4 kodlu sütunlar kendi aralığında mı:",
      bool(df['taksit_orani'].between(1, 4).all() and df['ikamet_suresi'].between(1, 4).all()))
print("Bütünlük          — boş hücre:", int(raw.isna().sum().sum()),
      "| tamamen aynı (mükerrer) satır:", int(raw.duplicated().sum()))
print("Tutarlılık        — eşlenemeyen kod:", int(df[list(KOD)].isna().sum().sum()),
      "| istihdam 'işsiz' iken meslek 'yönetici / serbest' olan satır:",
      int(((df['istihdam_suresi'] == 'işsiz') & (df['meslek'].str.startswith('yönetici'))).sum()))
print("Güncellik         — veri 1973–1975 dönemine ait (UCI'ya 1994'te eklendi); para birimi DM (Euro öncesi)")
print("İnanılırlık       — kaynak UCI / Statlog; UCI (2019): kodlama bilgisinde ciddi hatalar; tabakalı örneklem, kötüler fazla alınmış")
print("Yorumlanabilirlik — ham veride yalnızca kodlar var (ör.", raw['hesap_durumu'].iloc[0], "); anlamlar german.doc sözlüğünden")""")
md("""**Veri kalitesi — altı cümle (ders notundaki altı boyutla; grup tarafından onaylandı, 10.12.2026; Güncellik ve İnanılırlık Aşama 8 bulgusuyla güncellendi):**

| Boyut | Değerlendirme |
|---|---|
| Doğruluk | Tüm değerler mümkün aralıkta (yaş 19–75, süre 4–72 ay, tutar 250–18.424 DM; 1–4 kodlu sütunlar 1–4 arasında); ancak kayıtlar dışarıdan doğrulanamıyor. |
| Bütünlük | Boş hücre ve mükerrer satır yok; ‘hesap yok’ (394), ‘birikim bilinmiyor / yok’ (183) ve ‘mülk bilinmiyor / yok’ (154) eksiğe benziyor ama bilgi taşıyan gerçek cevaplar. |
| Tutarlılık | Kodlar tek biçimde yazılmış; 33 satırda istihdam ‘işsiz’ iken meslek ‘yönetici / serbest’ — serbest meslek olabileceği için hata sayılmadı. |
| Güncellik | Veri 1973–1975 dönemine ait (UCI'ya 1994'te eklendi), Almanya'dan, tutarlar Alman markı; bugünkü başvuruları doğrudan temsil etmez. |
| İnanılırlık | UCI/Statlog'un çok kullanılan kıyas verisi; ancak kaynağın kendisi (UCI, 2019) kodlama bilgisinde ciddi hatalar olduğunu belirtiyor (Aşama 8). Örneklem yalnızca verilmiş kredilerden alınmış (reddedilen başvurular yok) ve tabakalı: kötü krediler kasıtlı olarak fazla alınmış, yani %30 gerçek kötü oranı değildir. |
| Yorumlanabilirlik | Ham veri yalnızca kodlardan oluşuyor (A11, A12 …); anlamlar veri belgesindeki sözlükle çözüldü. Bazı sütunlar birleşik (medeni durum + cinsiyet) ve bazı kategorilerin anlamı belirsiz (‘kritik hesap’). |""")

md("""## 11 · Etik bölümü için ön gözlem: hassas sütunlarda kötü oranı
Adım 9 için ham tablo. Model kurulmadan önce, verinin kendisinde gruplar arası fark var mı?""")
code("""for col in ["medeni_durum_cinsiyet", "yabanci_isci"]:
    display(kotu_orani(col).round(3))

yas_grubu = pd.cut(df["yas"], bins=[18, 25, 35, 50, 80], right=True)
display(df.groupby(yas_grubu, observed=True)["sinif"]
          .agg(n="size", kotu_orani=lambda s: (s == "kötü").mean()).round(3))""")
md("""⚠️ Bu sayılar **ham veride** gözlenen farklardır, nedensellik değildir. `yabanci_isci` sütununda grupların büyüklüğü çok farklıdır — küçük grubun oranı güvenilir olmayabilir.

---
**Sonraki adım (Adım 3):** 🔶 kararlar verildikten sonra stratified eğitim/test bölmesi → `Pipeline` içinde kodlama ve ölçekleme.""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "BSM429_e1_Adim1_2.ipynb")
print("written", len(C), "cells")
