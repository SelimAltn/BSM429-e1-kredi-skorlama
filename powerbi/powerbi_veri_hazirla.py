"""Power BI için temiz veri dosyası üretir (karar K27–K30).
Çalıştırma (proje klasöründen):  python powerbi/powerbi_veri_hazirla.py
Çıktı: powerbi/powerbi_veri.csv  (UTF-8, Türkçe etiketler, 1000 satır)

Not: Bu dosya yalnızca betimleyici pivot analizi içindir (K30). Modele girdi değildir;
model için ön işleme ikinci defterdeki Pipeline içinde yapılır.
"""
from pathlib import Path
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
COLS = ["hesap_durumu", "sure_ay", "kredi_gecmisi", "amac", "kredi_tutari", "birikim",
        "istihdam_suresi", "taksit_orani", "medeni_durum_cinsiyet", "diger_borclular",
        "ikamet_suresi", "mulk", "yas", "diger_taksitler", "konut", "kredi_sayisi",
        "meslek", "bakmakla_yukumlu", "telefon", "yabanci_isci", "sinif"]

# Pivot boyutu olan sütunlarda etiketlerin başına sıra numarası eklendi:
# Power BI metni alfabetik sıralar; numara, doğal sırayı korur.
KOD = {
    "hesap_durumu": {"A11": "1) < 0 DM", "A12": "2) 0–200 DM", "A13": "3) >= 200 DM / maaş",
                     "A14": "4) hesap yok"},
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

df = pd.read_csv(KOK / "veri" / "german.data.csv", header=None, names=COLS)
for col, m in KOD.items():
    df[col] = df[col].map(m)
assert df.isna().sum().sum() == 0

df["sinif"] = df["sinif"].map({1: "iyi", 2: "kötü"})
df["kotu"] = (df["sinif"] == "kötü").astype(int)          # 1 = kötü, 0 = iyi (toplamı = kötü sayısı)
df["sure_grubu"] = pd.cut(df["sure_ay"], bins=[0, 12, 24, 36, 72],
                          labels=["1) <= 12 ay", "2) 13–24 ay", "3) 25–36 ay", "4) > 36 ay"]).astype(str)
df.insert(0, "basvuru_no", range(1, len(df) + 1))

cikti = KOK / "powerbi" / "powerbi_veri.csv"
df.to_csv(cikti, index=False, encoding="utf-8-sig")       # BOM: Power BI / Excel Türkçe harfleri doğru okur
print("Yazıldı:", cikti, df.shape)

# Kontrol tablosu: Power BI'daki matrisin aynısı (kötü oranı, %)
oran = df.pivot_table(index="hesap_durumu", columns="sure_grubu", values="kotu",
                      aggfunc="mean", margins=True, margins_name="Toplam")
sayi = pd.crosstab(df["hesap_durumu"], df["sure_grubu"], margins=True, margins_name="Toplam")
print("\nKötü oranı (%):\n", (oran * 100).round(1))
print("\nKişi sayısı:\n", sayi)
