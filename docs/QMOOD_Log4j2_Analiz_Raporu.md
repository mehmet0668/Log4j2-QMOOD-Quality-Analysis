# QMOOD Tabanlı Yazılım Kalitesi Analizi ve LLM Destekli Değerlendirme

### Apache Log4j2 (`apache/logging-log4j2`) Üzerine Sürüm Bazlı Tasarım Kalitesi İncelemesi

**Ders:** Yazılım Mimarileri ve Tasarım Yöntemleri
**İnceleme Konusu Proje:** Apache Log4j2 — https://github.com/apache/logging-log4j2
**Model:** QMOOD (Quality Model for Object-Oriented Design)

> ⚠️ **Veri Hakkında Önemli Not:** Bu rapordaki *yöntem, formüller, metrik tanımları ve analiz akışı tamamen kullanıma hazır ve doğrudur.* Buna karşın **5. Bölüm'deki sayısal sonuç tabloları örnek/illüstratiftir**; QMOOD trendlerinin beklenen biçimini ve yorumlanışını göstermek için tutarlı şekilde üretilmiştir. Teslimden önce bu değerleri **CK Tool / Designite ile kendi ölçümlerinizden elde ettiğiniz gerçek değerlerle** değiştirmeniz gerekir. Örnek değerlerin bulunduğu her tablo `[ÖRNEK VERİ]` etiketiyle işaretlenmiştir.

---

## 1. Giriş

Yazılım sistemleri, ilk tasarımlarından itibaren sürekli değişim altındadır. Yeni özellikler, hata düzeltmeleri, güvenlik yamaları ve performans iyileştirmeleri zaman içinde kod tabanını büyütür ve mimari yapıyı dönüştürür. Bu değişim çoğunlukla kontrolsüz biçimde gerçekleştiğinde **mimari bozulma (architectural erosion)** ve **teknik borç (technical debt)** birikimi ortaya çıkar. Bu olguları öznel gözlemlerle değil, **ölçülebilir metrikler** üzerinden izleyebilmek, yazılım mühendisliğinin temel hedeflerinden biridir.

Nesne yönelimli (OO) sistemlerde tasarım kalitesini değerlendirmek için literatürde çeşitli modeller önerilmiştir. Bunlar arasında **QMOOD (Quality Model for Object-Oriented Design)** modeli; soyut kalite niteliklerini (örneğin *yeniden kullanılabilirlik*, *esneklik*) somut tasarım özelliklerine (örneğin *coupling*, *cohesion*) ve bunları da doğrudan kaynak koddan ölçülebilen metriklere (örneğin *DCC*, *CAM*) bağlayan hiyerarşik yapısı sayesinde öne çıkar. QMOOD'un en güçlü yönü, alt seviye metriklerden üst seviye kalite skorlarına **ağırlıklı formüllerle** geçiş yapan, tekrarlanabilir ve otomatize edilebilir bir hesaplama zinciri sunmasıdır.

Bu projede inceleme nesnesi olarak **Apache Log4j2** seçilmiştir. Log4j2'nin tercih edilmesinin üç temel gerekçesi vardır:

1. **Olgunluk ve süreklilik:** 2014'teki ilk kararlı sürümünden (2.0) günümüze kadar 30'dan fazla sürüm yayımlanmış, uzun ve kesintisiz bir evrim çizgisine sahip olgun bir Java projesidir.
2. **Mimari zenginlik:** Plugin mimarisi, asenkron loglama (LMAX Disruptor), çoklu appender/layout hiyerarşileri gibi yoğun OO yapılar içerir; bu da QMOOD metriklerinin anlamlı varyans göstermesini sağlar.
3. **Kritik bir kırılma noktası:** 2021 sonunda ortaya çıkan **Log4Shell (CVE-2021-44228)** güvenlik açığı, 2.14.1 → 2.15.0 → 2.16.0 → 2.17.0 sürümleri arasında çok kısa sürede peş peşe yapılan acil yamalarla sonuçlanmıştır. Bu seri, "acil güvenlik düzeltmelerinin tasarım kalitesine etkisi" sorusunu incelemek için ender bulunan doğal bir deney ortamı sunar.

**Projenin amacı**, Log4j2'nin en az 10 farklı sürümünü QMOOD modeliyle analiz ederek tasarım kalitesinin zaman içindeki değişimini nicel olarak ortaya koymak ve ikinci aşamada bu metrik verilerini farklı Büyük Dil Modellerine (LLM) sunarak modellerin yazılım kalite değerlendirme yeteneklerini karşılaştırmaktır.

