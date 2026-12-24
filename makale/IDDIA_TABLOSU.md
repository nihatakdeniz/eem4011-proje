# Hafta 1 — B) Katkı cümlesi ve iddia tablosu

**Hedef dergi:** Gait & Posture

Bütün sayılar `10_Analiz_Genisletilmis/` klasöründeki çalıştırılmış kod çıktılarından alındı. Kanıtsız sıfat ("novel", "robust", "first") ve tıbbi iddia ("diagnoses", "predicts disease") kullanılmadı.

## Katkı cümlesi (tek cümle)

**Türkçe:** Açık erişimli bir kuvvet algılayıcılı yürüme veri setinde (164 kişi) tek destek süresi değişkenliğinin, yürüme hızı ve kohort ayarlandıktan sonra da Parkinson hastalık şiddetiyle ilişkili olduğunu ve yayımlanmış bir hız eşleştirme aralığının (1,0–1,3 m/s) daha yaşlı ve (yaş ve kohort ayarlı) UPDRS'i daha yüksek hastaları dışarıda bıraktığını gösteriyoruz.

**English:** In an open force-sensor gait dataset (164 participants), we show that single-support time variability remains associated with Parkinson's disease severity after adjusting for walking speed and cohort, and that a published speed-matching window (1.0–1.3 m/s) excludes older patients and those with higher adjusted UPDRS scores.

## İddia tablosu

| # | İddia | Kanıt (kendi çıktımız) | Şekil / tablo | Durum |
|---|---|---|---|---|
| 1 | Parkinson hastalarında tek destek süresi CV'si, yürüme hızı ve kohort ayarlandıktan sonra da UPDRS ile pozitif ilişkilidir. | UPDRS'teki 10 puan başına +0,98 yüzde puan [0,35; 1,62], p = 0,003, n = 90. Kohort tahminleri: Ga 0,53, Ju 1,85, Si 1,04. DerSimonian-Laird birleşik tahmin 0,90 [0,30; 1,50], I² = %0. Dönüşleri ayıklanmış ölçüde 0,69 (p = 0,027). | Şekil: CV–UPDRS (`sekil6_cv_updrs.png`), şiddet tablosu (`tablo_siddet_modelleri.csv`) | ✅ Kanıtlı. ⚠️ Kesinlik olay eşiğine bağlı: güven aralığı 11 eşiğin 5'inde sıfırı dışarıda bırakıyor. Bu sınırlılık olarak yazılacak; eşikten bağımsız olay tespiti 3. haftanın deney planına alınacak. |
| 2 | 1,0–1,3 m/s hız eşleştirmesi, daha yaşlı ve yaşa göre ayarlandığında daha ağır hastaları dışarıda bırakır. | 92 hastanın 38'i aralık dışında. Yaş 70,3'e karşı 63,2 yıl (p = 0,0002). Yaş ve kohort ayarlı UPDRS +6,0 [0,8; 11,2] (p = 0,023). CV_ana +1,77 (p = 0,020). | Şekil: seçim yanlılığı (`sekil5_secim_yanliligi.png`) | ✅ Kanıtlı |
| 3 | Bütün örneklemde hız ayarı hasta–kontrol farkını küçültür ama ortadan kaldırmaz. (Yeniden üretim ve genişletme; yeni bir bulgu değil.) | CV_ana 1,98 [1,08; 2,89] → 1,28 [0,29; 2,27], p = 0,011. Farkın %35'i hız üzerinden açıklanıyor. Hız ayarlı fark 11 eşiğin 11'inde sıfırdan büyük (1,24–1,90). | Tablo: model karşılaştırması (`tablo_tum_orneklem_modeller.csv`), şekil: eşik duyarlılığı (`sekil8_esik_duyarliligi.png`) | ✅ Kanıtlı. Metinde Frenkel-Toledo 2005 ve Patoz 2023'e atıfla "yeniden üretim" olarak sunulacak. |
| 4 | Koridor dönüşlerini kuvvet sinyalinden ayıklamak, değişkenlik ölçüsünün güvenilirliğini artırır. | ICC(2,1) 0,52 [0,35; 0,65] → 0,77 [0,62; 0,86]. Dönüş sayısı beklenenle uyumlu (Spearman r = 0,75; kişilerin %92'si ±1 dönüş içinde). | Şekil: dönüş tespiti doğrulaması (`sekil7_donus_tespiti.png`) | ⚠️ Keşifsel (22 Aralık): güvenilirlik artıyor, ama dönüş tespitinin doğruluğu gösterilmedi. Eski not: altın standarda karşı değil. "Video ya da elle işaretlemeye karşı doğrulandı" **yazılmayacak**; "fiziksel ölçütlerle doğrulandı" yazılacak. Elle işaretleme 3. hafta planına alınabilir. |

## Kanıtı olmayan ya da çıkarılan iddialar

- "İlk kez gösterilmiştir" → **Silindi.** Yerine şu yazılacak: "a systematic search of six databases (1344 records) did not identify a study that…".
- "Tek destek süresi değişkenliği bir şiddet biyobelirtecidir" → **Silindi.** Çalışma kesitsel; tanı ya da izlem iddiası yapılmayacak.
- "Eşleştirme yöntemi yanlıştır" → **Yumuşatıldı.** Yerine şu yazılacak: "speed-matched results generalise to a younger, milder subgroup".

## Güncelleme — 22 Aralık 2026 (E13–E17 sonrası)
- **İddia 1:** GaitPDB'de geçerli, ama zayıf ve grup düzeyinde. WearGait-PD yalnız **kısmi destek** veriyor: en etkili 3 hasta çıkınca eğim 0,51 [−0,20; 1,23]. "Replicated / reproduced" yazılmaz.
- **İddia 2:** "Selection bias" yerine "under-represented / excluded" yazılır; tahminlerin yanlı olduğu gösterilmedi.
- **İddia 3:** "Hız üzerinden açıklanan" yerine "hız ayarıyla %35 / %56 küçüldü" yazılır (betimsel). Fark yalnız sağ ayakta belirsiz (0,88 [−0,21; 1,98]).
- **İddia 4:** Dönüş ayıklama video referansına göre doğrulanmadı (E16); ölçü keşifsel.
