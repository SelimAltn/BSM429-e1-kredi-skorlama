"""Defter 2'yi (Adım 3 ve sonrası) üretir:  python build_nb_adim3.py
Sonra çalıştırmak için:  jupyter nbconvert --to notebook --execute --inplace BSM429_e1_Adim3_ve_sonrasi.ipynb
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s))
code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# BSM 429 Veri Madenciliği — Dönem Projesi
## e1 · Kredi Skorlama — Maliyet Duyarlı Karar
### Defter 2: Adım 3 (Ön işleme) ve sonrası
**Grup:** Selim Altın (G231210558) · Bilal Alsayad (G221210552)

Bu defter, Adım 1–2 defterinin devamıdır (karar K25). Veri burada yeniden okunur; defter tek başına çalışır.
Bu bölümdeki her ön işleme adımı grubun bir kararına dayanır (K17–K24; ayrıntı ve gerekçeler `alt_raporlar/03_on_isleme.md`).""")

md("""## 0 · Kurulum
Kütüphaneler ve proje sabitleri. `RANDOM_STATE = 42`, Adım 1–2 defteriyle aynıdır; böylece bölme her çalıştırmada aynı çıkar.""")
code("""import os
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler, OneHotEncoder

pd.set_option("display.max_columns", 60)
pd.set_option("display.width", 200)

RANDOM_STATE = 42   # tüm proje boyunca aynı bölme ve aynı CV katmanları
COST_FN = 5         # kötü müşteriye kredi vermek (german.doc, §8)
COST_FP = 1         # iyi müşteriyi reddetmek

GORSEL_KLASORU = "../ekran_goruntuleri"      # kaydedilen grafikler (Colab'da yoksa oluşturulur)
os.makedirs(GORSEL_KLASORU, exist_ok=True)""")

md("""## 1 · Veriyi yükleme ve kodları etiketlere çevirme
Adım 1–2 defterindeki kodun aynısı. Kodların (`A11`, `A12` …) Türkçe etiketlere çevrilmesi bir ön işleme değil, **okuma kolaylığıdır**: her satır kendi içinde çevrilir, veriden hiçbir şey öğrenilmez.""")
code("""COLS = ["hesap_durumu", "sure_ay", "kredi_gecmisi", "amac", "kredi_tutari", "birikim",
        "istihdam_suresi", "taksit_orani", "medeni_durum_cinsiyet", "diger_borclular",
        "ikamet_suresi", "mulk", "yas", "diger_taksitler", "konut", "kredi_sayisi",
        "meslek", "bakmakla_yukumlu", "telefon", "yabanci_isci", "sinif"]

LOCAL_PATH = "../veri/german.data.csv"
UCI_URL = "https://archive.ics.uci.edu/ml/machine-learning-databases/statlog/german/german.data"
if os.path.exists(LOCAL_PATH):
    raw = pd.read_csv(LOCAL_PATH, header=None, names=COLS)
    kaynak = "yerel dosya"
else:                                   # ör. Colab'da yerel dosya yoksa
    raw = pd.read_csv(UCI_URL, sep=r"\\s+", header=None, names=COLS)
    kaynak = "UCI"

KOD = {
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
df["sinif"] = df["sinif"].map({1: "iyi", 2: "kötü"})

assert df.isna().sum().sum() == 0, "Eşlenemeyen kod var"
print("Kaynak:", kaynak, "| Boyut:", df.shape)""")

md("""## 2 · Model dışında tutulan sütunlar (K21, K22)
| Sütun | Ne oluyor | Karar |
|---|---|---|
| `yas` | Modele girmez. Yalnızca başvuru öncesi **yasal uygunluk kuralında** (18 yaş ve üzeri) kullanılır. | K21 |
| `medeni_durum_cinsiyet` | Modele girmez. Her değeri cinsiyeti açığa çıkardığı için sütun **tamamen** çıkarılır. | K21, K22 |
| `yabanci_isci` | Modele girmez. | K21 |
| `cinsiyet` (türetilmiş) | Modele girmez. Yalnızca Aşama 9'daki adalet incelemesi için ayrı bir tabloda (`hassas`) saklanır. | K21 |

**Neden bölmeden önce yapılabilir?** Sütun çıkarmak ve `cinsiyet`'i satır satır türetmek veriden hiçbir şey öğrenmez (ortalama, sıklık vb. hesaplanmaz); bu yüzden sızıntı riski yoktur.

⚠️ **Not (10.12.2026, Adım 8 bulgusu):** Verinin UCI sayfasına göre cinsiyet bu sütundan **güvenilir biçimde çıkarılamaz** (bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir). Türetilen `cinsiyet` sütunu bu yüzden güvenilir değildir; modele zaten girmez (K21).""")
code("""UYGUNLUK_YAS = 18
print("Uygunluk kuralına (yaş >= 18) takılan başvuru sayısı:", int((df["yas"] < UYGUNLUK_YAS).sum()),
      "| veride en küçük yaş:", df["yas"].min())

df["cinsiyet"] = df["medeni_durum_cinsiyet"].str.split(":").str[0]   # 'erkek' / 'kadın'
print(df["cinsiyet"].value_counts().to_dict())

HASSAS     = ["yas", "cinsiyet", "yabanci_isci"]                          # yalnız Aşama 9 için
MODEL_DISI = ["yas", "medeni_durum_cinsiyet", "yabanci_isci", "cinsiyet"]

X = df.drop(columns=MODEL_DISI + ["sinif"])     # modelin göreceği 17 sütun
y = df["sinif"]                                 # hedef: 'iyi' / 'kötü'
hassas = df[HASSAS]
print("Modelin göreceği sütun sayısı:", X.shape[1])""")

md("""## 3 · Eğitim / test bölmesi (K24)
- **%80 eğitim / %20 test**, hedefe göre **tabakalı** (`stratify=y`): iki kümede de kötü oranı %30 kalır.
- Bölme, veriden bir şey öğrenen her adımdan (ölçekleme, kodlama) **önce** yapılır.
- Hedef bu aşamada etiket olarak (`iyi` / `kötü`) bırakıldı; hangi sınıfın 1 (pozitif) olacağı Aşama 6'daki karar 6.1'e bağlıdır.
- Hassas bilgiler (`hassas`) aynı satır numaralarıyla bölünür; böylece Aşama 9'da her kişinin grubu bilinir.""")
code("""X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE)

hassas_train = hassas.loc[X_train.index]
hassas_test  = hassas.loc[X_test.index]

bolme = pd.DataFrame({"kişi": [len(y_train), len(y_test)],
                      "kötü": [(y_train == "kötü").sum(), (y_test == "kötü").sum()]},
                     index=["eğitim", "test"])
bolme["kötü oranı"] = (bolme["kötü"] / bolme["kişi"]).round(3)
bolme""")
md("""⚠️ **Test kümesi bu noktadan sonra kilitlidir.** Modeller, hiperparametreler ve eşik yalnızca eğitim kümesinde (çapraz doğrulama ile) seçilecek; test kümesi en sonda **bir kez** kullanılacak. Yukarıda testten yalnızca boyut ve kötü oranı kontrol edildi.""")

md("""## 4 · Sütun grupları
| Grup | Sütunlar | İşlem | Karar |
|---|---|---|---|
| Log + ölçek | `sure_ay`, `kredi_tutari` | log dönüşümü → StandardScaler | K18, K23 |
| Yalnız ölçek | `taksit_orani`, `ikamet_suresi`, `kredi_sayisi`, `bakmakla_yukumlu` | StandardScaler | K23 (veri belgesi bu dört sütunu sayısal olarak tanımlar) |
| One-hot | 11 kategorik sütun | her değer için 0/1 sütunu; eğitimde 20'den az görülen değerler tek bir "nadir" sütununda | K19, K20 |

‘hesap yok’, ‘birikim bilinmiyor’ ve ‘mülk bilinmiyor’ değerleri doldurulmaz; one-hot'ta **kendi sütunlarını** alırlar (K17). Veride boş hücre olmadığı için hatta doldurma (imputer) adımı yoktur.""")
code("""LOG_SAYISAL = ["sure_ay", "kredi_tutari"]
SAYISAL     = ["taksit_orani", "ikamet_suresi", "kredi_sayisi", "bakmakla_yukumlu"]
KATEGORIK   = ["hesap_durumu", "kredi_gecmisi", "amac", "birikim", "istihdam_suresi",
               "diger_borclular", "mulk", "diger_taksitler", "konut", "meslek", "telefon"]

# Her sütun tam olarak bir gruba girmeli — eksik veya fazla sütun kalmasın
assert sorted(LOG_SAYISAL + SAYISAL + KATEGORIK) == sorted(X.columns)
print(len(LOG_SAYISAL), "+", len(SAYISAL), "+", len(KATEGORIK), "=", X.shape[1], "sütun")""")

md("""## 5 · Ön işleme hattı (`ColumnTransformer`)
Hattın iki biçimi vardır:
- **ölçekli** (`olcekli=True`): log + StandardScaler + one-hot. Ölçeğe duyarlı modeller (ör. lojistik regresyon) için.
- **ham** (`olcekli=False`): sayısal sütunlar olduğu gibi + one-hot. Karar ağacı yalnızca sıralamaya baktığı için log ve ölçekleme sonucunu değiştirmez; ham biçimde ağacın kuralları **özgün birimlerle** okunur (ör. "tutar > 7882 DM").

Fonksiyon yalnızca hattı **tanımlar**; hat burada hiçbir veriye fit edilmez.""")
code("""def on_isleme(olcekli=True):
    \"\"\"K17–K23 kararlarını uygulayan ön işleme hattı (henüz fit edilmemiş).\"\"\"
    kategorik = OneHotEncoder(
        min_frequency=20,                       # K20: eğitimde 20'den az görülen değer → 'nadir'
        handle_unknown="infrequent_if_exist",   # eğitimde hiç görülmemiş değer → 'nadir'
        sparse_output=False)
    if olcekli:
        log_hatti = Pipeline([
            ("log", FunctionTransformer(np.log, feature_names_out="one-to-one")),   # K18
            ("olcek", StandardScaler())])                                           # K23
        sayisal = StandardScaler()                                                  # K23
    else:
        log_hatti, sayisal = "passthrough", "passthrough"                           # özgün birimler
    return ColumnTransformer([
        ("log_sayisal", log_hatti, LOG_SAYISAL),
        ("sayisal", sayisal, SAYISAL),
        ("kategorik", kategorik, KATEGORIK)],
        verbose_feature_names_out=False)

on_isleme()""")

