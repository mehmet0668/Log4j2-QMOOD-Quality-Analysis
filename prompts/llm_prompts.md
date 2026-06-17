# Kullanılan LLM Promptları

Bu dosya, projenin ikinci aşamasında (LLM destekli değerlendirme) kullanılan
promptları içerir. Karşılaştırmanın adil olması için **her modele birebir aynı
prompt** verilmiştir. Her prompt en az 3 farklı modelde (ör. ChatGPT/GPT,
Gemini, Claude) çalıştırılmış; stokastik çıktı nedeniyle her biri birkaç kez
tekrarlanıp tutarlılık not edilmiştir.

---

## Prompt #1 — Genel Kalite Değerlendirmesi

```text
Aşağıda Apache Log4j2 yazılımının 11 sürümü için QMOOD modeline göre
hesaplanmış, baseline (2.0) sürümüne normalize edilmiş kalite niteliği
skorları verilmiştir. Skorlar: Reusability, Flexibility, Understandability,
Functionality, Extendibility, Effectiveness.

[results/qmood_scores.csv içeriği buraya yapıştırılır]

Lütfen şunları yap:
1. Yazılımın genel tasarım kalitesinin zaman içindeki değişimini özetle.
2. Hangi kalite niteliğinin en çok bozulduğunu/iyileştiğini gerekçesiyle belirt.
3. 2.14.1 -> 2.15.0 -> 2.17.0 geçişindeki (Log4Shell yamaları) değişimi yorumla.
4. Cevabını yalnızca verilen sayısal kanıtlara dayandır; spekülasyon yapma.
```

---

## Prompt #2 — Teknik Borç ve Refactoring

```text
Aşağıdaki QMOOD tasarım metrikleri (DCC, CAM, NOM, DSC, ...) ve sürümler
arası farklar verilmiştir.

[results/metrics_normalized.csv içeriği veya sürümler-arası fark tablosu]

Şunları üret:
1. Teknik borç birikimi belirtisi gösteren metrikleri sırala.
2. Mimari bozulma (coupling artışı, cohesion düşüşü) açısından risk taşıyan
   sürüm geçişlerini işaretle.
3. En yüksek öncelikli 3 refactoring önerisi ver ve her birini hangi metrik
   kanıtının desteklediğini belirt.
```

---

## Prompt #3 — Çapraz Doğrulama (opsiyonel)

```text
Aşağıdaki QMOOD kalite skorlarını ve tasarım metriklerini inceledin.
Şimdi kendi yorumunu eleştirel olarak gözden geçir:

[önceki model cevabı + qmood_scores.csv]

1. Hangi iddiaların doğrudan veriyle desteklenmiyor? İşaretle.
2. Understandability düşüşünü açıklayan en az 2 alternatif hipotez sun
   (örn. ölçüm aracı yanlılığı, modül kapsamı).
3. Yorumunu yalnızca veriyle desteklenen kısımlarla sınırla.
```

---

## Değerlendirme Rubriği (1–5)

| Kıstas | Açıklama |
|--------|----------|
| Sayısal kanıta sadakat | Yorumlar verilen skorlarla tutarlı mı? Veri ötesi iddia var mı? |
| Doğru niteliği işaret etme | En kritik nitelik (Understandability) doğru tanımlandı mı? |
| Refactoring önerisi kalitesi | Öneriler uygulanabilir ve metrik-kanıtlı mı? |
| Yorum tutarlılığı | Tekrarlı çalıştırmalarda cevap tutarlı mı? |

**Toplam:** 20 üzerinden. Her model için ortalama ≥3 çalıştırma alınır.
