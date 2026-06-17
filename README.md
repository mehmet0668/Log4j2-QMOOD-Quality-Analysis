<<<<<<< HEAD
# QMOOD Tabanlı Yazılım Kalitesi Analizi — Apache Log4j2

Apache Log4j2'nin **11 kararlı sürümü** (2.0 → 2.24.0), QMOOD (*Quality Model for
Object-Oriented Design*) modeliyle tasarım kalitesi açısından analiz edilir; elde
edilen metrik verisi ikinci aşamada farklı **Büyük Dil Modellerine (LLM)** sunularak
modellerin kalite değerlendirme yetenekleri karşılaştırılır.

> **Ders:** Yazılım Mimarileri ve Tasarım Yöntemleri
> **İnceleme nesnesi:** [apache/logging-log4j2](https://github.com/apache/logging-log4j2)
> **Model:** QMOOD (Bansiya & Davis, 2002)

---

## Teslim Çıktıları

| Çıktı | Konum |
|-------|-------|
| Teknik rapor (Word) | `docs/QMOOD_Log4j2_Teknik_Rapor.docx` |
| Sunum (PowerPoint) | `docs/QMOOD_Log4j2_Sunum.pptx` |
| Analiz kodları | `src/` |
| Kullanılan promptlar | `prompts/llm_prompts.md` |
| Grafikler / görselleştirmeler | `figures/` |
| Sayısal sonuçlar | `results/` |
| Kaynak rapor (Markdown) | `docs/QMOOD_Log4j2_Analiz_Raporu.md` |

---

## Hızlı Başlangıç

```bash
# 1) Bağımlılıklar
pip install -r requirements.txt

# 2) QMOOD skorlarını hesapla (örnek veriyle)
python3 src/qmood_analysis.py

# 3) Grafikleri üret
python3 src/visualize.py
```

Çıktılar `results/` (CSV) ve `figures/` (PNG) altına yazılır.

---

## Gerçek Ölçümle Çalıştırma

Depodaki `data/system_metrics_example.csv` **örnek/illüstratif** veridir. Gerçek
analiz için CK Tool ile kendi ölçümlerinizi üretin:

```bash
# Sürümleri checkout et
bash src/01_prepare_versions.sh

# CK Tool ile sınıf-seviyesi metrik çıkar (ck.jar gerekir)
bash src/02_extract_metrics.sh
```

Ardından `metrics/*_class.csv` dosyalarını sistem-seviyesine toplayıp
`data/system_metrics.csv` üretin (sütunlar: `version,DSC,NOM,CIS,DCC,ANA,NOP,DAM,
CAM,MOA,MFA,NOH,LCOM`) ve `src/qmood_analysis.py` içindeki `DATA` yolunu bu dosyaya
yönlendirin. Kodun geri kalanı değişmeden çalışır.

---

## Yöntem Özeti

1. **Klon & checkout** — 11 sürüm ayrı klasörlere çıkarılır.
2. **Metrik çıkarımı** — CK Tool / Designite ile sınıf-seviyesi OO metrikleri.
3. **Toplama** — Pandas ile sistem-seviyesine indirgeme (ortalama).
4. **Normalizasyon** — Her metrik baseline sürüme (2.0) bölünür → 1.0.
5. **QMOOD skorları** — 6 kalite niteliği ağırlıklı formüllerle hesaplanır.
6. **Görselleştirme + LLM** — trend grafikleri ve LLM rubrik değerlendirmesi.

### QMOOD Kalite Niteliği Formülleri (Bansiya & Davis, 2002)

| Nitelik | Formül |
|---------|--------|
| Reusability | −0.25·DCC + 0.25·CAM + 0.50·CIS + 0.50·DSC |
| Flexibility | 0.25·DAM − 0.25·DCC + 0.50·MOA + 0.50·NOP |
| Understandability | −0.33·(ANA − DAM + DCC − CAM + NOP + NOM + DSC) |
| Functionality | 0.12·CAM + 0.22·NOP + 0.22·CIS + 0.22·DSC + 0.22·NOH |
| Extendibility | 0.50·ANA − 0.50·DCC + 0.50·MFA + 0.50·NOP |
| Effectiveness | 0.20·(ANA + DAM + MOA + MFA + NOP) |

---

## Temel Bulgular (örnek veri)

- **Functionality** ve **Reusability** sürekli yükselir — sistem büyüdükçe (DSC↑).
- **Understandability** 1.00 → 0.57'ye düşer — mimari bozulmanın en güçlü göstergesi.
- **Log4Shell penceresi** (2.14.1 → 2.15.0 → 2.17.0): önce kısa süreli bozulma, sonra
  sadeleştirmeyle kısmi toparlanma.

![QMOOD trendleri](figures/qmood_trends.png)

---

## Proje Yapısı

```
qmood-log4j2-analysis/
├── data/        # sistem-seviyesi metrik girdisi (örnek)
├── src/         # analiz kodu + sürüm/metrik hazırlama scriptleri
├── results/     # hesaplanan QMOOD skorları (CSV)
├── figures/     # üretilen grafikler (PNG)
├── prompts/     # LLM değerlendirme promptları
├── docs/        # teknik rapor (docx), sunum (pptx), kaynak rapor (md)
└── requirements.txt
```

---

## Kaynaklar

- Bansiya, J., & Davis, C. G. (2002). *A Hierarchical Model for Object-Oriented Design Quality Assessment.* IEEE TSE, 28(1).
- Chidamber, S. R., & Kemerer, C. F. (1994). *A Metrics Suite for Object Oriented Design.* IEEE TSE, 20(6).
- Aniche, M. (2015). *CK: Java code metrics calculator.* https://github.com/mauricioaniche/ck
- Apache Logging Services. *Apache Log4j 2.* https://github.com/apache/logging-log4j2
=======
# QMOOD Tabanlı Yazılım Kalite Analizi ve LLM Değerlendirmesi: Apache Log4j 2

Bu proje, **Yazılım Mimarileri ve Tasarım Yöntemleri** dersi dönem projesi kapsamında, ampirik kalite modellerinin ve Büyük Dil Modellerinin (LLM) yazılım evrimi analiz yeteneklerini ölçmek amacıyla geliştirilmiştir.

## 📌 Proje Özeti
Çalışmada, Java ekosisteminin en kritik bileşenlerinden biri olan **Apache Log4j 2** kütüphanesinin 10 farklı majör sürümü (`v2.0` - `v2.22`) incelenmiştir. CK Tool ile çıkarılan kaynak kod metrikleri, **QMOOD (Quality Model for Object-Oriented Design)** modeli formülleriyle işlenerek yazılımın mimari evrimi, teknik borç birikimi ve özellikle `v2.15` (Log4Shell) sürümündeki anomali kırılmaları analiz edilmiştir. Elde edilen veriler ChatGPT 4o, Claude 3.5 Sonnet ve Gemini 1.5 Pro modellerine yorumlatılarak eleştirel bir kıyaslama yapılmıştır.

## 📂 Klasör Yapısı
- `/data` : CK Tool'dan elde edilen ve QMOOD formülleriyle hesaplanan ham sürüm metrik matrisi (`.csv`).
- `/src` : Analiz ve veri işleme süreçlerini otomatize eden Python betiği (`.py`).
- `/reports` : Akademik standartlara uygun Teknik Rapor (PDF), QMOOD trend grafiği ve sunum dosyası (HTML).
- `/prompts` : LLM değerlendirmesinde kullanılan akademik prompt tasarımları.

## 🛠️ Kurulum ve Çalıştırma
Projeyi yerel bilgisayarınızda çalıştırmak ve analiz grafiğini tekrar üretmek için:

```bash
# Depoyu klonlayın
git clone [https://github.com/mehmet0668/Log4j2-QMOOD-Quality-Analysis.git](https://github.com/mehmet0668/Log4j2-QMOOD-Quality-Analysis.git)

# Proje dizinine gidin
cd Log4j2-QMOOD-Quality-Analysis

# Gerekli Python kütüphanelerini kurun
pip install pandas matplotlib numpy

# Analiz kodunu çalıştırın
python src/qmood_analiz_scripti.py
>>>>>>> 1d44c40066dcb90c00c40a2a6732603742f0fbd5