md("""## 6 · Kontrol: hat yalnızca eğitim verisine fit edilir
Hat **yalnızca `X_train`** ile fit edilir: log için öğrenilecek bir şey yoktur; ortalama ve standart sapma (StandardScaler) ile kategori listesi ve sıklıkları (OneHotEncoder) eğitim verisinden öğrenilir.""")
code("""hat = on_isleme(olcekli=True).fit(X_train)          # YALNIZCA eğitim verisi
Xt = pd.DataFrame(hat.transform(X_train), columns=hat.get_feature_names_out(), index=X_train.index)
print("Eğitim kümesi:", X_train.shape, "→ hattan sonra:", Xt.shape)

ohe = hat.named_transformers_["kategorik"]
nadir = {col: list(k) for col, k in zip(KATEGORIK, ohe.infrequent_categories_) if k is not None}
print("\\n'Nadir' sütununda birleşen değerler (eğitimde < 20):")
for col, degerler in nadir.items():
    print(f"  {col}: {degerler}")""")
md("""**Log dönüşümünün etkisi (eğitim kümesinde çarpıklık)** ve **ölçekleme sonrası ortalama / standart sapma** (≈ 0 ve ≈ 1 olmalı; pandas standart sapmayı n−1 ile böldüğü için 1,001 görünür):""")
code("""carpiklik = pd.DataFrame({"önce": X_train[LOG_SAYISAL].skew(),
                          "log sonrası": np.log(X_train[LOG_SAYISAL]).skew()}).round(2)
display(carpiklik)
display(Xt[LOG_SAYISAL + SAYISAL].agg(["mean", "std"]).round(3))""")
md("""**Ham biçim** (ağaç gibi modeller için): sayısal sütunlar değişmeden geçer, yalnızca kategorik sütunlar one-hot kodlanır.""")
code("""hat_ham = on_isleme(olcekli=False).fit(X_train)
Xh = pd.DataFrame(hat_ham.transform(X_train), columns=hat_ham.get_feature_names_out(), index=X_train.index)
assert np.allclose(Xh[LOG_SAYISAL + SAYISAL].values, X_train[LOG_SAYISAL + SAYISAL].values)
print("Ham biçim:", Xh.shape, "| sayısal sütunlar özgün değerleriyle korunuyor")""")

md("""## 7 · Sızıntı önlemi: adımların sırası
| Sıra | Adım | Bölmeye göre | Neden güvenli |
|---|---|---|---|
| 1 | Veriyi okuma, kodları etiketlere çevirme | önce | Satır bazlı; veriden bir şey öğrenilmez |
| 2 | Hassas sütunları modelden çıkarma, `cinsiyet`'i türetme (K21, K22) | önce | Sütun seçimi ve satır bazlı eşleme; veriden bir şey öğrenilmez |
| 3 | **Tabakalı %80 / %20 bölme (K24)** | **bölme** | — |
| 4 | Log dönüşümü (K18) | sonra, hat içinde | Parametresi yok; her satıra aynı fonksiyon |
| 5 | StandardScaler (K23) | sonra, hat içinde | Ortalama ve standart sapma yalnızca eğitimden |
| 6 | One-hot + nadir birleştirme (K19, K20) | sonra, hat içinde | Kategori listesi ve sıklıklar yalnızca eğitimden |
| 7 | Model, hiperparametre ve eşik seçimi | sonra, eğitimde çapraz doğrulama | Test kümesine bakılmaz |
| 8 | Test kümesinde değerlendirme | en sonda, bir kez | — |

Çapraz doğrulamada hat ve model birlikte bir `Pipeline` içinde olduğu için **her katmanda yeniden** fit edilir: doğrulama katmanı da eğitim sırasında test gibi korunur.""")
code("""# Otomatik kontroller
assert set(X_train.index).isdisjoint(X_test.index)        # eğitim ve test ayrık
assert not set(MODEL_DISI) & set(X_train.columns)         # hassas sütunlar modele girmiyor
assert (len(X_train), len(X_test)) == (800, 200)
assert y_train.value_counts()["kötü"] == 240 and y_test.value_counts()["kötü"] == 60
print("Tüm kontroller geçti.")""")

md("""# Adım 5 · Sınıflandırma modelleri
| Karar | İçerik |
|---|---|
| K31 | Modeller: **karar ağacı** ve **lojistik regresyon** |
| K32 | Hiperparametre arama: **GridSearchCV**, yalnızca eğitim verisinde |
| K33 | Ağaç: `max_depth` 2–6, `min_samples_leaf` 10/20/40 · LR: `C` 0,01/0,1/1/10 |
| K34 | Seçim ölçütü: **ROC AUC** (model başvuruları riske göre ne kadar iyi sıralıyor?) |
| K35 | Pozitif sınıf: **kötü = 1** |
| K36 | **5 katlı tabakalı** çapraz doğrulama, tüm deneylerde aynı katmanlar |

Bu adımdaki modeller **varsayılan ayarlarla** çalışır (eşik 0,5, sınıf ağırlığı yok). e1'in üç çözümü (eşik taraması, sınıf ağırlığı, model karşılaştırması) Adım 6'dadır. **Test kümesi hâlâ kilitlidir.**""")

md("""## 8 · Hedefin 0/1 kodlanması ve çapraz doğrulama katmanları (K35, K36)
Hedef `kötü = 1`, `iyi = 0` olarak kodlanır. Katmanlar bir kez tanımlanır ve sonraki tüm deneylerde aynı `CV` nesnesi kullanılır; böylece tüm karşılaştırmalar aynı bölmelerle yapılır.""")
code("""from sklearn.model_selection import StratifiedKFold, GridSearchCV
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text
from sklearn.linear_model import LogisticRegression
import matplotlib.pyplot as plt
import warnings
# scikit-learn 1.6 + güncel SciPy sürüm uyumsuzluğundan gelen zararsız uyarı ("iprint"); sonuçları etkilemez
warnings.filterwarnings("ignore", message="Unknown solver options")

y_train01 = (y_train == "kötü").astype(int)   # K35: kötü = 1, iyi = 0
y_test01  = (y_test == "kötü").astype(int)    # test kilitli: yalnızca Adım 6'nın sonunda bir kez kullanılacak

CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)   # K36

katmanlar = pd.DataFrame([{"katman": i + 1, "doğrulama kişi": len(d), "doğrulama kötü": int(y_train01.iloc[d].sum())}
                          for i, (_, d) in enumerate(CV.split(X_train, y_train01))])
katmanlar""")

md("""## 9 · Model 1: Karar ağacı (K31, K33)
- Hat: **ham** ön işleme (sayısal sütunlar özgün birimlerde, kategorikler one-hot) + karar ağacı.
- GridSearchCV 5 × 3 = **15 ayar birleşimini**, her birini **5 katta** dener; ölçüt ROC AUC (K34).
- Her katmanda ön işleme ve model **yalnızca o katmanın eğitim kısmına** yeniden fit edilir.""")
code("""agac_hat = Pipeline([("on_isleme", on_isleme(olcekli=False)),
                     ("model", DecisionTreeClassifier(random_state=RANDOM_STATE))])

agac_arama = GridSearchCV(agac_hat,
                          param_grid={"model__max_depth": [2, 3, 4, 5, 6],
                                      "model__min_samples_leaf": [10, 20, 40]},
                          scoring="roc_auc", cv=CV)
agac_arama.fit(X_train, y_train01)              # YALNIZCA eğitim verisi

print("En iyi ayar:", agac_arama.best_params_, "| CV ROC AUC:", round(agac_arama.best_score_, 3))

# 15 birleşimin CV ROC AUC ortalamaları (satır: derinlik, sütun: yapraktaki en az kişi)
agac_tablo = pd.DataFrame(agac_arama.cv_results_).pivot(
    index="param_model__max_depth", columns="param_model__min_samples_leaf", values="mean_test_score")
agac_tablo.index.name, agac_tablo.columns.name = "max_depth", "min_samples_leaf"
agac_tablo.round(3)""")
md("""**Not:** En iyi birleşim (derinlik 6, yaprakta en az 40 kişi) ızgaranın sınırındadır. Daha derin ağaçlar okunabilirliği kaybettiği için ızgaraya alınmadı (K33); yapraktaki en az kişi sayısı da en büyük denenen değerdedir. Tablo, derinlik 4'ten sonra ROC AUC'nin yalnızca küçük farklarla değiştiğini gösteriyor (0,72–0,73).""")

md("""## 10 · Model 2: Lojistik regresyon (K31, K33)
**Model nasıl çalışır?** (Hafta 1–10 ders notlarında işlenmedi; kısa açıklama)
1. Her girdiye bir **ağırlık** (katsayı) verir ve hepsini toplar: z = b₀ + w₁·x₁ + w₂·x₂ + …
2. Toplamı **sigmoid** fonksiyonuyla 0–1 arasına çevirir: p(kötü) = 1 / (1 + e^(−z)). z büyüdükçe p 1'e, küçüldükçe 0'a yaklaşır.
3. Ağırlıklar, eğitim verisindeki gerçek etiketlere en iyi uyacak biçimde öğrenilir. Pozitif ağırlık riski artırır, negatif ağırlık azaltır (bölüm 13).
4. **Düzenlileştirme (C):** ağırlıkların aşırı büyümesini cezalandırır; `C` küçüldükçe ceza güçlenir, model sadeleşir.

Uzaklık değil ağırlık × girdi kullandığı için ölçeklemeye duyarlıdır (Hafta 3, §5.4) → **ölçekli** hat.

- Hat: **ölçekli** ön işleme (log + StandardScaler + one-hot) + lojistik regresyon (L2 düzenlileştirme). 4 `C` değeri × 5 kat.""")
code("""lr_hat = Pipeline([("on_isleme", on_isleme(olcekli=True)),
                   ("model", LogisticRegression(max_iter=1000))])

lr_arama = GridSearchCV(lr_hat,
                        param_grid={"model__C": [0.01, 0.1, 1, 10]},
                        scoring="roc_auc", cv=CV)
lr_arama.fit(X_train, y_train01)                # YALNIZCA eğitim verisi

print("En iyi ayar:", lr_arama.best_params_, "| CV ROC AUC:", round(lr_arama.best_score_, 3))
pd.DataFrame(lr_arama.cv_results_)[["param_model__C", "mean_test_score", "std_test_score"]] \\
  .rename(columns={"param_model__C": "C", "mean_test_score": "CV ROC AUC (ort.)", "std_test_score": "std"}).round(3)""")