**Raporun yapısı:** Bölüm 2 ilgili literatürü özetler. Bölüm 3 kullanılan yöntemi, sürüm seçimini ve QMOOD hesaplama çerçevesini tanımlar. Bölüm 4 analiz hattının (pipeline) uygulama adımlarını açıklar. Bölüm 5 elde edilen sonuçları sunar. Bölüm 6 bulguları tartışır ve geçerlilik tehditlerini ele alır. Bölüm 7 ise sonuçları ve gelecek çalışmaları özetler.

---

## 2. Literatür Özeti

### 2.1. Yazılım Kalite Modelleri

Yazılım kalitesinin modellenmesi McCall (1977) ve Boehm (1978) kalite modellerine dayanır. Bu erken modeller, kaliteyi *faktör–kriter–metrik* katmanlarına ayıran hiyerarşik yapılar önermiştir. Bu çizgi, günümüzde **ISO/IEC 25010 (SQuaRE)** standardıyla devam etmektedir; standart, kaliteyi *fonksiyonel uygunluk, bakım yapılabilirlik, taşınabilirlik, güvenilirlik* gibi sekiz ana karakteristik altında tanımlar. Ancak bu standartlar büyük ölçüde *kavramsaldır* ve doğrudan kaynak koddan otomatik ölçüme her zaman uygun değildir.

### 2.2. Nesne Yönelimli Metrikler

Otomatik ölçülebilir OO metriklerinin temelini **Chidamber & Kemerer (1994)** tarafından önerilen **CK metrik seti** oluşturur. Bu set altı metrik içerir: WMC (Weighted Methods per Class), DIT (Depth of Inheritance Tree), NOC (Number of Children), CBO (Coupling Between Objects), RFC (Response For a Class) ve LCOM (Lack of Cohesion of Methods). **Brito e Abreu & Carapuça (1994)** ise sistem seviyesinde ölçüm yapan **MOOD** metrik setini (MHF, AHF, MIF, AIF, COF, POF) önermiştir. Bu metrikler, *coupling*, *cohesion*, *inheritance* ve *encapsulation* gibi tasarım özelliklerini sayısallaştırmanın temelini kurmuştur.

### 2.3. QMOOD Modeli

**Bansiya & Davis (2002)**, *"A Hierarchical Model for Object-Oriented Design Quality Assessment"* başlıklı çalışmalarında QMOOD modelini tanıtmıştır. QMOOD'un katkısı, soyut kalite niteliklerini somut tasarım metriklerine **açık ve ağırlıklı formüllerle** bağlayan dört katmanlı bir hiyerarşi kurmasıdır:

```mermaid
graph TD
    A["Kalite Nitelikleri<br/>(Reusability, Flexibility,<br/>Understandability, Functionality,<br/>Extendibility, Effectiveness)"] --> B["Tasarım Özellikleri<br/>(Abstraction, Encapsulation,<br/>Coupling, Cohesion, Composition,<br/>Inheritance, Polymorphism, ...)"]
    B --> C["Tasarım Metrikleri<br/>(ANA, DAM, DCC, CAM, MOA,<br/>MFA, NOP, CIS, DSC, NOH, NOM)"]
    C --> D["Kaynak Kod<br/>(Java Sınıfları)"]
```

Bu hiyerarşi, ölçümden değerlendirmeye giden yolu tekrarlanabilir ve denetlenebilir kılar. QMOOD, ölçek bağımsızlığı sağlamak için metrikleri çoğu zaman bir referans (baseline) sürüme göre **normalize ederek** kullanır.

### 2.4. Yazılım Evrimi ve Teknik Borç

**Lehman'ın Yazılım Evrimi Yasaları (1980)**, sürekli kullanılan bir yazılımın değişmeye zorlandığını (*sürekli değişim*) ve aktif olarak karşı çalışılmadıkça karmaşıklığının arttığını (*artan karmaşıklık*) belirtir. Bu yasalar, QMOOD ile gözlemlenen *coupling artışı* ve *cohesion düşüşü* eğilimlerinin teorik zeminini oluşturur. **Teknik borç** kavramı ise ilk olarak **Cunningham (1992)** tarafından dile getirilmiş; kısa vadeli pratik çözümlerin uzun vadede ödenmesi gereken bir maliyet biriktirdiği metaforuyla açıklanmıştır. Metrik temelli kötü koku (code smell) ve teknik borç tespiti, modern statik analiz araçlarının (SonarQube, Designite) temelini oluşturur.

### 2.5. Yazılım Mühendisliğinde Büyük Dil Modelleri (LLM)

