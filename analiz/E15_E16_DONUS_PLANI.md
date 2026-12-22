# E15–E16 — Dönüş ayıklamasının iki ek sınaması (önceden kayıtlı plan)

- **Tarih:** 19 Aralık 2026. Bu dosya analiz kodu yazılmadan ve çalıştırılmadan önce git'e işlendi.
- **Durum:** Sonradan eklenen (post hoc) analizler.
- **Gerekçe:**
  - Dönüş sayısının beklenen sayıya yakın olması ve birkaç kişinin grafikle incelenmesi, bulunan pencerelerin gerçekten dönüş olduğunu kanıtlamaz.
  - ICC'nin 0,52'den 0,77'ye çıkması da dönüş tespitinin doğruluğunu göstermez.
  - Bu iki analiz bu iki iddiayı ayrı ayrı sınar.
- **Sonucun yönü varsayılmaz.**
- **Olumsuz sonuçta kurallar (şimdiden):**
  - Algoritma savunulmaz.
  - `CV_cop` ikincil ve keşifsel ölçü olarak sunulur.
  - ICC artışı doğrulanmış bir dönüş tespit başarısı gibi yazılmaz.

Ortak ayarlar:
- Tohum 4011.
- Katılımcı düzeyinde bootstrap, 2000 tekrar (aksi yazmadıkça).
- ICC = ICC(2,1): iki yönlü rastgele, mutlak uyum, tek ölçüm. `e1_guvenilirlik.py` ile aynı fonksiyon.
- Algoritma ayarları değiştirilmez: tepe eşiği 1,25 ve e2b v2'nin diğer bütün ayarları.

---

## E15 — GaitPDB: rastgele pencere kontrolü

**Soru:** Dönüş pencereleri çıkarılınca görülen güvenilirlik artışı, aynı sayıda ve aynı genişlikte rastgele yerleştirilmiş pencereleri çıkarmaktan daha büyük mü?

**Veri:**
- 164 katılımcı.
- Sol tek destek aralıkları `adim_olaylari.pkl` dosyasından (başlangıç zamanı, süre).
- Algoritma pencereleri `e2_donus_v2.pkl` dosyasından (`pencereler`: başlangıç, bitiş, tepe).

**Rastgele pencere üretimi (her katılımcı, her tekrar):**
1. Katılımcının algoritma penceresi sayısı K ve genişlikleri w₁…w_K aynen alınır.
2. Kayıt aralığı tanımlanır: T0 ilk tek destek aralığının başlangıcı, T1 son aralığın bitişidir.
3. Her pencerenin başlangıcı [T0, T1 − w_j] aralığında tekdüze rastgele seçilir.
4. Pencereler birbiriyle örtüşmez. Örtüşme olursa o katılımcının bütün pencereleri yeniden çekilir (en çok 1000 deneme). Yine olmazsa örtüşmeye izin verilir ve bu sayı raporlanır.
5. Rastgele pencereler gerçek dönüşlere denk gelebilir. Bu bilerek kabul edilir: karşılaştırma "hedefsiz, eşit miktarda silme"dir.
6. Silme kuralı algoritmayla aynıdır (`donus_disi`): pencereyle örtüşen her aralık atılır.

**Ölçü:** Her tekrarda kalan aralıklarla tek/çift sıralı CV'ler hesaplanır, ardından 164 kişi üzerinden ICC(2,1). Bu ölçü makaledeki 0,77 ile aynıdır.

**Tekrar sayısı:** R = 2000. Tek üreteç kullanılır (`numpy.random.default_rng(4011)`), sıra katılımcı sırasına göredir.