md("""## 11 · İki modelin karşılaştırması (eğitimde 5 katlı CV)
ROC AUC: 0,5 = yazı-tura, 1,0 = kusursuz sıralama. Bu tablo yalnızca **sıralama kalitesini** karşılaştırır; maliyet karşılaştırması (e1) Adım 6'dadır.""")
code("""def en_iyi_satir(arama):
    r = pd.DataFrame(arama.cv_results_).iloc[arama.best_index_]
    return r["mean_test_score"], r["std_test_score"]

karsilastirma = pd.DataFrame(
    [["Karar ağacı", str({k.replace("model__", ""): v for k, v in agac_arama.best_params_.items()}), *en_iyi_satir(agac_arama)],
     ["Lojistik regresyon", str({k.replace("model__", ""): v for k, v in lr_arama.best_params_.items()}), *en_iyi_satir(lr_arama)]],
    columns=["model", "en iyi ayar", "CV ROC AUC (ort.)", "std"])
karsilastirma.round(3)""")

md("""## 12 · Açıklanabilirlik: karar ağacı
En iyi ağaç, **tüm eğitim verisiyle** yeniden fit edilmiş hâliyle çizilir (GridSearchCV bunu `best_estimator_` olarak saklar). Her kutuda: soru, kişi sayısı (`samples`), [iyi, kötü] sayıları (`value`) ve çoğunluk sınıfı.

**Okuma kuralı:** one-hot sütunlarda `hesap_durumu_hesap yok <= 0.5` sorusu "hesap durumu 'hesap yok' **değil** mi?" demektir: **sol dal = hayır (bu kategoride değil)**, sağ dal = evet.""")
code("""en_iyi_agac = agac_arama.best_estimator_
agac_ozellik = en_iyi_agac.named_steps["on_isleme"].get_feature_names_out()

derinlik = en_iyi_agac.named_steps["model"].get_depth()
fig, ax = plt.subplots(figsize=(min(6 * 2 ** (derinlik - 1), 40), 3.2 * derinlik + 2))
plot_tree(en_iyi_agac.named_steps["model"], feature_names=agac_ozellik, class_names=["iyi", "kötü"],
          filled=True, impurity=False, proportion=False, rounded=True, fontsize=9, ax=ax)
ax.set_title(f"En iyi karar ağacı (derinlik {derinlik}, {en_iyi_agac.named_steps['model'].get_n_leaves()} yaprak)")
plt.tight_layout(); plt.show()""")
code("""# Aynı ağacın metin hâli (kuralları okumak için)
print(export_text(en_iyi_agac.named_steps["model"], feature_names=list(agac_ozellik), show_weights=True))""")
md("""**Ağaçtan iki kural (eğitim verisinde):**

1. **Red kuralı** — Hesap durumu "hesap yok" **değilse**, kredi süresi **15,5 aydan uzunsa**, birikim **100 DM'nin altındaysa**, taksit oranı **3 veya 4** ise ve tutar **3.697 DM'nin üzerindeyse**, model **"kötü"** diyor; çünkü eğitim verisinde bu özellikleri taşıyan **40 başvurunun 31'i (%78)** krediyi geri ödememiş.
2. **Kabul kuralı** — Hesap durumu "hesap yok", başka taksitli borcu **yok**, kredi geçmişi "kritik hesap / başka bankada kredi" ve süre **16,5 ay veya kısaysa**, model **"iyi"** diyor; çünkü bu gruptaki **52 başvurunun hiçbiri** temerrüde düşmemiş.

⚠️ Bu sayılar **eğitim verisinin** yapraklarıdır; yeni başvurulardaki başarı Adım 6'da çapraz doğrulama ve en sonda test kümesiyle ölçülür. Varsayılan eşikte (0,5) ağacın yalnızca iki yaprağı "kötü" der; eşiğin maliyete göre ayarlanması e1'in konusudur (Adım 6).""")

md("""## 13 · Açıklanabilirlik: lojistik regresyon katsayıları
Pozitif katsayı riski (kötü olma olasılığını) **artırır**, negatif katsayı **azaltır**. `oran` = e^katsayı: o özellik "var" olduğunda (one-hot) ya da 1 standart sapma arttığında (sayısal) kötü olma **oddsunun** kaç katına çıktığını gösterir. Aşağıda en büyük 8 pozitif ve 8 negatif katsayı var.""")
code("""en_iyi_lr = lr_arama.best_estimator_
katsayi = pd.DataFrame({"özellik": en_iyi_lr.named_steps["on_isleme"].get_feature_names_out(),
                        "katsayı": en_iyi_lr.named_steps["model"].coef_[0]})
katsayi["oran (e^katsayı)"] = np.exp(katsayi["katsayı"])
katsayi = katsayi.sort_values("katsayı", ascending=False)
display(katsayi.head(8).round(3))
display(katsayi.tail(8).round(3))""")
md("""**Katsayılardan iki cümle:**

1. Hesabı **eksi bakiyede** (< 0 DM) olan başvuru için model riski **artırıyor**: katsayı +0,51, yani diğer özellikler aynıyken kötü olma oddsu yaklaşık **1,66 katına** çıkıyor.
2. Bu bankada **hesabı olmayan** başvuru için model riski **azaltıyor**: katsayı −0,71, odds yaklaşık **0,49 katına** (yarıya) iniyor — Adım 2'deki kötü oranıyla (%11,7) tutarlı.

⚠️ Tüm kategoriler one-hot ile ayrı sütun olduğu ve model düzenlileştirildiği için katsayılar "bir referans kategoriye göre" değil, yaklaşık etki olarak okunmalıdır. "Kritik hesap / başka bankada kredi" için katsayının negatif (riski azaltan) çıkması, Adım 2'deki ters sezgi bulgusuyla (olası seçilim yanlılığı) aynı yöndedir.""")

md("""# Adım 6 · Değerlendirme ve e1 (maliyet duyarlı karar)
| Karar | İçerik |
|---|---|
| K35, K36 | kötü = 1 · 5 katlı tabakalı CV (aynı `CV` nesnesi) |
| K37 | Ana ölçüt **toplam maliyet** (kötüye kredi = 5, iyiyi reddetme = 1); ikincil **duyarlılık (kötü)**, yanında her zaman **kesinlik** |
| K38 | Eşik, eğitimdeki **OOF** (çapraz doğrulama dışı) olasılıklarda seçilir — test kullanılmaz |
| K39 | Eşikler 0,01–0,99, adım 0,01; en düşük OOF maliyeti seçilir (eşitlikte en küçük eşik); teorik eşik 1/6 ayrı satır |
| K40 | Sınıf ağırlığı: **5:1** (maliyet matrisinden) ve **balanced**; Adım 5 hiperparametreleri aynen |
| K41 | Ağırlık + eşik taraması birlikte de denenir |
| K42 | Test kümesinde **yalnızca kazanan** (+ iki taban çizgisi); kazanan test açılmadan önce seçilir |

**Akış:** OOF olasılıkları → eşik × maliyet grafiği → tek karşılaştırma tablosu (taban çizgileri dâhil) → ROC ve karışıklık matrisleri → kazananın seçimi → **test kümesinde tek değerlendirme**.""")

md("""## 14 · Yardımcı fonksiyonlar
- `toplam_maliyet`: p(kötü) ≥ eşik ise **reddet**. Kötüye kredi vermek (FN) 5, iyiyi reddetmek (FP) 1 puan.
- `olcutler`: bir eşikteki maliyet ve ölçütler (duyarlılık, kesinlik, seçicilik, F1, F2, doğruluk, reddedilen sayısı). Seçicilik = iyilerin ne kadarına "iyi" dendi (Hafta 9).
- `kat_ozeti`: aynı OOF tahminlerinden, 5 katmanın her birinde ayrı ayrı başvuru başına maliyet → **ortalama ± standart sapma** (Hafta 9 proje kontrol listesi: "sonucu ortalama ± sapma olarak verin").
- `esik_tara`: 0,01–0,99 arasındaki 99 eşiğin maliyetini hesaplar, en düşüğünü seçer (K39).
- Teorik eşik: reddetmek, kabul etmekten ucuzsa reddet → p·5 > (1−p)·1 → **p > 1/6 ≈ 0,167**.""")
code("""from sklearn.base import clone
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import (recall_score, precision_score, f1_score, fbeta_score,
                             accuracy_score, confusion_matrix, roc_curve, roc_auc_score)

ESIKLER = np.round(np.arange(0.01, 1.00, 0.01), 2)         # K39: 99 eşik
TEORIK_ESIK = COST_FP / (COST_FP + COST_FN)                  # 1/6 ≈ 0,167

def toplam_maliyet(y, p, esik):
    y, red = np.asarray(y), np.asarray(p) >= esik            # red = True → başvuru reddedilir
    fn = int(((~red) & (y == 1)).sum())                      # kötüye kredi verildi (5 puan)
    fp = int((red & (y == 0)).sum())                         # iyi reddedildi (1 puan)
    return COST_FN * fn + COST_FP * fp

def olcutler(y, p, esik):
    y, tahmin = np.asarray(y), (np.asarray(p) >= esik).astype(int)
    m = toplam_maliyet(y, p, esik)
    return {"eşik": float(esik), "toplam maliyet": m, "başvuru başına": m / len(y),
            "duyarlılık (kötü)": recall_score(y, tahmin, zero_division=0),
            "kesinlik": precision_score(y, tahmin, zero_division=0),
            "seçicilik": float(((tahmin == 0) & (y == 0)).sum() / max((y == 0).sum(), 1)),
            "F1": f1_score(y, tahmin, zero_division=0),
            "F2": fbeta_score(y, tahmin, beta=2, zero_division=0),
            "doğruluk": accuracy_score(y, tahmin),
            "reddedilen": int(tahmin.sum())}

def esik_tara(y, p):
    maliyetler = np.array([toplam_maliyet(y, p, t) for t in ESIKLER])
    return ESIKLER[int(np.argmin(maliyetler))], maliyetler   # argmin: eşitlikte en küçük eşik

def hedef_etiketi(kisi_basi):                                 # K11
    return "iyi hedef ✓" if kisi_basi <= 0.525 else ("asgari hedef ✓" if kisi_basi <= 0.63 else "—")

KATLAR = [d for _, d in CV.split(X_train, y_train01)]         # cross_val_predict ile aynı 5 katman

def kat_ozeti(y, p, esik):
    y, p = np.asarray(y), np.asarray(p)
    kb = [toplam_maliyet(y[d], p[d], esik) / len(d) for d in KATLAR]   # katman başına, başvuru başına maliyet
    return {"kat ort.": float(np.mean(kb)), "kat std": float(np.std(kb, ddof=1))}

print("Teorik eşik:", round(TEORIK_ESIK, 4))""")

