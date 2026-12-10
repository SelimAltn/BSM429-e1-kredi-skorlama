# BSM 429 Veri Madenciliği — Dönem Projesi
## e · Kredi Skorlama ve Risk — e1 · Maliyet Duyarlı Karar

**Grup:** Selim Altın (G231210558) · Bilal Alsayad (G221210552)
**Ders:** BSM 429 Veri Madenciliği, Sakarya Üniversitesi Bilgisayar Mühendisliği, Güz 2026

UCI Statlog German Credit verisiyle, veri belgesindeki **5:1 maliyet matrisine** (kötü müşteriye kredi = 5, iyi müşteriyi reddetmek = 1) göre kredi kararı. Sonuçlar doğrulukla değil **toplam maliyetle** raporlanır.

**Colab:** [BSM429_e1_Proje.ipynb'yi Colab'da aç](https://colab.research.google.com/github/SelimAltn/BSM429-e1-kredi-skorlama/blob/main/notebooks/BSM429_e1_Proje.ipynb)

## Teslim dosyaları
| Dosya | İçerik |
|---|---|
| `notebooks/BSM429_e1_Proje.ipynb` | **Teslim defteri** — Adım 1–9'un tüm kodu, baştan sona tek seferde çalışır (Bölüm A: Adım 1–2, Bölüm B: Adım 3–9) |
| `powerbi/BSM429_e1_OLAP.pbix` | Adım 4 — OLAP / pivot raporu (Power BI) |
| `rapor/BSM429_e1_Rapor.pdf` | Proje raporu (Word sürümü: `rapor/BSM429_e1_Rapor.docx`) |

## Klasörler
| Klasör | İçerik |
|---|---|
| `notebooks/` | Teslim defteri; birleştirilmeden önceki iki defter (`BSM429_e1_Adim1_2.ipynb`, `BSM429_e1_Adim3_ve_sonrasi.ipynb`) ve defterleri üreten betikler (`build_nb.py`, `build_nb_adim3.py`, `build_nb_birlesik.py`) |
| `veri/` | `german.data.csv` (özgün `german.data`'nın virgüllü kopyası) ve UCI'dan indirilen özgün dosyalar (`german.doc`: veri belgesi, §8 maliyet matrisi) |
| `alt_raporlar/` | Her aşamanın kararları, gerekçeleri ve sonuçları (raporun kaynağı) |
| `docs/01_kararlar.md` | Karar kaydı: her karar, gerekçesi ve tarihi (K1–K52) |
| `ekran_goruntuleri/` | Defterden ve Power BI'dan kaydedilen grafikler |
| `powerbi/` | Power BI raporu, veri dosyası ve onu üreten betik |
| `rapor/` | Rapor ve onu üreten betik (`build_rapor.py`) |

## Çalıştırma
- **Yerelde:** Python 3.12, scikit-learn 1.6.1, pandas 2.3.3, matplotlib, seaborn. `notebooks/` klasöründe defteri açıp tüm hücreleri çalıştırın.
- **Colab'da:** yukarıdaki bağlantı. Yerel veri dosyası bulunamazsa veri UCI'dan okunur.

## Sızıntı önlemi (özet)
1. Önce tabakalı %80 / %20 eğitim / test bölmesi (`random_state=42`).
2. Tüm kodlama ve ölçekleme `Pipeline` / `ColumnTransformer` içinde, yalnızca eğitim verisine uydurulur.
3. Hiperparametre ve eşik yalnızca eğitimde, aynı 5 katlı çapraz doğrulamayla (OOF) seçilir.
4. Test kümesi en sonda, yalnızca önceden seçilmiş kazanan için **bir kez** kullanılır.