**Birincil sonuç:**
- ICC_alg'ın (algoritma) rastgele ICC dağılımındaki yeri:
  - yüzdelik sıra,
  - tek yönlü deneysel p = (1 + #{ICC_rand ≥ ICC_alg}) / (R + 1).
- Rastgele dağılımın medyanı ve %2,5–%97,5 aralığı.
- ΔICC = ICC_alg − medyan(ICC_rand).
- Ayrıca silme yapılmadığındaki ICC_tüm (0,52) aynı tabloda verilir.

**Belirsizlik:**
- Katılımcı bootstrap'ı (B = 1000, tohum 4012).
- Her yeniden örneklemde ICC_alg ve 2000 rastgele tekrarın hepsinin ICC'si yeniden hesaplanır. Kişi başı tek/çift CV'ler önceden hesaplanır, örneklem değişince yalnız ICC yeniden hesaplanır.
- Raporlananlar:
  - ΔICC için %95 GA,
  - ICC_alg'ın yüzdelik sırası için %95 GA.

**İkincil (önceden belirlenmiş):**
- S1. Aynı analiz, ilk yarı / ikinci yarı ICC'si ile.
- S2. Aralık sayısı eşleştirmeli duyarlılık:
  - Her algoritma penceresinin sildiği aralık sayısı kadar ardışık aralıktan oluşan blok, rastgele bir konumdan silinir.
  - Bloklar örtüşmez.
- S3. Aykırı değer kırpma karşılaştırıcısı:
  - Her kişide algoritmanın sildiği kadar aralık silinir.
  - Silinecekler, tek destek süresinin dayanıklı z'si (15 adımlık kayan medyan / MAD, algoritmayla aynı) en büyük olanlardır.
  - Bu, "algoritma yalnız aykırı aralık kırpması mı yapıyor?" sorusuna bağlam verir.
- S4. Silinen aralık sayısı (algoritma ile rastgele) ve medyan CV düşüşü betimsel olarak raporlanır.

**Yorum kuralları (sonuçtan bağımsız):**
- ICC_alg > rastgele dağılımın %97,5'lik değeri ise:
  - Güvenilirlik artışı pencerelerin **yerine** özgüdür; eşit miktarda hedefsiz silmeyle açıklanamaz.
  - **Ancak** bu, pencerelerin dönüş olduğunu kanıtlamaz. Algoritma süre/zaman sinyallerindeki aykırılıkları hedefler ve ICC de aynı sürelerden hesaplanır. Bu nedenle olumlu bir sonuç bile yalnız "düzensiz adımları hedefliyor" der.
  - Dönüş kimliği E16'da (video) sınanır.
- ICC_alg rastgele dağılımın içinde ise:
  - Artış dönüş hedeflemesine bağlanamaz.
  - Makalede ICC artışı yalnız betimsel verilir; "dönüş adımları gürültünün başlıca kaynağıdır" ifadesi kaldırılır.
- ICC_alg < %2,5'lik değer ise: hedefleme rastgeleden kötüdür. Aynı yaptırım uygulanır, ayrıca bu açıkça yazılır.
- S3 (aykırı kırpma) ICC_alg'a eşit ya da daha yüksekse, makalede `CV_cop`'un etkisinin aykırı kırpmadan ayırt edilemediği yazılır.

---

## E16 — WearGait-PD: video referanslı CV karşılaştırması

**Soru:** Algoritmanın bulduğu dönüşler çıkarılınca elde edilen CV, video etiketli dönüşler çıkarılınca elde edilen CV ile ne kadar uyumlu?

İki soru **ayrı** tutulur:
- **(i) Sınıflama başarısı:** Aralık düzeyinde E13b zaten raporladı. Burada dönüş olayı düzeyinde kaçan ve fazla pencereler eklenir.
- **(ii) Ölçüm uyumu:** CV düzeyinde.

**Veri:**
- `WearGaitPD_veri/cikti/*.npz`; E13 ile aynı ön işleme, olay (Y0, 20 N) ve aralık tanımı.
- Birincil görev: SelfPace (dönüşler yürüme yolu dışında).
- İkincil görev: SelfPace_matTURN.

**Aralık kümeleri (her kayıt):**
- Temel küme: Standing dışı tek destek aralıkları (E13c `CV_ana` ile aynı).
- `CV_tüm`: temel kümenin tamamı.
- `CV_vid` (referans): video 'Turn' etiketinin **en az bir örneğiyle** örtüşen aralıklar atılır.
  - Kural, algoritmanın örtüşme kuralıyla aynıdır.
  - Duyarlılık analizi: aralığın %50'sinden fazlası 'Turn' ise atılır.
- `CV_alg`: algoritma penceresiyle (eşik 1,25) örtüşen aralıklar atılır (E13c `CV_kuvvet` ile aynı).
- En az 10 aralık kalmayan kişi o karşılaştırmadan çıkar. Sayısı raporlanır.

**Ölçüm uyumu (birincil: SelfPace, `CV_alg` ile `CV_vid`):**
- ICC(2,1) mutlak uyum, bootstrap %95 GA.
- Bland–Altman:
  - ortalama fark (yanlılık), %95 GA (bootstrap),
  - uyum sınırları (ort ± 1,96 SS),
  - fark ile ortalama arasındaki eğim (orantılı yanlılık; betimsel).
- Ortalama mutlak fark (OMF) ve %95 GA.
- Hata dağılımı:
  - medyan, çeyrekler, %5 / %95 yüzdelikleri,
  - farkı |1| ve |2| CV puanı içinde olan kişilerin oranı,
  - en büyük 5 hata (kişi kimliği ile).
- **Karşılaştırıcılar** (aynı ölçülerle):
  - `CV_tüm` ile `CV_vid` (hiç ayıklama yapmamak),
  - rastgele pencere `CV_rand` ile `CV_vid` (E15 ile aynı üretim kuralı, R = 500, tohum 4011; OMF ve ICC dağılımı).
- **Birincil karşılaştırma:**
  - ΔOMF = OMF(alg) − OMF(tüm), eşli bootstrap %95 GA.
  - Negatif olması, algoritmanın CV'yi referansa hiç ayıklamamaktan daha çok yaklaştırdığını gösterir.

**Kaçan ve fazla dönüşler:**
- Olay düzeyi:
  - Video dönüş bölümü = ardışık 'Turn' örnekleri.
  - Bölüm, herhangi bir algoritma penceresiyle örtüşüyorsa bulunmuş sayılır.
  - Kaçan bölüm = örtüşmeyen video bölümü.
  - Fazla pencere = hiçbir video bölümüyle örtüşmeyen algoritma penceresi.
  - Raporlananlar: toplam ve kayıt başı sayılar, olay düzeyi duyarlılık, fazla pencere oranı.
- Hatanın ayrıştırılması:
  - `CV_alg+vid`: algoritma ∪ video aralıkları atılır (kaçanlar düzeltilmiş).
  - `CV_alg∩vid`: yalnız her ikisinin işaretlediği aralıklar atılır (fazlalar düzeltilmiş).
  - Her birinin `CV_vid`'e OMF'si verilir. Hangisinin hatayı daha çok azalttığı betimsel raporlanır.
- Kişi düzeyinde betimsel ilişki: hata (`CV_alg` − `CV_vid`) ile kaçan bölüm sayısı ve fazla pencere sayısı (Spearman).

**İkincil (betimsel):**
- Aynı karşılaştırmalar SelfPace_matTURN ve %50 kuralıyla.
- `CV_alg` ve `CV_vid` ile hız (Hiz_tam) ve site ayarlı PD–kontrol farkı ile MDS-UPDRS III eğimi.
- Amaç anlamlılık değil, iki ölçünün aynı tahmini verip vermediğidir.

**Yorum kuralları (sonuçtan bağımsız):**
- **Kabul edilebilir CV uyumu**, şunların hepsi sağlanırsa:
  - ICC alt GA ≥ 0,75 (Koo ve Li 2016'ya göre "iyi"nin alt sınırı),
  - ΔOMF'nin GA'sı tümüyle sıfırın altında,
  - Bland–Altman yanlılığının GA'sı sıfırı içeriyor ya da |yanlılık| < 0,5 CV puanı.
- Biri sağlanmazsa:
  - Algoritmayla dönüş ayıklamasının CV düzeyinde video referansına göre doğrulanmadığı yazılır.
  - `CV_cop` makalede ikincil ve keşifsel ölçü olarak sunulur.
  - ICC artışı ve 4. öne çıkan madde bu bulguya göre yumuşatılır ya da kaldırılır.
- Her durumda:
  - Sınıflama başarısı (E13b, κ = 0,31) ile CV uyumu ayrı paragraflarda verilir.
  - Kısa koridor ve yürüme yolu dışındaki dönüşler nedeniyle sonucun 25–35 m koridorlara taşınmayabileceği belirtilir.

---

## Çıktılar
- **Kod:**
  - `e15_rastgele_pencere.py`,
  - `e16_video_cv.py` (E13 fonksiyonlarını `e13_analiz.py`'den aynen alır).
- **Tablolar:**
  - `tablo_e15_rastgele_pencere.csv`,
  - `tablo_e16_cv_uyumu.csv`,
  - `tablo_e16_kacan_fazla.csv`,
  - kişi düzeyi `e15_rastgele_icc.csv`, `e16_kisi_cv.csv`.
- **Metin çıktıları:**
  - `e15_cikti.txt`, `e16_cikti.txt`;
  - sonuçlar ve plandan sapmalar `DOGRULAMA_GUNLUGU.md`'ye yazılır.