md("""## 15 · OOF olasılıkları: 2 model × 3 ağırlık (K38, K40)
Her yapılandırma için `cross_val_predict` aynı 5 katmanla (`CV`) çalışır: 800 başvurunun her biri, **kendisini görmemiş** bir modelden olasılık alır. Ön işleme hattı her katmanda yeniden fit edilir. Hiperparametreler Adım 5'tekiyle aynıdır; yalnızca sınıf ağırlığı değişir.""")
code("""AGIRLIKLAR = {"yok": None, "balanced": "balanced", "5:1": {0: 1, 1: 5}}     # K40
MODELLER = {"Lojistik regresyon": lr_arama.best_estimator_,
            "Karar ağacı": agac_arama.best_estimator_}

oof = {}
for model_adi, en_iyi in MODELLER.items():
    for agirlik_adi, agirlik in AGIRLIKLAR.items():
        hat = clone(en_iyi).set_params(model__class_weight=agirlik)     # aynı ayarlar, yalnız ağırlık değişir
        oof[(model_adi, agirlik_adi)] = cross_val_predict(hat, X_train, y_train01, cv=CV,
                                                          method="predict_proba")[:, 1]
print(len(oof), "yapılandırma ×", len(y_train01), "OOF olasılığı hazır")""")

md("""## 16 · Eşik × toplam maliyet grafiği (e1 zorunlu ek çıktısı)
Her eğri bir yapılandırmanın 99 eşikteki OOF toplam maliyetidir. Noktalar seçilen eşiği, gri çizgi teorik eşiği (1/6), kesikli çizgiler taban çizgilerini gösterir. Grafik ayrıca `ekran_goruntuleri/esik_maliyet.png` olarak kaydedilir.""")
code("""taban_ver = COST_FN * int(y_train01.sum())            # herkese ver: tüm kötüler kredi alır
taban_red = COST_FP * int((y_train01 == 0).sum())      # herkesi reddet: tüm iyiler reddedilir
renk = {"yok": "tab:blue", "balanced": "tab:orange", "5:1": "tab:green"}
secilen_esik = {}

fig, axes = plt.subplots(1, 2, figsize=(16, 5.5), sharey=True)
for ax, model_adi in zip(axes, MODELLER):
    for agirlik_adi in AGIRLIKLAR:
        t, maliyetler = esik_tara(y_train01, oof[(model_adi, agirlik_adi)])
        secilen_esik[(model_adi, agirlik_adi)] = t
        ax.plot(ESIKLER, maliyetler, color=renk[agirlik_adi],
                label=f"ağırlık {agirlik_adi}: eşik {t:.2f} → {maliyetler.min()} ({maliyetler.min() / len(y_train01):.3f}/başvuru)")
        ax.scatter([t], [maliyetler.min()], color=renk[agirlik_adi], s=45, zorder=3)
    ax.axvline(TEORIK_ESIK, color="gray", ls=":", label=f"teorik eşik 1/6 ≈ {TEORIK_ESIK:.3f}")
    ax.axhline(taban_red, color="red", ls="--", lw=1, label=f"herkesi reddet = {taban_red}")
    ax.axhline(taban_ver, color="black", ls="--", lw=1, label=f"herkese ver = {taban_ver}")
    ax.set_title(model_adi); ax.set_xlabel("eşik  (p(kötü) ≥ eşik → reddet)"); ax.legend(fontsize=8)
axes[0].set_ylabel("toplam maliyet (eğitim, OOF, 800 başvuru)")
fig.suptitle("Eşik × toplam maliyet — eğitim kümesi, 5 katlı çapraz doğrulama dışı tahminler")
plt.tight_layout()
if os.path.isdir("../ekran_goruntuleri"):
    fig.savefig(os.path.join(GORSEL_KLASORU, "esik_maliyet.png"), dpi=150, bbox_inches="tight")
plt.show()""")

md("""## 17 · Tek karşılaştırma tablosu (e1) — eğitimde, aynı 5 katman, taban çizgileri dâhil
Üç çözüm: **1) eşik taraması**, **2) sınıf ağırlığı**, **3) iki model**. Hepsi aynı bölmede (aynı OOF tahminleri) ve aynı ölçütle. `hedef (K11)` sütunu başvuru başına maliyeti hedeflerle karşılaştırır (asgari ≤ 0,63 · iyi ≤ 0,525). `kat ort.` ve `kat std`: aynı satırın 5 katmandaki başvuru başına maliyetinin ortalaması ve standart sapması (Hafta 9: "ortalama ± sapma").""")
code("""n = len(y_train01)
def satir(model, cozum, agirlik, p, esik):
    return {"model": model, "çözüm": cozum, "ağırlık": agirlik,
            **olcutler(y_train01, p, esik), **kat_ozeti(y_train01, p, esik)}

satirlar = [satir("—", "Taban: herkese ver", "—", np.zeros(n), 0.5),
            satir("—", "Taban: herkesi reddet", "—", np.ones(n), 0.5)]
for m in MODELLER:
    p0 = oof[(m, "yok")]
    satirlar += [
        satir(m, "Varsayılan (eşik 0,5)",   "yok",      p0, 0.5),
        satir(m, "Teorik eşik (1/6)",       "yok",      p0, TEORIK_ESIK),
        satir(m, "1) Eşik taraması",        "yok",      p0, secilen_esik[(m, "yok")]),
        satir(m, "2) Sınıf ağırlığı",       "balanced", oof[(m, "balanced")], 0.5),
        satir(m, "2) Sınıf ağırlığı",       "5:1",      oof[(m, "5:1")], 0.5),
        satir(m, "Ağırlık + eşik taraması", "balanced", oof[(m, "balanced")], secilen_esik[(m, "balanced")]),
        satir(m, "Ağırlık + eşik taraması", "5:1",      oof[(m, "5:1")], secilen_esik[(m, "5:1")]),
    ]
tablo = pd.DataFrame(satirlar)
tablo["hedef (K11)"] = tablo["başvuru başına"].map(hedef_etiketi)
tablo.round(3)""")

md("""## 18 · ROC eğrileri ve karışıklık matrisleri (eğitim, OOF)
ROC eğrisi eşikten bağımsızdır: modelin kötüleri iyilerin üstüne ne kadar iyi sıraladığını gösterir. Karışıklık matrisleri ders düzenindedir (Hafta 9): satır = gerçek, sütun = tahmin, pozitif sınıf (kötü) önce → **DP** (yakalanan kötü), **YN** (kredi alan kötü, maliyet 5), **YP** (reddedilen iyi, maliyet 1), **DN** (kredi alan iyi). (Buradaki AUC tüm OOF tahminleri birlikte hesaplandığı için Adım 5'teki katman ortalamasından biraz farklı olabilir.)""")
code("""fig, ax = plt.subplots(figsize=(5.5, 5))
for m in MODELLER:
    p = oof[(m, "yok")]
    fpr, tpr, _ = roc_curve(y_train01, p)
    ax.plot(fpr, tpr, label=f"{m} (AUC {roc_auc_score(y_train01, p):.3f})")
ax.plot([0, 1], [0, 1], "k:", label="rastgele (AUC 0,5)")
ax.set_xlabel("yanlış pozitif oranı (reddedilen iyiler)"); ax.set_ylabel("duyarlılık (yakalanan kötüler)")
ax.set_title("ROC — eğitim, OOF"); ax.legend(fontsize=8)
plt.tight_layout(); plt.show()

def karisiklik(y, p, esik):
    # Ders düzeni (Hafta 9): pozitif sınıf (kötü) önce → sol üst DP, sağ üst YN, sol alt YP, sağ alt DN
    cm = confusion_matrix(np.asarray(y), (np.asarray(p) >= esik).astype(int), labels=[1, 0])
    return pd.DataFrame(cm, index=["gerçek: kötü", "gerçek: iyi"],
                        columns=["tahmin: kötü (reddet)", "tahmin: iyi (kredi ver)"])""")

md("""## 19 · Kazananın seçimi — test açılmadan ÖNCE (K42)
Kural: model satırları arasında **OOF toplam maliyeti en düşük** satır; eşitlikte tablodaki **ilk** satır (daha az ayar yapılan). Seçim aşağıda yazdırılır ve bu noktadan sonra değiştirilmez.""")
code("""aday = tablo[tablo["model"] != "—"]
kazanan = aday.loc[aday["toplam maliyet"].idxmin()]          # idxmin: eşitlikte ilk satır
print("KAZANAN (eğitim OOF):", kazanan["model"], "·", kazanan["çözüm"], "· ağırlık", kazanan["ağırlık"],
      "· eşik", round(kazanan["eşik"], 3))
print("OOF toplam maliyet:", kazanan["toplam maliyet"], "| başvuru başına:", round(kazanan["başvuru başına"], 3))
print("\\nKarışıklık matrisi — kazanan (eğitim, OOF):")
display(karisiklik(y_train01, oof[(kazanan["model"], kazanan["ağırlık"])], kazanan["eşik"]))
print("Karışıklık matrisi — aynı modelin varsayılanı (ağırlık yok, eşik 0,5; eğitim, OOF):")
display(karisiklik(y_train01, oof[(kazanan["model"], "yok")], 0.5))""")

md("""## 20 · Test kümesinde TEK değerlendirme (K42)
⚠️ **Defterde test kümesinin kullanıldığı tek hücre budur.** Kazanan yapılandırma tüm eğitim verisiyle (800) yeniden eğitilir, test kümesine (200) bir kez uygulanır. Yanında iki taban çizgisi (model değil, yalnızca sayım) verilir.""")
code("""son_model = clone(MODELLER[kazanan["model"]]).set_params(model__class_weight=AGIRLIKLAR[kazanan["ağırlık"]])
son_model.fit(X_train, y_train01)                              # tüm eğitim verisi
p_test = son_model.predict_proba(X_test)[:, 1]                 # test: tek kullanım

nt = len(y_test01)
test_tablo = pd.DataFrame([
    {"satır": "Taban: herkese ver", **olcutler(y_test01, np.zeros(nt), 0.5)},
    {"satır": "Taban: herkesi reddet", **olcutler(y_test01, np.ones(nt), 0.5)},
    {"satır": f"Kazanan: {kazanan['model']} · {kazanan['çözüm']} · ağırlık {kazanan['ağırlık']}",
     **olcutler(y_test01, p_test, kazanan["eşik"])}])
test_tablo["hedef (K11)"] = test_tablo["başvuru başına"].map(hedef_etiketi)
display(test_tablo.round(3))
print("Karışıklık matrisi — kazanan (TEST):")
display(karisiklik(y_test01, p_test, kazanan["eşik"]))
print("Test ROC AUC (kazanan):", round(roc_auc_score(y_test01, p_test), 3))""")