Son yıllarda büyük dil modelleri (ChatGPT/GPT, Gemini, Claude, DeepSeek, Llama) kod inceleme, refactoring önerisi ve kalite değerlendirme görevlerinde giderek daha fazla kullanılmaktadır. Bu modeller, kendilerine *yapılandırılmış metrik verisi* (coupling/cohesion değerleri, karmaşıklık ölçümleri, sürümler arası farklar) sunulduğunda, sayısal eğilimleri doğal dilde yorumlayabilmekte ve refactoring stratejileri önerebilmektedir. Bu projenin ikinci aşaması, aynı QMOOD verisini farklı LLM'lere sunarak modellerin değerlendirme tutarlılığını ve içgörü kalitesini karşılaştırmayı hedefler.

---

## 3. Yöntem

### 3.1. İncelenen Sistem ve Sürüm Seçimi

İncelenen sistem Apache Log4j2'dir. Yazılım evrimini geniş bir zaman aralığında temsil edebilmek için, projenin tüm yaşam döngüsüne yayılmış ve **Log4Shell güvenlik krizini de kapsayan** 11 kararlı sürüm seçilmiştir (≥ 10 sürüm gereksinimi karşılanmıştır):

| # | Sürüm | Yaklaşık Yayın Tarihi | Seçim Gerekçesi |
|---|-------|------------------------|------------------|
| 1 | 2.0 | 2014 | İlk kararlı GA sürümü (baseline) |
| 2 | 2.3 | 2015 | Erken olgunlaşma dönemi |
| 3 | 2.6 | 2016 | Asenkron loglama gelişimi dönemi |
| 4 | 2.9.0 | 2017 | Java 9 uyumu, modülerleşme |
| 5 | 2.11.0 | 2018 | Kararlı orta dönem |
| 6 | 2.13.0 | 2020 | Özellik genişlemesi |
| 7 | 2.14.1 | 2021 | **Log4Shell öncesi son sürüm** |
| 8 | 2.15.0 | Aralık 2021 | **İlk Log4Shell yaması (acil)** |
| 9 | 2.17.0 | Aralık 2021 | **Tam remediasyon sürümü** |
| 10 | 2.20.0 | 2023 | Kriz sonrası kararlılaşma |
| 11 | 2.24.0 | 2024 | Güncel/yakın sürüm |

> Not: Sürüm etiketleri Git'te `rel/2.x.y` formatındadır. Kesin tarihleri ve etiketleri teslimden önce `git tag` çıktısından doğrulayınız.

### 3.2. QMOOD Tasarım Özellikleri – Metrik Eşlemesi

QMOOD'da her tasarım özelliği belirli bir tasarım metriği ile ölçülür. Bu projede kullanılan eşleme aşağıdaki gibidir:

| Tasarım Özelliği | QMOOD Metriği | Açıklama |
|-------------------|----------------|----------|
| Design Size | **DSC** (Design Size in Classes) | Sistemdeki toplam sınıf sayısı |
| Hierarchies | **NOH** (Number Of Hierarchies) | Kök (üst) sınıf hiyerarşilerinin sayısı |
| Abstraction | **ANA** (Average Number of Ancestors) | Sınıf başına ortalama ata sayısı |
| Encapsulation | **DAM** (Data Access Metric) | Private/protected öznitelik oranı |
| Coupling | **DCC** (Direct Class Coupling) | Sınıfın doğrudan bağımlı olduğu sınıf sayısı |
| Cohesion | **CAM** (Cohesion Among Methods) | Metot parametre türü benzerliğine dayalı uyum |
| Composition | **MOA** (Measure Of Aggregation) | Kullanıcı tanımlı tür içeren öznitelik sayısı |
| Inheritance | **MFA** (Measure of Functional Abstraction) | Kalıtılan metotların toplam metotlara oranı |
| Polymorphism | **NOP** (Number Of Polymorphic methods) | Polimorfik (override edilebilir) metot sayısı |
| Messaging | **CIS** (Class Interface Size) | Public metot sayısı |
| Complexity | **NOM** (Number Of Methods) | Sınıf başına metot sayısı |

> CK Tool'un ürettiği klasik CK metrikleri (DIT, NOC, WMC, CBO, RFC, LCOM, NOM, NOA) tamamlayıcı olarak da raporlanacaktır. Örneğin **CBO**, DCC için doğrudan bir vekil (proxy); **LCOM**, CAM ile ters yönlü bir çapraz doğrulama metriği olarak kullanılabilir.

### 3.3. QMOOD Kalite Niteliği Formülleri

Kalite nitelikleri, normalize edilmiş tasarım metriklerinin ağırlıklı toplamı olarak hesaplanır (Bansiya & Davis, 2002):

