# E13 — WearGait-PD ile referanslı doğrulama ve dış tekrar: önceden kayıtlı plan

Yazıldığı tarih: 19 Aralık 2026. Plan, WearGait-PD'de hiçbir CV, model ya da doğruluk ölçüsü hesaplanmadan önce yazıldı ve git ile zaman damgalandı. Planı yazmadan önce yalnız dosya yapısına bakıldı: sütun adları, bir kaydın etiket sayıları, klinik ve PKMAS tablolarının başlıkları.
Bu analizlerin hepsi ilk analiz planında yoktu ve makalede **sonradan eklenen analiz** olarak raporlanır.

## Veri
- WearGait-PD Sürüm 1 (kesitsel), Synapse syn52540892, CC BY 4.0 (Anderson ve ark., Sci Data 2026;13:440). 100 PD + 85 kontrol.
- Görevler: **SelfPace (SP)**, yani kendi hızında yürüme. Yaklaşık 26 ft'lik yolda 4 geçiş yapılıyor; dönüşler yürüme yolunun dışında. Ayrıca **SelfPace_matTURN (SPmT)**: yürüme yolu üzerinde 5 geçiş ve sol/sağ dönüşler.
- Sinyaller (100 Hz):
  - tabanlık `RTotalForce` / `LTotalForce` (N) ve `RCoP_X` / `LCoP_X`,
  - yürüme yolu `R Foot Contact` / `L Foot Contact` (0/1),
  - video etiketi `GeneralEvent` (Walk / Turn / Standing / …).