md("""## 21 · Sonuç yorumu
**Test (tek değerlendirme):** Kazanan yapılandırma (lojistik regresyon, sınıf ağırlığı 5:1, eşik 0,5) test kümesinde **toplam maliyet 117 / 200 başvuru → başvuru başına 0,585**.
- **Asgari hedef (≤ 0,63) karşılandı; iyi hedef (≤ 0,525) karşılanmadı** (K11).
- "Herkesi reddet" kuralından (0,70) **%16**, "herkese ver" kuralından (1,50) **%61** daha ucuz.
- 60 kötü başvurunun **51'i** yakalandı (duyarlılık %85); reddedilen 123 başvurunun 51'i gerçekten kötü (kesinlik %41); 72 iyi başvuru reddedildi, 9 kötü başvuru kredi aldı.

**Eğitim (OOF) ile test arasındaki fark (0,492 → 0,585):**
1. OOF sonucu iyimserdir: aynı 5 katman hem hiperparametre seçiminde hem de 14 satır arasından kazanan seçiminde kullanıldı (K38 notu). Kazananın katman sonuçları 0,493 ± 0,064; test sonucu bunun yaklaşık 1,4 standart sapma üstünde.
2. Test kümesi küçüktür (200 başvuru, 60 kötü): kaçırılan tek bir kötü başvuru maliyeti 5 puan, yani başvuru başına 0,025 değiştirir.
3. Sıralama kalitesi korundu: test ROC AUC 0,786, eğitimde CV ROC AUC 0,779.

**e1 çözümleri hakkında (eğitim OOF tablosu):**
- En iyi lojistik regresyon satırları (394–404) arasındaki farklar, katmanlar arası standart sapmadan (≈ 0,06–0,08 başvuru başına) çok küçüktür: istatistiksel olarak ayırt edilemezler.
- Eşik kaydırma ve 5:1 sınıf ağırlığı neredeyse aynı maliyeti verdi (lojistik regresyon: 404 ve 394); 5:1 ağırlıklı modelde en iyi eşik 0,48 ≈ 0,5 — ağırlık, eşiğin yapacağı kaydırmayı zaten yapıyor (teoriyle uyumlu).
- `balanced` ağırlık eşik 0,5'te yetersiz kaldı (lojistik regresyon 555, ağaç 595): maliyeti değil, yalnızca sınıf sıklığını dengeler.
- Teorik eşik 1/6, veriden bulunan eşiğe yakın (lojistik regresyon: 0,17 ve 0,21; maliyet 415 ve 404).
- Varsayılan eşik (0,5) dışındaki tüm yapılandırmalarda lojistik regresyon karar ağacından ucuz.

**Karşılaştırma:** Aynı veri ve aynı 5:1 maliyet matrisiyle Statlog projesinin en iyi sonuçları başvuru başına 0,535 (Discrim) ve 0,538 (Logdisc) idi (10 katlı CV). Bizim sonucumuz eğitimde (OOF) 0,492, testte 0,585 — aynı büyüklüktedir.""")

md("""# Adım 7 · Kümeleme
| Karar | İçerik |
|---|---|
| K43 | Sütunlar: **`sure_ay`, `kredi_tutari`, `taksit_orani`** (kredinin yapısı); süre ve tutar log, sonra **z-skoru** |
| K44 | **k-ortalamalar** (k-means++, `n_init=10`, `random_state=42`) + **kararlılık testi**: Ward hiyerarşik, min-maks ölçekleme, farklı tohum (ARI) |
| K45 | k = 2–8; **dirsek + siluet** (+ Davies–Bouldin, Calinski–Harabasz) + **yorumlanabilirlik ve kararlılık** |
| K46 | Yaş, cinsiyet, yabancı işçi kümelemeye **girmez**; **tüm veri** (1000 başvuru) |

Kümeleme **hedefi görmez**; `sinif` yalnızca kümeler oluştuktan sonra **profilde** kullanılır. Bu bölüm betimleyicidir: sonuçları hiçbir model, eşik veya ön işleme seçiminde kullanılmaz (bu yüzden ölçekleme tüm veriye fit edilir; ortada bir test kümesi yoktur).""")

md("""## 22 · Kümeleme verisi (K43, K46)
Üç sütun, Adım 3'teki kararlarla aynı biçimde hazırlanır: süre ve tutar **log** (K18), sonra **z-skoru** (K23). Min-maks ölçekli kopya yalnızca kararlılık testinde kullanılır.""")
code("""from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score, adjusted_rand_score

KUME_SUTUNLARI = ["sure_ay", "kredi_tutari", "taksit_orani"]                 # K43
kume_veri = df[KUME_SUTUNLARI].astype(float)
kume_log = kume_veri.assign(sure_ay=np.log(kume_veri["sure_ay"]),              # K18
                            kredi_tutari=np.log(kume_veri["kredi_tutari"]))
Xk = StandardScaler().fit_transform(kume_log)          # z-skoru (ana)
Xk_mm = MinMaxScaler().fit_transform(kume_log)         # min-maks (yalnız kararlılık testi)
print("Kümeleme verisi:", Xk.shape, "| hedef sütunu kümelemede YOK")""")

md("""## 23 · Kaç küme? Dirsek ve siluet (K45)
- **SSE (dirsek):** küme içi kareli uzaklık toplamı; k arttıkça hep düşer, aranan yer düşüşün yavaşladığı "dirsek".
- **Siluet:** −1 ile 1 arası; 1'e yakın = sıkı ve ayrık kümeler, 0 civarı = kümeler iç içe.
- **Davies–Bouldin** (küçük iyi) ve **Calinski–Harabasz** (büyük iyi): ders notundaki ek ölçütler.
Grafik `ekran_goruntuleri/kume_secimi.png` olarak da kaydedilir.""")
code("""k_satirlari = []
km_sonuc = {}
for k in range(2, 9):
    km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(Xk)
    km_sonuc[k] = km.labels_
    k_satirlari.append({"k": k, "SSE": km.inertia_, "siluet": silhouette_score(Xk, km.labels_),
                        "Davies–Bouldin ↓": davies_bouldin_score(Xk, km.labels_),
                        "Calinski–Harabasz ↑": calinski_harabasz_score(Xk, km.labels_),
                        "en küçük küme": int(np.bincount(km.labels_).min())})
k_tablo = pd.DataFrame(k_satirlari).set_index("k")

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
axes[0].plot(k_tablo.index, k_tablo["SSE"], "o-"); axes[0].set_title("Dirsek: SSE"); axes[0].set_xlabel("k")
axes[1].plot(k_tablo.index, k_tablo["siluet"], "o-", color="tab:green"); axes[1].set_title("Ortalama siluet"); axes[1].set_xlabel("k")
plt.tight_layout()
if os.path.isdir("../ekran_goruntuleri"):
    fig.savefig(os.path.join(GORSEL_KLASORU, "kume_secimi.png"), dpi=150, bbox_inches="tight")
plt.show()
k_tablo.round(3)""")

md("""## 24 · Kararlılık testi (K44)
Ders notu: "Başka bir k, başka bir ölçekleme, başka bir algoritma. Profil yine çıkıyorsa bulgudur; kayboluyorsa değildir."
Her k için ana k-ortalamalar sonucu üç alternatifle karşılaştırılır. **Düzeltilmiş Rand indeksi (ARI):** 1 = birebir aynı kümeler, 0 = rastgele kadar benzer.""")
code("""kararlilik = []
for k in range(2, 9):
    ana = km_sonuc[k]
    ward = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(Xk)
    minmaks = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit_predict(Xk_mm)
    tohum = KMeans(n_clusters=k, n_init=10, random_state=7).fit_predict(Xk)
    kararlilik.append({"k": k, "ARI: Ward hiyerarşik": adjusted_rand_score(ana, ward),
                       "ARI: min-maks ölçekleme": adjusted_rand_score(ana, minmaks),
                       "ARI: farklı tohum": adjusted_rand_score(ana, tohum)})
pd.DataFrame(kararlilik).set_index("k").round(2)""")

md("""## 25 · Seçilen k
Seçim, K45'teki ölçütlerin birlikte okunmasıyla yapılır (aşağıdaki sayılar yukarıdaki iki tablodandır):
- Siluet en yüksek k = 3'te (0,363); **k = 4 çok yakın (0,356)**.
- Calinski–Harabasz en yüksek **k = 4**'te (682); Davies–Bouldin k = 3 ve 4'te en düşük (≈ 0,94–0,95).
- **Kararlılık:** k = 4'te üç testin üçünde de ARI ≥ 0,92 (aynı kümeler tekrar ediyor); k = 3'te Ward ve min-maks ile ARI yalnızca 0,60 ve 0,55.
- **Yorum:** k = 4 kümeleri "vade × taksit yükü" ile okunabilen dört kredi tipi veriyor (aşağıda).

→ **k = 4** seçildi. Siluet ≈ 0,36: ders notundaki Pima örneği gibi kümeler **zayıf ayrılmış**tır; bu, raporda açıkça yazılır.""")
code("""K_SECILEN = 4
etiket = km_sonuc[K_SECILEN]

# Küme numaraları rastgele olduğu için kümeler kötü oranına göre yeniden adlandırılır (K1 = en düşük)
sira = pd.Series(df["sinif"].eq("kötü").values).groupby(etiket).mean().sort_values().index
yeni_ad = {eski: f"K{i + 1}" for i, eski in enumerate(sira)}
df_kume = df.assign(kume=pd.Series(etiket).map(yeni_ad).values)

profil = df_kume.groupby("kume").agg(
    kişi=("sinif", "size"),
    süre_medyan_ay=("sure_ay", "median"),
    tutar_medyan_DM=("kredi_tutari", "median"),
    taksit_orani_medyan=("taksit_orani", "median"),
    kötü_oranı=("sinif", lambda s: s.eq("kötü").mean()))      # hedef YALNIZCA burada, sonradan
profil""")