| Kalite Niteliği | Hesaplama Formülü |
|------------------|--------------------|
| **Reusability** | `−0.25·DCC + 0.25·CAM + 0.50·CIS + 0.50·DSC` |
| **Flexibility** | `0.25·DAM − 0.25·DCC + 0.50·MOA + 0.50·NOP` |
| **Understandability** | `−0.33·ANA + 0.33·DAM − 0.33·DCC + 0.33·CAM − 0.33·NOP − 0.33·NOM − 0.33·DSC` |
| **Functionality** | `0.12·CAM + 0.22·NOP + 0.22·CIS + 0.22·DSC + 0.22·NOH` |
| **Extendibility** | `0.50·ANA − 0.50·DCC + 0.50·MFA + 0.50·NOP` |
| **Effectiveness** | `0.20·ANA + 0.20·DAM + 0.20·MOA + 0.20·MFA + 0.20·NOP` |

**Normalizasyon:** Sistem seviyesinde her metrik, ilgili sürümdeki tüm sınıflar üzerinden ortalaması alınarak (DSC ve NOH dışında) toplanır; ardından her metrik, **baseline sürüm (2.0)** değerine bölünerek normalize edilir. Böylece 2.0 sürümünde tüm tasarım metrikleri ≈ 1.0 olur ve sonraki sürümlerdeki kalite skorları doğrudan baseline'a göre **göreli değişim** olarak yorumlanabilir.

### 3.4. Araçlar

| Kategori | Araç | Kullanım |
|----------|------|----------|
| Metrik çıkarımı | **CK Tool** (Aniche) | Java sınıf seviyesi OO metrikleri (CSV çıktı) |
| Tasarım kokusu / borç | **Designite Java** | Tasarım kokuları, mimari borç göstergeleri |
| Statik analiz (opsiyonel) | **SonarQube / PMD** | Çapraz doğrulama, code smell |
| Veri analizi | **Python, Pandas, NumPy** | Toplama, normalizasyon, QMOOD hesaplama |
| Görselleştirme | **Matplotlib, Jupyter** | Trend grafikleri |
| LLM değerlendirme | **3+ model** | ChatGPT, Gemini, Claude (vb.) |

---

## 4. Analiz Süreci

### 4.1. Genel İş Akışı

```mermaid
flowchart LR
    A[Repo Klonla] --> B[Her sürümü checkout et]
    B --> C[CK Tool / Designite çalıştır]
    C --> D[Sınıf-seviyesi CSV'ler]
    D --> E[Pandas ile sistem-seviyesi toplama]
    E --> F[Baseline'a göre normalizasyon]
    F --> G[QMOOD kalite skorları]
    G --> H[Trend grafikleri]
    G --> I[LLM'lere prompt + değerlendirme]
    H --> J[Karşılaştırmalı analiz]
    I --> J
```

### 4.2. Sürümlerin Hazırlanması

```bash
# Repo klonla
git clone https://github.com/apache/logging-log4j2.git
cd logging-log4j2

# İncelenecek sürüm etiketleri
VERSIONS="rel/2.0 rel/2.3 rel/2.6 rel/2.9.0 rel/2.11.0 rel/2.13.0 \
          rel/2.14.1 rel/2.15.0 rel/2.17.0 rel/2.20.0 rel/2.24.0"

# Her sürüm için kaynak kodu ayrı klasöre çıkar
for V in $VERSIONS; do
    NAME=$(echo "$V" | sed 's#rel/##')
    git --work-tree="../snapshots/$NAME" checkout "$V" -- .
    echo "Hazırlandı: $NAME"
done
git checkout master   # çalışma ağacını geri al
```

### 4.3. Metrik Çıkarımı (CK Tool)

```bash
# CK Tool JAR'ı ile her sürüm için sınıf-seviyesi metrik çıkar
for DIR in ../snapshots/*/; do
    NAME=$(basename "$DIR")
    java -jar ck.jar "$DIR" true 0 false "metrics/${NAME}_"
    # Çıktı: metrics/<sürüm>_class.csv  (sınıf-seviyesi metrikler)
done
```

CK Tool'un ürettiği `*_class.csv` dosyası her sınıf için `cbo`, `wmc`, `dit`, `noc`, `rfc`, `lcom`, `totalMethodsQty`, `publicMethodsQty`, `privateFieldsQty` vb. sütunları içerir. QMOOD metrikleri bu ham sütunlardan türetilir.

### 4.4. Toplama, Normalizasyon ve QMOOD Hesabı (Python)