- Hız: PKMAS tablosunda katılımcının SelfPace `Velocity (cm./sec.)` değeri (m/s'ye çevrilir). Hızı olmayanlar hız ayarlı modellerden çıkar; sayısı raporlanır.
- Şiddet: MDS-UPDRS Bölüm III toplamı (madde 3-1 … 3-18 alt maddeleriyle). Bölüm I+II+III toplamı ikincil ölçüdür. Eksik madde varsa o toplam hesaplanmaz.
- Ham veri yalnız yerelde (`WearGaitPD_veri/`, git dışında) tutulur. Kayıtlardan yalnız gerekli sütunlar çıkarılır.

## Ortak ön işleme (GaitPDB ana yöntemiyle aynı)
- Kuvvette en çok 5 örneklik NaN boşlukları doğrusal doldurulur. Daha uzun NaN boşlukları sinyali parçalara böler. Ön işleme her parçaya ayrı uygulanır; bir NaN boşluğunu aşan aralık kullanılmaz.
- 20 N altı sıfırlanır; 15 Hz 4. derece Butterworth filtre (filtfilt) uygulanır. Olaylar 20 N eşikte bulunur; 0,10 s kalite kuralı uygulanır (`ortak.temas`).
- Sol tek destek = sağ TO → sonraki sağ HS. Süresi ≤ 0 ya da > 2 s olan aralıklar atılır.
- GaitPDB'deki "ilk 5 s'yi at" kuralı yerine, başlangıcı video etiketinde **Standing olmayan** aralıklar kullanılır (görev ayakta durarak başlıyor).

## E13a — Olay tespitinin yürüme yoluna göre doğruluğu (görev: SP ve SPmT)
- **Referans:** Yürüme yolu `R Foot Contact` 0→1 (HS) ve 1→0 (TO) geçişleri.
- **Hizalama:** Tabanlık–yürüme yolu gecikmesinin sabit ve rastgele bileşenleri var (veri makalesi). Her kayıtta sağ tabanlık temas dizisi (F > 20 N) ile yürüme yolu temas dizisi arasında ±1 s'de çapraz korelasyon yapılır. Bu gecikme yalnız adımları eşleştirmek için kullanılır.
- **Birincil doğruluk ölçüsü süre hatasıdır:** aynı adım için tabanlık tek destek süresi − yürüme yolu tek destek süresi. Süre farkı sabit gecikmeden etkilenmez. Yürüme yolu tek destek süresi, yürüme yolunda eksiksiz görülen sağ TO → sonraki sağ HS çiftlerinden alınır.
- **Raporlanacaklar (Y0–Y3 için ayrı ayrı):**
  - eşleşen aralık sayısı (±0,15 s içinde),
  - süre hatasının ortalaması (sapma), SD'si ve ortalama mutlak hatası,
  - Bland–Altman uyum sınırları,
  - HS ve TO zaman hatasının SD'si (gecikme düzeltmesinden sonra).
- **Yorum:** Süre hatasının SD'si en küçük yöntem, adımdan adıma değişkenliği en az ölçüm gürültüsüyle ölçen yöntemdir. Sapma tek başına CV'yi etkilemez; SD etkiler.
- Y0–Y3 tanımları E12'yle birebir aynıdır (`e12_olay_yontemleri.olaylar`).

## E13b — Dönüş tespitinin video etiketine göre doğrulanması (görev: SP ve SPmT)
- **Referans:** Bir tek destek aralığının süresinin yarısından fazlası `GeneralEvent == "Turn"` içindeyse aralık "dönüş"tür.
- **Test edilen yöntem:** GaitPDB'deki kuvvet ve COP tabanlı dönüş tespiti (`e2b_donus_tespiti_v2.donusler`, tepe eşiği 1,25). Yöntem değiştirilmez; yalnız şu uyarlamalar yapılır:
  - Duruş fazı lateral COP indeksi: her ayak için `CoP_X` duruş ortalaması; ayağın medyanı çıkarılır ve çeyrekler arası aralığa bölünür.
  - Koridor uzunluğu SP'de 26 ft = 7,92 m, SPmT'de 16 ft = 4,88 m.
  - Hız PKMAS'tan alınır; eksikse o grubun medyan hızı kullanılır.
- **Ölçüler:**
  - aralık düzeyinde duyarlılık, özgüllük, pozitif kestirim değeri, Cohen kappa;
  - kayıt başına bulunan ve videodaki dönüş sayısı (Spearman r, ortalama mutlak fark).
- **İkincil:** Tepe eşiği 1,0–2,25 için aynı ölçüler (GaitPDB'deki ayar aralığı).

## E13c — Dış tekrar (görev: SP)
- **Kişi başına CV ölçüleri:**
  - `CV_ana`: Y0 ile, dönüşler dahil, Standing dışı aralıklar.
  - `CV_video`: yalnız tamamı `Walk` içinde kalan aralıklar.
  - `CV_kuvvet`: E13b yöntemiyle dönüşleri ayıklanmış aralıklar.
- En az 10 geçerli aralık gerekir; daha azı olan kişiler dışarıda kalır ve sayısı raporlanır.
- **Modeller** (OLS, HC3, `use_t=True`; Site = NLS / HC / WPD-WHC; GaitPDB'deki kohort teriminin karşılığı):
  - M0 `CV ~ PD + C(Site)`
  - M1 `CV ~ PD + Hız + C(Site)` (birincil grup karşılaştırması)
  - M2 `CV ~ PD + Hız + Yaş + C(Site)`. Burada kontroller PD'den yaşlı olduğu için yaş ayarı önceden eklendi.
  - **Şiddet (birincil):** `CV ~ MDSUPDRS_III/10 + Hız + C(Site)`, yalnız PD. İkincil: + Yaş; Bölüm I+II+III toplamı.
- Bootstrap (kişi düzeyinde, 2000 tekrar, tohum 4011) M1 ve şiddet katsayısı için.
- **Tekrar ölçütü (önceden):**
  - Grup farkı için: M1 katsayısı pozitif ve %95 GA'sı 0'ı dışarıda bırakıyorsa "tekrarlandı"; pozitif ama GA 0'ı kapsıyorsa "yön tutarlı, kesinlik yetersiz"; negatifse "tekrarlanmadı".
  - Şiddet eğimi için aynı kural geçerli.
  - Ölçekler farklı (UPDRS toplamı ↔ MDS-UPDRS III; uzun koridor ↔ kısa görev), bu yüzden büyüklükler doğrudan karşılaştırılmaz; ayrıca standartlaştırılmış katsayılar (CV'nin SD'si başına) raporlanır.
- **Seçim yanlılığı tekrarı (ikincil):** PD'de hızı 1,0–1,3 m/s dışında kalanların yaşı ve MDS-UPDRS III değeri, içinde kalanlarla karşılaştırılır (Site ayarlı OLS).

## Doğrulamalar (önceden)
- Çıkarılan kayıt sayısı = indirilen SP/SPmT dosya sayısı; klinik tablodaki kimliklerle eşleşme oranı raporlanır.
- Yürüme yolu tek destek süresinin ortalaması fizyolojik aralıkta olmalı (0,3–0,5 s).
- Video "Turn" etiketli örneklerin oranı, SP'de 3 dönüşe uygun olmalı (kabaca %15–35).
- PKMAS hızının ortalaması kendi hızında yürüme için makul olmalı (0,8–1,4 m/s).