md("""## 26 · Kümelerin görünümü
Sol: süre × tutar (tutar log ölçekte), renk = küme. Sağ: kümelerin kötü oranı; kesikli çizgi tüm verinin oranı (%30). Grafik `ekran_goruntuleri/kumeler.png` olarak da kaydedilir.""")
code("""renkler = {"K1": "tab:green", "K2": "tab:olive", "K3": "tab:orange", "K4": "tab:red"}
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5), gridspec_kw={"width_ratios": [1.6, 1]})
for k_ad, grup in df_kume.groupby("kume"):
    axes[0].scatter(grup["sure_ay"], grup["kredi_tutari"], s=12, alpha=0.6, color=renkler[k_ad],
                    label=f"{k_ad} (n={len(grup)})")
axes[0].set_yscale("log"); axes[0].set_xlabel("süre (ay)"); axes[0].set_ylabel("tutar (DM, log)")
axes[0].set_title("Kümeler: süre × tutar"); axes[0].legend(fontsize=8)
axes[1].bar(profil.index, profil["kötü_oranı"], color=[renkler[k] for k in profil.index])
axes[1].axhline(df["sinif"].eq("kötü").mean(), color="black", ls="--", lw=1, label="tüm veri %30")
axes[1].set_title("Kümelere göre kötü oranı"); axes[1].legend(fontsize=8)
plt.tight_layout()
if os.path.isdir("../ekran_goruntuleri"):
    fig.savefig(os.path.join(GORSEL_KLASORU, "kumeler.png"), dpi=150, bbox_inches="tight")
plt.show()""")


md("""Soldaki grafikte renklerin kısmen iç içe görünmesinin bir nedeni üçüncü sütundur: K1–K2 ve K3–K4 çiftleri süre ve tutarda benzer, **taksit oranında** ayrılır (grafikte görünmeyen eksen).

## 27 · Segment profilleri — her küme bir cümle
| Küme | Kişi | Süre (medyan) | Tutar (medyan) | Taksit oranı (medyan) | Kötü oranı | Tarif |
|---|---|---|---|---|---|---|
| **K1** | 195 | 12 ay | 2.039 DM | 2 | **%19** | Kısa vadeli, orta tutarlı ve taksiti gelirine göre hafif kredi alanlar — en güvenli segment |
| **K2** | 345 | 12 ay | 1.287 DM | 4 | %28 | Kısa vadeli küçük kredi alan, ama taksiti gelirine göre ağır olanlar |
| **K3** | 183 | 24 ay | 5.866 DM | 2 | %35 | Uzun vadeli, çok yüksek tutarlı ama taksiti hafif kredi alanlar |
| **K4** | 277 | 27 ay | 3.552 DM | 4 | **%37** | Uzun vadeli kredi alan ve taksiti gelirine göre ağır olanlar — en riskli segment |

Kümeleme kötü/iyi bilgisini hiç görmedi; yine de kümelerin kötü oranı **%19 ile %37** arasında değişiyor (tüm veri %30). Vade uzadıkça risk artıyor (Adım 4'teki pivot bulgusuyla tutarlı); aynı vadede taksit yükü ağır olan segment daha riskli.""")

md("""## 28 · Sonuç ve ders notundaki kontrol listesi
| Soru (Hafta 10, proje kontrol listesi) | Cevap |
|---|---|
| Hangi sütunlarla kümelediniz? Hedef dışarıda mı? | `sure_ay`, `kredi_tutari`, `taksit_orani` (K43). Hedef kümelemeye girmedi; yalnızca profilde kullanıldı. |
| Hangi ölçekleme, neden? | Süre ve tutar log (çarpık), sonra z-skoru — Adım 3 ile tutarlı (K18, K23). |
| k'yı nasıl seçtiniz? | k = 2–8; siluet k = 3 ve 4'te en yüksek (0,363 / 0,356), Calinski–Harabasz k = 4'te en yüksek, dirsek belirgin değil; k = 4 en kararlı ve yorumlanabilir → **k = 4**. |
| `n_init` kaç? Sonuç başlangıca bağlı mı? | `n_init = 10`; farklı tohumla ARI = 1,00 → başlangıca bağlı değil. |
| Kararlılık testi | k = 4'te Ward ile ARI 0,92, min-maks ölçekleme ile 0,92 → aynı segmentler tekrar ediyor: **bulgu**. |
| Profil | Yukarıdaki tablo: büyüklük, medyanlar, kötü oranı ve tek cümlelik tarif. |

**Dürüstlük notu:** Ortalama siluet ≈ 0,36: kümeler **zayıf ayrılmış**tır (ders notundaki Pima örneğiyle aynı düzey). Başvurular dört ayrık grup değil, sürekli bir bulut oluşturuyor; segmentler bu bulutun kararlı bir bölünmesidir, doğal sınırlar değildir. Kümeleme yalnızca kredinin yapısına (vade, tutar, taksit yükü) dayanır; hesap durumu gibi güçlü risk işaretleri kümelemeye girmedi.""")

md("""# Adım 8 · Anomali tespiti — kural tabanlı tutarlılık denetimi
| Karar | İçerik |
|---|---|
| K47 | Aykırılık, **mantık kurallarıyla** aranır: bir kayıtta birlikte doğru olamayacak bilgiler (bağlamsal aykırılık). İstatistiksel aykırılık yöntemleri yalnızca kısa bir kontrol olarak denenir. Bulunan satırlar **silinmez**. |

Ders notları: Hafta 1 — anomali tespitinde aykırılık "aradığınız şeyin kendisidir"; Hafta 2 — veri kalitesinde **tutarlılık**; Hafta 3 — karar sorusu "değer fiziksel olarak mümkün mü?". Yönerge: aykırılık bir yöntemle bulunur, sonra **hata mı, keşif mi** diye yorumlanır.
Bu bölüm tüm veride (1000 başvuru) çalışır ve betimleyicidir; model ve eşik seçimini değiştirmez.""")

md("""## 29 · Temel denetimler
Önce basit kontroller: imkânsız değer, mükerrer kayıt ve aynı özelliklere sahip ama farklı etiketli başvuru.""")
code("""ozellikler = [c for c in df.columns if c not in ("sinif", "cinsiyet")]
print("Sayısal aralıklar (hepsi mümkün mü?):")
display(df[["sure_ay", "kredi_tutari", "taksit_orani", "ikamet_suresi", "yas", "kredi_sayisi", "bakmakla_yukumlu"]].agg(["min", "max"]))
print("Mükerrer başvuru (hedef hariç aynı):", int(df.duplicated(subset=ozellikler).sum()))
print("Aynı özellikler, farklı etiket:", int((df.groupby(ozellikler)["sinif"].nunique() > 1).sum()))""")

md("""## 30 · Mantık kuralları (bağlamsal aykırılık)
Her kural, aynı satırda birlikte doğru olması beklenmeyen iki bilgiyi arar:
1. **Yaş ve çalışma süresi:** yaş − (çalışma süresinin alt sınırı) < 15 → 15 yaşından önce işe başlamış görünüyor.
2. **İstihdam ve meslek:** istihdam "işsiz" ama meslek "vasıflı çalışan / memur" ya da "yönetici / serbest".
3. **Kredi geçmişi ve kredi sayısı:** kredi geçmişi "kredi yok / hepsi ödendi" ama bu bankada şu anda 2 veya daha fazla kredi.
4. **Konut ve mülk:** konut "kendi evi" ama en değerli mülk "bilinmiyor / mülk yok".""")
code("""yil_alt = df["istihdam_suresi"].map({"işsiz": 0, "< 1 yıl": 0, "1–4 yıl": 1, "4–7 yıl": 4, ">= 7 yıl": 7})
kotu = df["sinif"].eq("kötü")

KURALLAR = {
    "1) yaş − çalışma yılı < 15": ((df["yas"] - yil_alt) < 15,
                                   df["istihdam_suresi"].eq(">= 7 yıl")),
    "2) işsiz ama meslek vasıflı / yönetici": (df["istihdam_suresi"].eq("işsiz") & df["meslek"].str.startswith(("vasıflı", "yönetici")),
                                               df["istihdam_suresi"].eq("işsiz")),
    "3) 'kredi yok / hepsi ödendi' ama bu bankada ≥ 2 kredi": (df["kredi_gecmisi"].str.startswith("kredi yok") & (df["kredi_sayisi"] >= 2),
                                                              df["kredi_gecmisi"].str.startswith("kredi yok")),
    "4) kendi evi ama mülk 'bilinmiyor / yok'": (df["konut"].eq("kendi evi") & df["mulk"].str.startswith("bilinmiyor"),
                                                 df["konut"].eq("kendi evi")),
}
denetim = pd.DataFrame([{"kural": ad, "çelişen satır": int(m.sum()), "ilgili grup": int(g.sum()),
                         "gruptaki payı": m.sum() / g.sum(), "çelişenlerde kötü oranı": kotu[m].mean()}
                        for ad, (m, g) in KURALLAR.items()])
herhangi = np.logical_or.reduce([m for m, _ in KURALLAR.values()])
print("En az bir kurala takılan farklı başvuru:", int(herhangi.sum()), "| tüm veride kötü oranı %30")
display(denetim.round(2))
print("Kural 1'e takılan satırlar:")
display(df.loc[KURALLAR["1) yaş − çalışma yılı < 15"][0], ["yas", "istihdam_suresi", "meslek", "sinif"]])""")

md("""## 31 · Kısa kontrol: istatistiksel aykırılık yöntemleri
Ders notlarında (Hafta 1–10) işlenmeyen iki yaygın yöntemle yalnızca bir kontrol yapılır: **Isolation Forest** (rastgele bölmelerle kolay "yalıtılan" noktaları aykırı sayar) ve **LOF** (komşularına göre seyrek bölgede kalan noktaları aykırı sayar). Her biri en aykırı %2'yi (20 başvuru) seçer. Soru: sonuç kararlı mı ve risk hakkında bir şey söylüyor mu?""")
code("""from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor

X_anom = on_isleme(olcekli=True).fit_transform(X)           # hassas sütunlar zaten X'te yok
if_42 = IsolationForest(contamination=0.02, random_state=RANDOM_STATE).fit_predict(X_anom) == -1
if_7  = IsolationForest(contamination=0.02, random_state=7).fit_predict(X_anom) == -1
lof   = LocalOutlierFactor(n_neighbors=20, contamination=0.02).fit_predict(X_anom) == -1
yk = y.eq("kötü").values
print("Isolation Forest ile LOF'un ortak seçtiği:", int((if_42 & lof).sum()), "/ 20")
print("Isolation Forest, iki farklı tohum, ortak:", int((if_42 & if_7).sum()), "/ 20")
print("Kötü oranı — IF aykırıları: %.2f | LOF aykırıları: %.2f | tüm veri: %.2f" % (yk[if_42].mean(), yk[lof].mean(), yk.mean()))""")


