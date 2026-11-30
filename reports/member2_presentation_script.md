# Sunum Videosu Konuşma Metni — Üye 2 (Alperen Keskin)

**Süre Hedefi:** ~2 dakika *(5 kişilik grup toplam ~10 dakika; her üye ~2 dakika)*  
**Gösterilecek Görseller:** `outputs/external_validation/ev_01_feature_shift.png`, `ev_03_metrics_A.png`, `ev_08_gap_heatmap.png`

---

## İngilizce Konuşma Metni (Videoda Okumak / Anlatmak İçin)

> **Slide 1 — Question and design (0:00 – 0:25)**  
> "Hi, I'm Alperen Keskin, and I led the external validation part. The question is simple: if we train our dementia classifier on one OASIS cohort, does it still work on a cohort it has never seen? In Experiment A, the required one, we train on OASIS-1 and test on the baseline visit of every OASIS-2 subject. In Experiment B we do the reverse. We use exactly Member 1's pipeline and core models, Logistic Regression and Decision Tree, plus a ZeroR baseline, and nothing is refitted on the test cohort."

> **Slide 2 — How different are the cohorts? (0:25 – 0:55)** *(show `ev_01_feature_shift.png`)*  
> "Before modelling, we measured the dataset shift. Prevalence is almost the same, 42.6 versus 43.3 percent, and a classifier trying to tell the two cohorts apart only reaches an AUC of 0.59. The real differences are age, because OASIS-1 includes 37 adults under 60 and OASIS-2 starts at 60, brain volume, the sex mix, and severity: 80 percent of OASIS-2 cases are very mild. We also had to fix one hidden problem: OASIS-1 codes education from 1 to 5, OASIS-2 in years, so we mapped years onto the same scale."

> **Slide 3 — Results (0:55 – 1:35)** *(show `ev_03_metrics_A.png`, then `ev_08_gap_heatmap.png`)*  
> "In Experiment A both models transported well. Logistic Regression went from an internal AUC of 0.906 to 0.877 on OASIS-2, about 3 points, and its sensitivity and specificity held. The Decision Tree behaved the same. In Experiment B, training on the smaller OASIS-2 set, the models raised more false alarms on OASIS-1: specificity fell by 10 to 12 points. Many of those false alarms were younger or lower-education healthy people that the OASIS-2 model had never seen. With test sets of only 30 to 47 people, none of these gaps is statistically significant, and we report bootstrap confidence intervals for every one."

> **Slide 4 — Takeaway (1:35 – 2:00)**  
> "So the shift between the cohorts is small, the core models generalise in the required direction, and Logistic Regression is the more stable model across cohorts. The main limits are the small samples, the approximate education mapping, and the fact that this is a research study, not a diagnostic tool. Thank you."

---

## Türkçe Notlar (Anlatırken Hatırlaman Gerekenler)

- **Neden önemli?** Internal test, modelin eğitildiği popülasyondan gelen veriyle ölçer. External validation, farklı bir popülasyonda da çalışıp çalışmadığını gösterir.
- **"Refit yok" ne demek?** Medyan, ölçekleme ve model katsayıları sadece kaynak veri setinin train kısmından öğrenildi. Hedef veri setinde sadece `predict_proba` çağrıldı; notebook bunu `assert` ile kontrol ediyor.
- **Neden ZeroR?** Hep çoğunluk sınıfını tahmin ediyor. Accuracy'si iki yönde de 1 puandan az değişti; yani farkları prevalans açıklamıyor.
- **Eğitim kodlaması:** OASIS-1 `Educ` 1–5 kodu, OASIS-2 `EDUC` yıl. 12 yıldan az → 1, 12 → 2, 13–15 → 3, 16 → 4, 16'dan fazla → 5.
- **Furkan'ın sonuçlarıyla tutarlılık:** OASIS-1 internal sonuçlarımız `outputs/core_results.csv` ile 12 metrikte birebir aynı.
- **Sorulursa:** Deney B'de Decision Tree'nin 9,1 puanlık AUC düşüşünün büyük kısmı küçük internal test setinden geliyor. CV ortalamasına göre düşüş yaklaşık 2 puan.
