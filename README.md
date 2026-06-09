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