md("""## 32 · Yorum: hata mı, keşif mi?
**Temel denetimler temiz:** imkânsız değer, mükerrer başvuru ve aynı özelliklerle farklı etiket yok.

**Mantık kuralları 102 farklı başvuruda (%10) çelişki buldu:**
| Kural | Çelişen | Yorum |
|---|---|---|
| 1) yaş − çalışma yılı < 15 | 3 | 20 yaşında, en az 7 yıldır çalışıyor → 13 yaşında işe başlamış görünüyor. Büyük olasılıkla kayıt hatası. |
| 2) işsiz ama meslek vasıflı / yönetici | 45 / 62 | "İşsiz" olanların %73'ünün mesleği vasıflı ya da yönetici. Meslek son işi gösteriyor olabilir; ama kodlardan biri yanlış anlamlandırılmış da olabilir. |
| 3) "kredi yok / hepsi ödendi" ama bu bankada ≥ 2 kredi | 27 / 40 | Kategori adı içerikle çelişiyor. Bu grup, Adım 2'deki ters sezgi bulgusunun (kötü oranı %62) grubudur. |
| 4) kendi evi ama mülk "bilinmiyor / yok" | 32 | Kendi evinde oturan ama mülkü olmayan başvuru. |

**Yorum — büyük olasılıkla hata, keşif değil.** Verinin UCI sayfası (South German Credit, 2019), Statlog German Credit verisinin kodlama bilgisinde **"ciddi hatalar"** olduğunu belirtir ve düzeltilmiş bir sürüm yayımlar. Aynı kaynağa göre: veri **1973–1975** dönemine aittir; örneklem tabakalıdır ve **kötü krediler kasıtlı olarak fazla alınmıştır**; **cinsiyet, medeni durum sütunundan çıkarılamaz** (bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir).

**Ne yapıldı?** Satırlar silinmedi ve düzeltilmedi: doğru değer bilinmiyor ve silmek verinin %10'unu atardı. Model bu kodlarla eğitildi; bu yüzden özellikle kredi geçmişi kategorilerinin yorumu güvenilir değildir (ör. "kritik hesap" katsayısının negatif çıkması) → "neye güvenmiyorum" bölümüne yazıldı.

**İstatistiksel kontrol:** Isolation Forest ve LOF, seçtikleri 20 aykırıdan yalnızca 3'ünde anlaştı; Isolation Forest farklı tohumla 11/20 aynı kaydı seçti. Aykırıların kötü oranı (0,40 ve 0,30) 20 kişilik gruplara dayandığı için güvenilmez. Doğrulayacak bir etiket (dolandırıcılık / hata) yok ve %2'lik eşik keyfî → istatistiksel bir aykırılık bulgusu raporlanmadı.""")

md("""# Adım 9 · Etik ve ayrımcılık
Yönerge bu adımda ayrı bir ayrımcılık bölümü ve şu sorunun cevabını ister: **"Bu model gerçek hayatta kullanılsaydı kimi mağdur edebilirdi?"** e projesinin katalog soruları:
- **Soru 2:** Yaş ve cinsiyet modelde olmalı mı? Çıkarılırsa model bunları başka sütunlardan öğrenir mi? *"Varsaymayın — kontrol edin."*
- **Soru 3:** Reddedilen kişiye ne denir? Model bu cümleyi üretebilir mi?

Ders notu (Hafta 7, Amazon işe alım örneği): modelde cinsiyet sütunu yoktu, ama model cinsiyeti başka sözcüklerden öğrendi. **Sütunu silmek yetmez; vekiller (proxy) veride kalır.**

Bu adımdaki kararlar: K48 (kapsam), K49 (vekil testi yöntemi), K50 (veri: eğitim, OOF), K51 (cinsiyet ve yabancı işçi incelenmez), K52 (red gerekçesi kazanan modelden). Ayrıntı: `alt_raporlar/09_etik.md`.

⚠️ Bu adımda **test kümesi kullanılmaz** (Adım 6'da bir kez kullanıldı). Tüm sayılar eğitim kümesinden (800 başvuru) ve Adım 6'daki **aynı 5 katmanlı OOF** olasılıklarından gelir.""")

md("""## 33 · Vekil (proxy) testi: model yaşı başka sütunlardan öğrenebilir mi? (K49)
Modelin gördüğü **17 sütunla** (yaş yok) başka bir lojistik regresyon kurulur ve **"25 yaş ve altı mı?"** sorusu tahmin edilir. Aynı ön işleme hattı ve aynı 5 katman kullanılır (OOF).
- ROC AUC **0,5** → 17 sütun yaş hakkında bilgi taşımıyor (vekil yok).
- ROC AUC **1** → yaş 17 sütundan tam olarak çıkarılabiliyor.

Tek tek sütun korelasyonu yerine model kullanılır: vekillik çoğu zaman **birkaç sütunun birlikte** taşıdığı bilgidir (Amazon örneğindeki gibi).""")
code("""yas_tr = hassas_train["yas"]
genc = (yas_tr <= 25).astype(int)                               # 1 = 25 yaş ve altı
vekil = Pipeline([("on_isleme", on_isleme(olcekli=True)),
                  ("model", LogisticRegression(max_iter=1000))])
p_genc = cross_val_predict(vekil, X_train, genc, cv=CV, method="predict_proba")[:, 1]
print("Eğitimde 25 yaş ve altı:", int(genc.sum()), "kişi (%.0f%%)" % (100 * genc.mean()))
print("Vekil testi — 17 sütundan 'yaş <= 25' tahmini, OOF ROC AUC = %.3f" % roc_auc_score(genc, p_genc))

vekil.fit(X_train, genc)                                        # yalnızca hangi sütunların taşıdığını görmek için
vekil_kats = pd.Series(vekil.named_steps["model"].coef_[0],
                       index=vekil.named_steps["on_isleme"].get_feature_names_out()).sort_values()
print("Yaşı en çok taşıyan sütunlar (+ = gençliğe işaret, − = yaşlılığa işaret):")
pd.concat([vekil_kats.tail(5)[::-1], vekil_kats.head(5)]).round(2).rename("katsayı").to_frame()""")
md("""**Sonuç:** ROC AUC ≈ **0,76** → yaş sütunu silinmiş olsa da 17 sütun yaş hakkında **belirgin bilgi taşıyor**. En güçlü vekiller: **kirada oturmak** (gençliğe işaret), **aynı işte 7 yıl ve üzeri çalışmak**, **ücretsiz konut**, **yönetici meslek** ve **bakmakla yükümlü kişi sayısı** (yaşlılığa işaret). Yani yaşı silmek, modelin yaşa göre ayrım yapmasını tek başına engellemez.""")

md("""## 34 · Yaş gruplarına göre red ve hata oranları (K48, K50)
Kazanan modelin (lojistik regresyon · ağırlık 5:1 · eşik 0,5) eğitimdeki **OOF** kararları yaş gruplarına ayrılır. Yaş modele girmedi; burada yalnızca **sonradan** gruplamak için kullanılır.
- **red oranı:** gruptaki başvuruların yüzde kaçı reddedildi.
- **iyilerin reddedilme oranı (YP):** gerçekten **iyi** olanların yüzde kaçı haksız yere reddedildi.
- **kötülerin kaçırılma oranı (YN):** gerçekten **kötü** olanların yüzde kaçı kredi aldı.""")
code("""YAS_GRUP = pd.cut(yas_tr, [18, 25, 35, 50, 100], labels=["19–25", "26–35", "36–50", "51+"])
p_kaz = oof[(kazanan["model"], kazanan["ağırlık"])]
red_kaz = p_kaz >= kazanan["eşik"]

def grup_tablosu(red, grup, y):
    d = pd.DataFrame({"grup": grup.values, "y": np.asarray(y), "red": np.asarray(red)})
    return d.groupby("grup", observed=True).apply(include_groups=False, func=lambda g: pd.Series({
        "kişi": len(g),
        "gerçek kötü oranı": g["y"].mean(),
        "red oranı": g["red"].mean(),
        "iyilerin reddedilme oranı (YP)": (g["red"] & (g["y"] == 0)).sum() / max((g["y"] == 0).sum(), 1),
        "kötülerin kaçırılma oranı (YN)": (~g["red"] & (g["y"] == 1)).sum() / max((g["y"] == 1).sum(), 1)}))

yas_tablo = grup_tablosu(red_kaz, YAS_GRUP, y_train01)
yas_tablo.round(2)""")
code("""fig, ax = plt.subplots(figsize=(7, 3.8))
xx = np.arange(len(yas_tablo))
ax.bar(xx - 0.2, yas_tablo["red oranı"], 0.4, label="red oranı", color="tab:gray")
ax.bar(xx + 0.2, yas_tablo["iyilerin reddedilme oranı (YP)"], 0.4, label="iyilerin reddedilme oranı", color="tab:red")
for i, (a, b) in enumerate(zip(yas_tablo["red oranı"], yas_tablo["iyilerin reddedilme oranı (YP)"])):
    ax.text(i - 0.2, a + 0.01, f"%{100*a:.0f}", ha="center", fontsize=9)
    ax.text(i + 0.2, b + 0.01, f"%{100*b:.0f}", ha="center", fontsize=9)
ax.set_xticks(xx, [f"{g} yaş" for g in yas_tablo.index])
ax.set_ylim(0, 0.9); ax.set_ylabel("oran"); ax.legend(loc="upper right")
ax.set_title("Kazanan model — yaş gruplarına göre red (eğitim, OOF)")
plt.tight_layout()
plt.savefig(os.path.join(GORSEL_KLASORU, "yas_red_oranlari.png"), dpi=150)
plt.show()""")
md("""**Sonuç:** Yaş modelde olmadığı hâlde **gençler belirgin biçimde daha çok reddediliyor**: 19–25 yaş grubunda red oranı **%75**, 36 yaş üstünde **%54**. Bunun bir kısmı gerçek farktan gelir (gençlerde gerçek kötü oranı %41, genel %30). Ama **gerçekten iyi olan gençlerin %65'i** reddediliyor; bu oran 36–50 yaşta **%43**, 51 yaş üstünde **%40**. Yani **haksız red yükü gençlerde daha ağır**. Kötülerin kaçırılma oranı ise gruplar arasında yakın (%9–15).""")