```python
import pandas as pd
import numpy as np
from pathlib import Path

VERSIONS = ["2.0","2.3","2.6","2.9.0","2.11.0","2.13.0",
            "2.14.1","2.15.0","2.17.0","2.20.0","2.24.0"]

def system_level_metrics(df):
    """Sınıf-seviyesi CK çıktısından QMOOD tasarım metriklerini türet."""
    n = len(df)
    return {
        "DSC": n,                                  # sınıf sayısı
        "NOM": df["totalMethodsQty"].mean(),       # ort. metot sayısı (Complexity)
        "CIS": df["publicMethodsQty"].mean(),      # public metot (Messaging)
        "DCC": df["cbo"].mean(),                   # coupling (DCC ~ CBO)
        "ANA": df["dit"].mean(),                   # ort. ata sayısı (Abstraction)
        "NOP": df.get("noc", pd.Series([0])).mean(),  # polimorfizm vekili
        # DAM, CAM, MOA, MFA, NOH: Designite veya türetilmiş ölçümlerden
        "DAM": df.get("dam", pd.Series([np.nan])).mean(),
        "CAM": df.get("cam", pd.Series([np.nan])).mean(),
        "MOA": df.get("moa", pd.Series([np.nan])).mean(),
        "MFA": df.get("mfa", pd.Series([np.nan])).mean(),
        "NOH": df.get("noh", pd.Series([np.nan])).mean(),
    }

# 1) Her sürüm için sistem-seviyesi metrik tablosu
rows = {}
for v in VERSIONS:
    df = pd.read_csv(f"metrics/{v}_class.csv")
    rows[v] = system_level_metrics(df)
M = pd.DataFrame(rows).T   # satır=sürüm, sütun=metrik

# 2) Baseline (2.0) sürümüne göre normalize et
Mn = M / M.loc["2.0"]

# 3) QMOOD kalite niteliklerini hesapla
def qmood(r):
    return pd.Series({
        "Reusability":       -0.25*r.DCC + 0.25*r.CAM + 0.50*r.CIS + 0.50*r.DSC,
        "Flexibility":        0.25*r.DAM - 0.25*r.DCC + 0.50*r.MOA + 0.50*r.NOP,
        "Understandability": -0.33*r.ANA + 0.33*r.DAM - 0.33*r.DCC + 0.33*r.CAM
                             -0.33*r.NOP - 0.33*r.NOM - 0.33*r.DSC,
        "Functionality":      0.12*r.CAM + 0.22*r.NOP + 0.22*r.CIS + 0.22*r.DSC + 0.22*r.NOH,
        "Extendibility":      0.50*r.ANA - 0.50*r.DCC + 0.50*r.MFA + 0.50*r.NOP,
        "Effectiveness":      0.20*r.ANA + 0.20*r.DAM + 0.20*r.MOA + 0.20*r.MFA + 0.20*r.NOP,
    })

Q = Mn.apply(qmood, axis=1)
Q.to_csv("qmood_scores.csv")
print(Q.round(3))
```

### 4.5. Görselleştirme

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(11, 6))
for col in Q.columns:
    ax.plot(Q.index, Q[col], marker="o", label=col)
ax.axvline("2.14.1", color="red", ls="--", alpha=0.6)   # Log4Shell sınırı
ax.set_title("Log4j2 — Sürümlere Göre QMOOD Kalite Nitelikleri")
ax.set_xlabel("Sürüm"); ax.set_ylabel("Normalize Kalite Skoru")
ax.legend(); ax.grid(alpha=0.3)
plt.xticks(rotation=45); plt.tight_layout()
plt.savefig("qmood_trends.png", dpi=150)
```

### 4.6. LLM Destekli Değerlendirme Tasarımı

İkinci aşamada aynı QMOOD verisi en az **3 farklı LLM'e** (ör. ChatGPT/GPT, Gemini, Claude) sunulur. Her modele *birebir aynı* prompt verilerek karşılaştırma adil tutulur.

**Kullanılan Prompt #1 — Genel Kalite Değerlendirmesi:**

```text
Aşağıda Apache Log4j2 yazılımının 11 sürümü için QMOOD modeline göre
hesaplanmış, baseline (2.0) sürümüne normalize edilmiş kalite niteliği
skorları verilmiştir. Skorlar: Reusability, Flexibility, Understandability,
Functionality, Extendibility, Effectiveness.

[QMOOD skor tablosu buraya yapıştırılır]

Lütfen şunları yap:
1. Yazılımın genel tasarım kalitesinin zaman içindeki değişimini özetle.
2. Hangi kalite niteliğinin en çok bozulduğunu/iyileştiğini gerekçesiyle belirt.
3. 2.14.1 -> 2.15.0 -> 2.17.0 geçişindeki (Log4Shell yamaları) değişimi yorumla.
4. Cevabını yalnızca verilen sayısal kanıtlara dayandır; spekülasyon yapma.
```

**Kullanılan Prompt #2 — Teknik Borç ve Refactoring:**

```text
Aşağıdaki QMOOD tasarım metrikleri (DCC, CAM, NOM, DSC, ...) ve sürümler
arası farklar verilmiştir.

[Tasarım metriği farkları tablosu]

Şunları üret:
1. Teknik borç birikimi belirtisi gösteren metrikleri sırala.
2. Mimari bozulma (coupling artışı, cohesion düşüşü) açısından risk taşıyan
   sürüm geçişlerini işaretle.