md("""## 35 · Yaş modele eklenseydi ne olurdu?
K21'de yaşı modelden çıkarırken "maliyet biraz artabilir" riski not edilmişti. Burada aynı model (C = 0,1, ağırlık 5:1, eşik 0,5) **yaş eklenerek** aynı 5 katmanla yeniden değerlendirilir. Yaş, süre ve tutar gibi log + ölçekleme hattına girer (K18). Bu yalnızca bir karşılaştırmadır; kazanan model **değişmez** (test kullanıldı).""")
code("""X_yasli = X_train.assign(yas=yas_tr)
yasli_hat = ColumnTransformer([
    ("log_sayisal", Pipeline([("log", FunctionTransformer(np.log, feature_names_out="one-to-one")),
                              ("olcek", StandardScaler())]), LOG_SAYISAL + ["yas"]),
    ("sayisal", StandardScaler(), SAYISAL),
    ("kategorik", OneHotEncoder(min_frequency=20, handle_unknown="infrequent_if_exist", sparse_output=False), KATEGORIK)],
    verbose_feature_names_out=False)
yasli_model = Pipeline([("on_isleme", yasli_hat),
                        ("model", clone(MODELLER[kazanan["model"]].named_steps["model"]))])
yasli_model.set_params(model__class_weight=AGIRLIKLAR[kazanan["ağırlık"]])
p_yasli = cross_val_predict(yasli_model, X_yasli, y_train01, cv=CV, method="predict_proba")[:, 1]

karsi = pd.DataFrame([
    {"model": "kazanan (yaş yok)", **olcutler(y_train01, p_kaz, kazanan["eşik"]), "ROC AUC": roc_auc_score(y_train01, p_kaz)},
    {"model": "aynı model + yaş", **olcutler(y_train01, p_yasli, kazanan["eşik"]), "ROC AUC": roc_auc_score(y_train01, p_yasli)}])
display(karsi[["model", "toplam maliyet", "başvuru başına", "duyarlılık (kötü)", "seçicilik", "ROC AUC"]].round(3))

red_karsi = pd.DataFrame({"yaş yok": yas_tablo["red oranı"],
                          "yaş dahil": grup_tablosu(p_yasli >= kazanan["eşik"], YAS_GRUP, y_train01)["red oranı"]})
red_karsi.round(2).T.rename_axis("red oranı")""")
md("""**Sonuç:** Yaşı eklemek maliyeti **düşürmedi** (394 → 406; fark, katmanlar arası oynamanın içinde) ve ROC AUC'yi değiştirmedi (0,774 → 0,772). Gençlerin red oranı da hemen hemen aynı kaldı (%75 → %77); yalnızca 51 yaş üstünde red oranı düştü (%54 → %48). Yani:
1. Yaşı çıkarmanın **maliyet bedeli yok**.
2. Ama yaşı çıkarmak gençlere karşı farkı **ortadan kaldırmadı**: model yaş bilgisini vekillerden (Bölüm 33) zaten alıyor.""")

md("""## 36 · Cinsiyet ve yabancı işçi neden incelenmedi? (K51)
- **Cinsiyet:** Verinin UCI sayfasına göre (South German Credit, 2019) cinsiyet `medeni_durum_cinsiyet` sütunundan **güvenilir biçimde çıkarılamaz**: bekâr erkekler ile bekâr olmayan kadınlar aynı kodla kaydedilmiştir (Adım 8). Bu yüzden türetilen `cinsiyet` sütununa göre hesaplanacak red oranları **yanlış gruplara** dayanırdı. Bu veriyle cinsiyete göre ayrımcılık incelemesi yapan çalışmaların sonuçları da bu nedenle şüphelidir.
- **Yabancı işçi:** "Yabancı işçi değil" grubu eğitimde yalnızca **31 kişidir** (aşağıda). Bu kadar küçük grupta red oranı birkaç kişiyle değişir; güvenilir bir karşılaştırma yapılamaz.""")
code("""print("Eğitimde yabancı işçi:", hassas_train["yabanci_isci"].value_counts().to_dict())""")

md("""## 37 · Reddedilen kişiye ne denir? (K52, katalog sorusu 3)
Red gerekçesi, kararı **gerçekten veren** modelden (kazanan lojistik regresyon, tüm eğitim verisiyle eğitilmiş hâli — Bölüm 20'deki `son_model`) üretilir.
- Lojistik regresyonda her sütunun riske katkısı = **katsayı × (kişinin değeri − ortalama başvurunun değeri)** (ölçeklenmiş sütunlarda).
- Kişinin **kendi sahip olduğu** özelliklerden riski en çok artıran **3 tanesi** cümleye yazılır.
- Örnek olarak **eğitim kümesinden** üç reddedilen başvuru seçilir (en yüksek risk, ortanca, eşiğe en yakın). Test kümesine dokunulmaz.""")
code("""SUTUN_TR = {"hesap_durumu": "Çek hesabı durumu", "sure_ay": "Kredi süresi (ay)", "kredi_gecmisi": "Kredi geçmişi",
            "amac": "Kredi amacı", "kredi_tutari": "Kredi tutarı (DM)", "birikim": "Birikim",
            "istihdam_suresi": "Mevcut işteki süre", "taksit_orani": "Taksitin gelire oranı (1–4)",
            "diger_borclular": "Diğer borçlu / kefil", "ikamet_suresi": "Mevcut adreste oturma süresi (1–4)",
            "mulk": "Mülk", "diger_taksitler": "Başka yerdeki taksitler", "konut": "Konut",
            "kredi_sayisi": "Bu bankadaki kredi sayısı", "meslek": "Meslek",
            "bakmakla_yukumlu": "Bakmakla yükümlü kişi sayısı", "telefon": "Telefon"}
SAYISAL_HEPSI = LOG_SAYISAL + SAYISAL

hat, lr = son_model.named_steps["on_isleme"], son_model.named_steps["model"]
Z = pd.DataFrame(hat.transform(X_train), columns=hat.get_feature_names_out(), index=X_train.index)
katki = (Z - Z.mean()) * lr.coef_[0]                     # her sütunun riske katkısı (ortalama başvuruya göre)

def gerekce_metni(ad, kisi):
    if ad in SAYISAL_HEPSI:
        return f"{SUTUN_TR[ad]}: {X_train.loc[kisi, ad]} (başvuruların ortanca değeri: {X_train[ad].median():g})"
    sutun = next(s for s in KATEGORIK if ad.startswith(s + "_"))
    return f"{SUTUN_TR[sutun]}: {X_train.loc[kisi, sutun]}"

def red_cumlesi(kisi, k=3):
    kendi = [a for a in katki.columns if a in SAYISAL_HEPSI or Z.loc[kisi, a] == 1]   # kişinin kendi özellikleri
    en = katki.loc[kisi, kendi].sort_values(ascending=False).head(k)
    satirlar = ["Sayın başvuru sahibi, kredi başvurunuz olumlu sonuçlanmadı. Kararı en çok etkileyen bilgiler:"]
    satirlar += [f"   {i}) {gerekce_metni(a, kisi)}" for i, a in enumerate(en.index, 1) if en[a] > 0]
    satirlar.append("   Bu bilgilerden biri yanlışsa veya durumunuz değiştiyse kararın bir çalışan tarafından yeniden incelenmesini isteyebilirsiniz.")
    return satirlar

p_son = pd.Series(son_model.predict_proba(X_train)[:, 1], index=X_train.index)
reddedilen = p_son[p_son >= kazanan["eşik"]].sort_values()
ornekler = [reddedilen.index[-1], reddedilen.index[len(reddedilen) // 2], reddedilen.index[0]]
for kisi in ornekler:
    print(f"— Başvuru {kisi} · p(kötü) = {reddedilen[kisi]:.2f} · gerçek sınıf: {'kötü' if y_train01[kisi] else 'iyi'}")
    for s in red_cumlesi(kisi):
        print(s)
    print()""")
md("""**Cevap: Evet, model bu cümleyi üretebilir.** Lojistik regresyon her kararın nedenini sütun katkılarıyla verir; cümle bu katkılardan otomatik üretildi.

**Sınırları (dürüst not):**
- Gerekçe bir **ilişkidir**, neden-sonuç değildir: "bu özelliğe sahip başvuranlar geçmişte daha çok geri ödemedi" demektir.
- Adım 8'de veride kodlama hataları bulundu (özellikle kredi geçmişi): gerekçede yazan bir bilgi **yanlış kaydedilmiş** olabilir. Bu yüzden cümle, kişinin bilgiyi düzeltip yeniden inceleme isteyebileceğini söyler.
- Üçüncü örnek **gerçekte iyi** bir başvuru: eşiğe çok yakın (p ≈ 0,50) olduğu için reddedildi. Maliyet matrisi (5:1) yüzünden sınırdaki başvurular reddedilir.""")

md("""## 38 · Etik değerlendirme: bu model kimi mağdur edebilir?
**1. Gençler, kirada oturanlar, işe yeni başlayanlar.** Yaş modelde yok, ama model yaşı vekillerden öğreniyor (vekil testi ROC AUC ≈ 0,76). Sonuç: iyi gençlerin **%65'i** reddediliyor, 36 yaş üstündeki iyilerin **%40–43'ü**. Yaşı tekrar modele koymak bunu düzeltmiyor (Bölüm 35). Bu defterde bir adalet düzeltmesi (ör. gruba göre eşik) uygulanmadı; bu fark modelin bilinen bir zayıflığıdır.

**2. Genel olarak iyi başvuranlar.** Maliyet matrisi (kötüye kredi = 5, iyiyi reddetmek = 1) bankanın zararını ölçer. Model bu yüzden **iyi başvuranların yaklaşık yarısını** reddediyor (eğitim OOF seçicilik 0,52; testte 0,49). Kredi; konut, eğitim ve sağlığa erişimi etkiler: bankanın "1 birim" saydığı hatanın kişi için bedeli çok daha büyük olabilir.

**3. Veri, geçmiş kararları yansıtıyor.** Veride yalnızca **kredi almış** kişiler var (reddedilenlerin ne yapacağı bilinmiyor) ve kötü krediler örnekleme **bilerek fazla** alınmış (UCI 2019). Ders notundaki uyarı (Hafta 7): eğitim verisi geçmişteki insan kararlarından geliyorsa, model o kararların önyargısını da öğrenir. Adım 2'deki ters sonuç ("kritik hesap" grubunda kötü oranı daha düşük) bu seçilimin bir izidir.

**4. Veri eski ve başka bir ülkeden.** 1973–1975 Almanya'sı; bugünkü başvuranlar için geçerli olduğu bilinmiyor.

**Modelin gerçek hayatta kullanılması için gerekenler (bu analizin sonucu):**
- Her red kararı bir çalışan tarafından incelenmeli; model yalnızca öneri vermeli.
- Reddedilen kişiye gerekçe cümlesi (Bölüm 37) verilmeli ve **itiraz / düzeltme hakkı** tanınmalı.
- Red oranları ve iyilerin reddedilme oranları yaş gruplarına göre düzenli izlenmeli.
- 18 yaş altına kredi verilmez (yasal uygunluk kuralı, K21); bu kural modelin dışında uygulanır.""")

md("""---
**Sonraki adım (Adım 10):** Rapor, sunum ve teslim.""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "BSM429_e1_Adim3_ve_sonrasi.ipynb")
print("written", len(C), "cells")