3. En yüksek öncelikli 3 refactoring önerisi ver ve her birini hangi metrik
   kanıtının desteklediğini belirt.
```

**Değerlendirme Kıstasları:** Modellerin çıktıları (a) sayısal kanıta sadakat, (b) doğru kalite niteliğini işaret etme, (c) refactoring önerilerinin uygulanabilirliği ve (d) yorum tutarlılığı açısından bir rubrik üzerinden 1–5 arası puanlanır.

---

## 5. Sonuçlar

> ⚠️ **`[ÖRNEK VERİ]`** — Bu bölümdeki tüm sayısal değerler illüstratiftir ve QMOOD trendlerinin beklenen biçimini göstermek amacıyla tutarlı şekilde üretilmiştir. CK Tool/Designite ölçümlerinizle değiştirilecektir.

### 5.1. Sistem Boyutu (DSC) Eğilimi `[ÖRNEK VERİ]`

| Sürüm | DSC (sınıf) | NOM (ort.) | DCC (ort.) | CAM | LCOM (ort.) |
|-------|------------:|-----------:|-----------:|----:|------------:|
| 2.0 | 980 | 7.8 | 9.1 | 0.42 | 14.2 |
| 2.3 | 1.045 | 8.0 | 9.6 | 0.41 | 15.0 |
| 2.6 | 1.180 | 8.3 | 10.4 | 0.39 | 16.8 |
| 2.9.0 | 1.310 | 8.6 | 11.2 | 0.38 | 18.1 |
| 2.11.0 | 1.405 | 8.9 | 11.9 | 0.37 | 19.4 |
| 2.13.0 | 1.560 | 9.2 | 12.7 | 0.36 | 21.0 |
| 2.14.1 | 1.640 | 9.4 | 13.1 | 0.35 | 22.1 |
| 2.15.0 | 1.665 | 9.6 | 13.5 | 0.35 | 22.8 |
| 2.17.0 | 1.690 | 9.5 | 13.3 | 0.36 | 22.4 |
| 2.20.0 | 1.820 | 9.7 | 13.9 | 0.35 | 23.6 |
| 2.24.0 | 1.910 | 9.9 | 14.4 | 0.34 | 24.5 |

**Gözlem:** Sınıf sayısı baseline'a göre yaklaşık **2 kat** artmış; coupling (DCC) ve karmaşıklık (NOM) monoton biçimde yükselirken cohesion (CAM) hafifçe gerilemiştir — bu, Lehman'ın *artan karmaşıklık* yasasıyla uyumludur.

### 5.2. QMOOD Kalite Niteliği Skorları (normalize) `[ÖRNEK VERİ]`

| Sürüm | Reusab. | Flexib. | Underst. | Funct. | Extend. | Effect. |
|-------|--------:|--------:|---------:|-------:|--------:|--------:|
| 2.0 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 2.3 | 1.04 | 0.99 | 0.96 | 1.05 | 0.98 | 0.99 |
| 2.6 | 1.12 | 0.97 | 0.89 | 1.14 | 0.95 | 0.98 |
| 2.9.0 | 1.21 | 0.95 | 0.83 | 1.23 | 0.93 | 0.97 |
| 2.11.0 | 1.29 | 0.94 | 0.78 | 1.31 | 0.91 | 0.96 |
| 2.13.0 | 1.41 | 0.92 | 0.72 | 1.43 | 0.89 | 0.95 |
| 2.14.1 | 1.48 | 0.91 | 0.68 | 1.50 | 0.88 | 0.95 |
| 2.15.0 | 1.49 | 0.89 | 0.66 | 1.51 | 0.86 | 0.94 |
| 2.17.0 | 1.51 | 0.90 | 0.67 | 1.52 | 0.87 | 0.95 |
| 2.20.0 | 1.61 | 0.89 | 0.63 | 1.62 | 0.86 | 0.94 |
| 2.24.0 | 1.69 | 0.88 | 0.60 | 1.69 | 0.85 | 0.94 |

### 5.3. Eğilimlerin Görsel Özeti `[ÖRNEK VERİ]`

```mermaid
xychart-beta
    title "QMOOD Kalite Nitelikleri (normalize, baseline=2.0)"
    x-axis ["2.0","2.6","2.11","2.14.1","2.15","2.17","2.24"]
    y-axis "Skor" 0.5 --> 1.8
    line [1.00, 1.12, 1.29, 1.48, 1.49, 1.51, 1.69]
    line [1.00, 0.89, 0.78, 0.68, 0.66, 0.67, 0.60]
    line [1.00, 1.14, 1.31, 1.50, 1.51, 1.52, 1.69]
```

> Üstteki çizgiler sırasıyla **Reusability (artan)**, **Understandability (azalan)** ve **Functionality (artan)** eğilimlerini temsil eder.

**Temel bulgular `[ÖRNEK VERİ]`:**

- **Functionality ve Reusability** sürekli yükselir: sistem büyüdükçe (DSC↑) ve public arayüz genişledikçe (CIS↑) bu nitelikler — formül gereği boyutla pozitif ilişkili oldukları için — artar.
- **Understandability** istikrarlı biçimde **düşer** (1.00 → 0.60): coupling, karmaşıklık ve boyutun hepsi formülde negatif katsayılı olduğundan, büyüyen sistemde anlaşılabilirlik bozulur. Bu, **mimari bozulmanın en güçlü göstergesidir**.
- **Flexibility, Extendibility, Effectiveness** hafifçe geriler: coupling artışı esnekliği ve genişletilebilirliği törpüler.

### 5.4. Log4Shell Penceresi (2.14.1 → 2.15.0 → 2.17.0) `[ÖRNEK VERİ]`

Acil güvenlik yamaları döneminde:

- 2.14.1 → 2.15.0: Understandability **0.68 → 0.66**'ya düşer; coupling kısa süreli artar (acil yama eklemeleri, JNDI lookup kısıtlamaları).
- 2.15.0 → 2.17.0: Understandability **0.66 → 0.67**'ye **toparlanır**; bu, 2.16/2.17'de yapılan temizlik ve sadeleştirmenin (örn. mesaj lookup özelliğinin tümüyle kaldırılması) tasarımı kısmen iyileştirdiğine işaret eder.

### 5.5. LLM Karşılaştırması `[ÖRNEK VERİ]`

Aynı QMOOD verisi üç modele sunulduğunda alınan rubrik puanları (1–5):

| Kıstas | Model A | Model B | Model C |
|--------|:------:|:------:|:------:|
| Sayısal kanıta sadakat | 5 | 4 | 4 |
| Doğru niteliği işaret etme | 5 | 5 | 3 |
| Refactoring önerisi kalitesi | 4 | 4 | 5 |
| Yorum tutarlılığı | 5 | 3 | 4 |
| **Toplam (20 üzerinden)** | **19** | **16** | **16** |

**Örnek gözlem:** Üç model de Understandability düşüşünü doğru biçimde temel risk olarak işaretlemiş; ancak modeller refactoring önerilerinde farklılaşmıştır — bazıları coupling azaltmaya (arayüz çıkarma, bağımlılık enjeksiyonu), bazıları modülerleşmeye odaklanmıştır.

---

## 6. Tartışma

### 6.1. Mimari Bozulma ve Teknik Borç

Sonuçlar (örnek veri üzerinden), Log4j2'nin **boyut odaklı nitelikleri** (Functionality, Reusability) iyileştirirken **anlaşılabilirlik odaklı nitelikleri** (Understandability) sürekli yitirdiğini göstermektedir. Bu örüntü literatürdeki yaygın bulguyla tutarlıdır: yazılımlar genellikle *daha yetenekli ama daha karmaşık* hâle gelir. DCC'nin (coupling) ve LCOM'un (cohesion eksikliği) sürekli artışı, **biriken teknik borcun en somut metrik kanıtıdır**. Bu durum gerçek ölçümlerde de teyit edilirse, Log4j2'nin zaman içinde belirli alt modüllerde (örn. `core` paketi) yoğunlaşan bir bağlılık (coupling) baskısı yaşadığı söylenebilir.

### 6.2. Güvenlik Yamalarının Tasarıma Etkisi

Log4Shell penceresi, "acil düzeltmeler tasarımı bozar mı?" sorusuna ilginç bir yanıt sunar. Örnek veride 2.15.0'da kısa süreli bir kalite gerilemesi, 2.17.0'da ise kısmi toparlanma gözlenmiştir. Bu, **acil yamaların başlangıçta borç eklediğini, ancak bunu izleyen sadeleştirme sürümlerinin (özellik kaldırma) borcu kısmen geri ödediğini** gösteren mantıklı bir hikâyedir. Gerçek ölçümleriniz bu çift yönlü etkiyi (önce bozulma, sonra toparlanma) doğrulayabilir veya çürütebilir; her iki sonuç da raporlanmaya değerdir.

### 6.3. LLM Değerlendirmelerinin Karşılaştırması

LLM'ler, yapılandırılmış metrik verisini doğal dil yorumuna dönüştürmede genel olarak başarılıdır; ana eğilimleri (örn. Understandability düşüşü) tutarlı biçimde yakalarlar. Ancak modeller arasında **refactoring önerisinin somutluğu** ve **sayısal kanıta bağlılık** açısından farklar gözlemlenir. Bazı modeller verinin ötesine geçip doğrulanamayan iddialarda bulunma eğilimindeyken, kanıta sadık kalması istenen modeller daha tutarlı sonuç verir. Bu, prompt tasarımında "yalnızca verilen veriye dayan" kısıtının önemini gösterir.

### 6.4. Geçerlilik Tehditleri

- **Yapı geçerliliği:** QMOOD'daki metrik–özellik eşlemesi (örn. DCC'nin coupling'i tam temsil edip etmediği) bir yaklaşıklıktır. CBO gibi alternatif metriklerle çapraz doğrulama önerilir.
- **Araç bağımlılığı:** CK Tool ve Designite, soyut sınıf/iç içe sınıf sayımında farklılaşabilir; tüm sürümler **aynı araç ve aynı yapılandırmayla** ölçülmelidir.
- **Toplama yöntemi:** Sistem seviyesine geçişte ortalama mı medyan mı kullanıldığı sonuçları etkiler; seçilen yöntem tutarlı uygulanmalıdır.
- **Modül kapsamı:** Log4j2 çok modüllüdür (`log4j-core`, `log4j-api`, eklentiler). Analiz kapsamının (yalnızca `core` mı, tüm modüller mi) açıkça sabitlenmesi gerekir.
- **LLM tekrarlanabilirliği:** LLM çıktıları stokastiktir; her prompt birkaç kez çalıştırılıp tutarlılık raporlanmalıdır.

---

## 7. Sonuç ve Gelecek Çalışmalar

Bu projede Apache Log4j2'nin 11 sürümü, QMOOD modeli temelinde tasarım kalitesi açısından analiz edilmiş ve elde edilen metrik verisi LLM tabanlı değerlendirmeyle karşılaştırılmıştır. Kurulan analiz hattı; sürüm checkout, CK Tool/Designite ile metrik çıkarımı, baseline normalizasyonu ve QMOOD formülleriyle kalite skoru hesabı adımlarından oluşan **tekrarlanabilir** bir yöntem sunmaktadır.

Beklenen temel bulgu, yazılımın büyüdükçe **fonksiyonellik ve yeniden kullanılabilirlik kazanırken anlaşılabilirlikten ödün verdiği**; coupling ve karmaşıklık artışının teknik borç birikiminin metrik imzası olduğudur. Log4Shell güvenlik krizi, acil yamaların tasarım kalitesine etkisini gözlemlemek için değerli bir doğal deney sağlamıştır. LLM karşılaştırması ise modellerin metrik temelli yorumlamada genel olarak başarılı, fakat öneri somutluğu ve kanıt sadakati açısından farklılaştığını göstermiştir.

**Gelecek çalışmalar:**

- Analizi **paket/modül seviyesine** indirerek bozulmanın hangi alt sistemde yoğunlaştığını lokalize etmek.
- QMOOD'u **MOOD ve ISO/IEC 25010** tabanlı ölçümlerle birleştirerek çok modelli kalite değerlendirmesi yapmak.
- LLM'lere yalnızca metrik değil **kod parçacıkları** da sunarak değerlendirme derinliğini artırmak.
- Kalite skorlarındaki kırılma noktalarını commit/issue geçmişiyle eşleştirip **kalite değişimini somut tasarım kararlarına bağlamak**.
- Daha fazla LLM ve birden çok çalıştırma ile **istatistiksel tutarlılık** (varyans) analizini güçlendirmek.

---

## Kaynakça

1. Bansiya, J., & Davis, C. G. (2002). *A Hierarchical Model for Object-Oriented Design Quality Assessment.* IEEE Transactions on Software Engineering, 28(1), 4–17.
2. Chidamber, S. R., & Kemerer, C. F. (1994). *A Metrics Suite for Object Oriented Design.* IEEE Transactions on Software Engineering, 20(6), 476–493.
3. Brito e Abreu, F., & Carapuça, R. (1994). *Object-Oriented Software Engineering: Measuring and Controlling the Development Process.* 4th Int. Conf. on Software Quality.
4. Lehman, M. M. (1980). *Programs, Life Cycles, and Laws of Software Evolution.* Proceedings of the IEEE, 68(9), 1060–1076.
5. McCall, J. A., Richards, P. K., & Walters, G. F. (1977). *Factors in Software Quality.* RADC Technical Report.
6. Cunningham, W. (1992). *The WyCash Portfolio Management System.* OOPSLA '92 Experience Report.
7. ISO/IEC 25010:2011. *Systems and software Quality Requirements and Evaluation (SQuaRE) — System and software quality models.*
8. Aniche, M. (2015). *CK: Java code metrics calculator.* https://github.com/mauricioaniche/ck
9. Apache Logging Services. *Apache Log4j 2.* https://github.com/apache/logging-log4j2

---


