# Doğrulama günlüğü — genişletilmiş analiz

Her adımda ne çalıştırıldı, nasıl doğrulandı, ne değişti. Kod: bu klasördeki `hucreN_*.py`; çıktılar: `hucreN_cikti*.txt`.
Ortam: yerel Python 3.12 (pandas 3.1.0, statsmodels 0.15.0, scipy, matplotlib). Hücre 1–2 ayrıca Colab Pro'da çalıştırılıp aynı sonuç alındı; kullanıcı 23 Ekim'de sonraki adımların yerelde yapılmasını onayladı.

## Hücre 1 — veri kontrolü (23 Ekim 2026)
- Sonuç: hız dolu 92 PD + 73 kontrol; Patoz aralığında (1,0–1,3 m/s) 54 PD + 42 kontrol; dışarıda 38 PD + 31 kontrol.
- Doğrulama: Önceden saf Python ile yapılan sayımla ve Colab çıktısıyla birebir aynı. 54 PD, Patoz 2023'ün sayısıyla aynı.
- Bulgu: `Juc010` demografide var, veri tabanında JuCo10 adına hiçbir kayıt yok (S3 listesi kontrol edildi). → Analiz örneklemi 92 PD + 72 kontrol = 164.

## Hücre 2 — ön işleme ve olay kontrolü (GaPt04)
- Eski yöntem 94 aralık CV %15,85; Patoz ön işlemesi 89 aralık CV %11,55.
- Doğrulama: Şekil 3'te olaylar sinyal üzerinde gözle kontrol edildi; Colab çıktısı yerelle aynı.

## Hücre 3 — 164 kişinin CV'si
### İlk çalıştırma (`hucre3_cikti_ilk_calistirma.txt`)
- Doğrulama 1: Eski yöntemle Ga alt grubu 13 Ekim Colab sonucunu birebir verdi (PD %23,071, kontrol %15,535) → kod eski analizle tutarlı.
- Doğrulama 2: Kişi bazlı uç değer taraması iki sorun buldu:
  - **JuPt25** (ort. tek destek 0,23 s, CV %64): Salınımda ayak sürtmesi 20 N eşiğini anlık geçip sahte basış/kalkış üretiyor (`kontrol_grafikleri/JuPt25.png`).
  - **SiCo15** (dönüş ayıklamalı CV %0,013): 10 ms çözünürlükte aralıkların yarıdan fazlası aynı → MAD = 0 → kural verinin %48'ini atıyor.
### Düzeltme (grup karşılaştırması yapılmadan, tüm kişilere aynı)
- Kalite kuralı: 0,10 s'den kısa yer teması / havada kalma gürültü sayılır.
- Dönüş ayıklamada ölçekli MAD alt sınırı 0,01 s.
- Kuralsız ana yöntem de `CV_kuralsiz` sütununda tutuluyor (duyarlılık analizi için).
### İkinci çalıştırma (`hucre3_cikti.txt`, tablo `kisi_cv_tum.csv`)
- Kural 48 kişide CV'yi 0,5 puandan fazla değiştirdi (her iki grupta).
- Doğrulama 3: Kuralın etkisi 3 kişide grafikle kontrol edildi (`kontrol_grafikleri/*_kural.png`):
  - GaPt24, SiCo04: eşiği anlık geçen küçük tepeler artık olay sayılmıyor (en kısa aralık 0,01 s → 0,12 / 0,23 s).
  - GaPt25: CV arttı (8,62 → 12,31) çünkü yanlışlıkla ikiye bölünmüş gerçek uzun salınım (0,67 s) birleştirildi — doğru davranış.
- Doğrulama 4: 164 satır, tekrar eden kimlik yok, eksik CV yok; eski yöntem yeniden üretimi hâlâ birebir; dönüş ayıklama artık en çok %18,5 aralık atıyor (medyan %5,6).
- Not: Kuvvet salınımda 20 N'un altına hiç inmeyen (ayağı tam kaldırmadan sürüme) adımlar olay olarak bulunamıyor (ör. GaPt25 22,5 s ve 23,5–24 s). Bu, eşik yönteminin sınırlılığıdır; Patoz yöntemi için de geçerlidir → raporda sınırlılık.

### Grup ortalamaları (CV %, betimsel; çıkarım değil)
| Yöntem | Kontrol | PD |
|---|---|---|
| Ana (Patoz ön işlemesi + kalite kuralı) | 7,82 | 9,89 |
| Kalite kuralı olmadan | 9,60 | 12,45 |
| Eski yöntem | 15,97 | 20,27 |
| 50 N eşik | 6,96 | 9,33 |
| Dönüş ayıklamalı | 3,57 | 5,15 |
| Sağ tek destek | 8,07 | 9,65 |

Patoz 2023 (eşleştirilmiş, dönüşler elle çıkarılmış): kontrol %3,6, PD %5,0 → bizim dönüş ayıklamalı değerlerimiz bu düzeye en yakın; dönüş adımlarının CV'yi şişirdiğini destekliyor. Bu karşılaştırma betimseldir; örneklemler aynı değil.

**Önceden belirlenen ana ölçü değişmedi:** `CV_ana`. Dönüş ayıklamalı ölçü, Patoz'un dönüşleri çıkarmış olması nedeniyle Patoz tekrarında ikincil ölçü olarak raporlanacak; bu tercih grup ortalamaları görüldükten sonra yazıldığı için raporda açıkça belirtilmeli.

## Hücre 4 — Patoz 2023'ü yeniden üretme (`hucre4_cikti.txt`, `tablo_patoz_tekrari.csv`)
- Eşleştirilmiş örneklem (1,0–1,3 m/s): 54 PD + 42 kontrol (Patoz: 54 + 39; 3 kontrol farkının nedeni makalede yok → bilinmiyor). Hızlar benzer (1,146 / 1,168 m/s, p = 0,20).
- Dönüş ayıklamalı CV: PD 4,20 ± 1,81, kontrol 3,52 ± 0,95; fark 0,68; Student p = 0,029; Cohen d = 0,46.
  Patoz: PD 5,0 ± 2,1, kontrol 3,6 ± 1,1; fark 1,4; p < 0,001; d ≈ 0,80.
- Ana CV: PD 9,16 ± 3,18, kontrol 7,92 ± 2,52; p = 0,042; d = 0,42. Sağ tek destek CV: p = 0,23 (anlamlı değil).
- Ortalama tek destek süresi PD'de kısa (0,37 / 0,40 s, p = 0,0016) — Patoz'un "mutlak tek destek süresi PD'de kısa" bulgusuyla aynı yön.
- Yorum: **Kısmi yeniden üretim.** Yön ve kontrol düzeyi tutuyor; PD değeri ve etki büyüklüğü Patoz'dan küçük. Olası nedenler: dönüşler elle değil kuralla ayıklandı; Patoz'un hangi 39 kontrolü aldığı bilinmiyor. (Düzeltme, 24 Aralık 2026: Patoz'un iki ayağın ortalamasını aldığı makalesinde yazıyor; burada önce "bilinmiyor" denmişti. İki ayak birlikte alınınca bizim eşleştirilmiş fark 1,42, p = 0,011; bkz. E19.)
- Doğrulama: Student t-testi kütüphane kullanılmadan elle yeniden hesaplandı (aralık bağımsız olarak yeniden seçildi): t = 2,214, df = 94, p = 0,0293, d = 0,455 → kütüphane sonucuyla aynı.

## Hücre 5 — tüm örneklem, hız ayarlı model (`hucre5_cikti.txt`, `tablo_tum_orneklem_modeller.csv`)
- Örneklem 164 (92 PD, 72 kontrol; Ga 46, Ju 54, Si 64). Ortalama hız PD 1,034, kontrol 1,239 m/s.
- Modeller: M0 `CV ~ PD + Study`, M1 `CV ~ PD + Speed_01 + Study`; HC3, t dağılımı (`use_t=True`, eski analizle aynı); kişi bazlı bootstrap 2000 tekrar, tohum 4011.
- Ana CV: M0 1,980 [1,075; 2,886]; M1 1,283 [0,295; 2,271], p = 0,011; bootstrap [0,332; 2,238]; M1−M0 = −0,698, bootstrap [−1,407; −0,019].
- Dönüş ayıklamalı CV: M0 1,547 [0,867; 2,228]; M1 0,387 [−0,174; 0,949], p = 0,17; M1−M0 = −1,160, bootstrap [−1,889; −0,506].
- Hız katsayısı negatif (hızlı yürüyende CV düşük): ana −3,45 (p = 0,029), dönüş ayıklamalı −5,73 (p = 0,0002).
- PD × hız etkileşimi (ana CV): −5,23, p = 0,068 (anlamlı değil, sınırda).
- Doğrulama 1: İlk sürümde HC3 normal dağılımla hesaplanmıştı; eski Colab'daki `use_t=True` ile aynı yapılınca eski Ga hız ayarlı sonucu birebir üretildi: 9,522 [2,717; 16,327].
- Doğrulama 2: M0 ve M1 PD katsayıları ile hız katsayısı, kütüphane kullanmadan normal denklemlerle (X'X)⁻¹X'y elle hesaplandı → aynı (1,283 / −3,446; 0,387 / −5,729; M0 1,980 / 1,547).
- Köprü kontrolü (yalnız Ga, yeni ana yöntem): hızsız 2,068 → hız ayarlı 0,989; dönüş ayıklamalı 2,227 → 0,771.
- **Önemli:** Eski analizdeki "hız ayarlanınca fark büyüyor" (7,536 → 9,522) bulgusu, filtresiz/dönüşlü eski yönteme özgü çıktı; Patoz ön işlemesiyle aynı Ga kişilerinde hız ayarı farkı küçültüyor.
- Yorum notu: Yavaş yürüme Parkinson'un kendisinin bir parçası olabilir (aracı değişken). Hız ayarlı katsayı "hızdan bağımsız kalan fark"tır, toplam hastalık farkı değildir → raporda belirtilmeli.

## Hücre 6 — seçim yanlılığı (c) ve şiddet (b) (`hucre6_cikti.txt`, `hucre6_dogrulama.txt`, `tablo_siddet_modelleri.csv`, `pd_hiz_gruplari.csv`)
### (c) Seçim yanlılığı — PD: aralıkta 54, dışarıda 38 (34 yavaş <1,0 m/s, 4 hızlı >1,3 m/s)
- Dışarıda kalanlar: daha yaşlı (70,3 / 63,2; Welch p = 0,0002), CV daha yüksek (ana 10,92 / 9,16, p = 0,020; dönüş ayıklamalı 6,48 / 4,20, p = 0,0009), şiddet eğilimi daha yüksek (UPDRS 34,3 / 29,9, p = 0,10; H&Y 2,33 / 2,19, p = 0,069).
- Yalnız yavaşlar vs aralıktakiler: H&Y 2,37 / 2,19, Mann-Whitney p = 0,024; UPDRS 35,2 / 29,9, p = 0,085.
- Yorum: Hız eşleştirmesi yaşlı, yavaş, daha değişken ve kısmen daha ağır hastaları dışarıda bırakıyor → Patoz'un yazdığı sınırlılık veride destekleniyor (şiddet farkı sınırda; yaş ve CV farkı belirgin).
### (b) Şiddet — yalnız PD, birincil analiz önceden belirlendi: `CV_ana ~ UPDRS/10 + Speed_01 + Study`
- **Birincil:** 10 UPDRS puanı başına +0,982 CV puanı [0,347; 1,617], p = 0,0028; bootstrap [0,410; 1,654]; n = 90.
- İkincil: UPDRS motor +1,289 (p = 0,014); H&Y +2,205 (p = 0,11, anlamlı değil). Dönüş ayıklamalı CV ile ilişkiler hız ayarı sonrası zayıf (UPDRS p = 0,087, motor p = 0,54, H&Y p = 0,078).
- Hız–şiddet: Spearman UPDRS–hız r = −0,07 (p = 0,49); H&Y–hız r = −0,28 (p = 0,007).
### Doğrulama
1. Patoz'un yayımladığı tek korelasyon yeniden üretildi: aralıktaki PD'de UPDRS–hız Pearson r = 0,356, p = 0,0089 (Patoz: r = 0,36, p = 0,009) → eşleştirilmiş PD örneklemimiz Patoz'unkiyle aynı.
2. Birincil katsayı elle (X'X)⁻¹X'y ile: 0,982 → aynı.
3. Yaş eklenince birincil: 0,956 [0,323; 1,588], p = 0,0035 → yaş açıklamıyor. Hücre 5 M1'e yaş eklenince: ana CV PD 1,273 (p = 0,012), dönüş ayıklamalı 0,372 (p = 0,19) → değişmiyor.
4. Birini-çıkar: katsayı 0,830–1,115 arasında; en etkili 3 kişi (JuPt13, SiPt05, JuPt18) çıkarılınca 0,756, p = 0,0047 → tek kişiye bağlı değil.
5. Sıra tabanlı kontrol: hız + çalışma ayarlı CV artıkları ile UPDRS Spearman r = 0,272, p = 0,0096 → normallik varsayımına bağlı değil.
- Not: UPDRS ortalamaları alt çalışmalar arasında farklı (Ga 33,4, Ju 24,9, Si 36,4); modelde Study ayarı var. Çoklu karşılaştırma: birincil tek analiz önceden belirlendi; ikinciller keşifsel.

## Hücre 7 — şekiller ve duyarlılık tablosu (`hucre7_cikti.txt`, `tablo_duyarlilik_ozeti.csv`, `sekil4/5/6_*.png`)
- Şekil 4: eşleştirme vs hız ayarı (orman grafiği; Patoz GA'sı makaledeki ort ± SS'den yaklaşık, dipnotta belirtildi).
- Şekil 5: hız–CV saçılımı (Patoz aralığı gölgeli) + aralıktaki/dışarıdaki PD yaşları.
- Şekil 6: hız ve çalışma ayarlı CV–UPDRS kısmi regresyon grafiği.
- Renkler: başvuru paletinin doğrulanmış ilk iki kategorik rengi; grup ayrıca işaret şekliyle (daire/kare) gösterildi. (Palet doğrulama betiği için Node.js yüklü değil; renk çifti paletin belgelenmiş doğrulanmış sıralamasından alındı.)
- Doğrulama: Tablodaki değerler önceki hücrelerle karşılaştırıldı — eşleştirilmiş Welch p (0,037 / 0,02), M0/M1 katsayıları, birincil şiddet katsayısı (0,98) birebir aynı. Şekil 6'daki kısmi regresyon eğimi (Frisch–Waugh) tam modelle aynı: 0,982. Şekiller gözle incelendi; Şekil 4'te kaybolan "Patoz 2023" etiketi ve Şekil 5'te etiket/lejant çakışması düzeltildi.
### Duyarlılık özeti — sonuçların ön işlemeye bağlılığı
| Ölçü | Eşleştirilmiş | M1 (hız ayarlı) | Şiddet (10 UPDRS) |
|---|---|---|---|
| Ana | 1,23 p=0,037 | 1,28 p=0,011 | 0,98 p=0,003 |
| Dönüş ayıklamalı | 0,68 p=0,02 | 0,39 p=0,17 | 0,38 p=0,087 |
| Kalite kuralı yok | 2,70 p=0,079 | 2,60 p=0,034 | 1,83 p=0,04 |
| 50 N | 1,49 p=0,021 | 1,82 p=0,0005 | 0,55 p=0,14 |
| Sağ tek destek | 0,72 p=0,23 | 0,88 p=0,11 | 0,87 p=0,044 |
| Eski (filtresiz) | 3,64 p=0,21 | 3,93 p=0,081 | 1,10 p=0,45 |
- Yorum: Tüm ölçülerde yön aynı (PD > kontrol; UPDRS arttıkça CV artar), ancak anlamlılık ön işlemeye bağlı. Şiddet ilişkisi 6 ölçüden 3'ünde anlamlı (ana, kalite kuralı yok, sağ tek destek), 1'inde sınırda (dönüş ayıklamalı, p = 0,087), 2'sinde anlamlı değil (50 N, eski yöntem); yönü hepsinde pozitif → raporda "ön işlemeye duyarlı" diye yazılmalı.

---
# Ek analizler (EK_ANALIZ_PLANI.md, git fdfe824 ile sonuçlardan önce kaydedildi)

## E0 — Adım düzeyi olay çıkarma (`ortak.py`, `e0_olay_cikarma.py`, `e0_cikti.txt`)
- 164 kişi; sol ve sağ tek destek CV'leri Hücre 3 ile **birebir aynı** (en büyük fark 0,0).
- Alt çalışma protokolleri `format.txt`'ten doğrulandı: Ga = Yogev 2005, Ju = Hausdorff 2007, Si = Frenkel-Toledo 2005 (Mov Disord); `_01` = olağan yürüyüş. Cinsiyet 2 = kadın (demographics.html).

## E1 — Ölçüm güvenilirliği (`e1_guvenilirlik.py`, `e1_cikti.txt`, `tablo_e1_guvenilirlik.csv`)
- CV_ana: ICC(2,1) tek/çift 0,520 [0,351; 0,648] (Spearman-Brown 0,684); ilk/ikinci yarı 0,405 (0,577). Kontrollerde daha düşük (0,25–0,29).
- CV_cop (E2 sonrası): tek/çift **0,771** [0,622; 0,861] (SB 0,871); ilk/ikinci yarı 0,631 [0,434; 0,760] (SB 0,774).
- Doğrulama: ICC fonksiyonu Shrout & Fleiss (1979) örnek verisinde yayımlanan 0,29'u verdi.
- Yorum: Dönüş adımları ölçüm gürültüsünün ana kaynağı; COP tabanlı ayıklama güvenilirliği "zayıf-orta"dan "iyi"ye çıkarıyor.

## E2 — Dönüş tespiti (`e2_donus_tespiti.py` v1, `e2b_donus_tespiti_v2.py` v2)
- **Plandan sapma 1:** v1 (sabit z eşiği) doğrulamayı geçemedi: fazla dönüş (6,9 / 4,7), dönüşler arası süre beklenenin 0,55'i; eşik 2,5–4,5 denemesi düzeltmedi (`e2_ayar_cikti.txt`). Grafik (`kontrol_grafikleri/e2_donus_inceleme.png`): çok düzenli yürüyenlerde MAD ≈ 0 → z patlıyor; gerçek dönüşler düzenli tepeler.
- **v2:** MAD tabanı (0,02 s / 0,05), 3 adım yumuşatma, tepe bulma, fiziksel aralık kısıtı (≥ 0,6 × koridor / hız), yan pencere.
- **Plandan sapma 2:** Si koridoru 35 m (Frenkel-Toledo 2005 J NeuroEng Rehabil yöntem: "the middle 10 meters of the 35 meter walkway"); Ga, Ju 25 m (Patoz 2023).
- Eşik seçimi yalnız doğrulama ölçüleriyle, CV çıktısı kapalı "ayar" modunda (`e2b_ayar_cikti*.txt`): 1,0 / 1,25 / 1,5 / 1,75 / 2,0 / 2,25. **Seçilen 1,25:** bulunan–beklenen Spearman r = 0,752; aşağı yuvarlanmış beklenene göre sapma −0,04, ortalama mutlak hata 0,55, tam isabet %54, ±1 içinde %92; dönüşler arası süre / (koridor/hız) medyan 1,06 [1,02–1,09].
- Rastgele 6 kişide gözle kontrol (`kontrol_grafikleri/e2_donus_rastgele6.png`, tohum 23): dönüşler doğru; 3 küçük fazladan pencere.
- Aralıkların medyan %11,7'si atıldı; en az kalan 29 aralık. CV_cop: kontrol 4,17, PD 6,12 (Patoz 3,6 / 5,0).

## E3–E9 (`e3_e9_saglamlik.py`, `e3_e9_cikti.txt`, `e3_e9_dogrulama.txt`, `tablo_e_cekirdek.csv`)
### Çekirdek analizler, dört ölçü
| | CV_ana (birincil) | CV_cop | İki ayak | İki ayak + COP |
|---|---|---|---|---|
| Eşleştirilmiş fark (Student) | 1,23 p=0,042 d=0,42 | 1,28 p=0,0066 d=0,57 | 1,42 p=0,011 | 1,41 p=0,005 d=0,59 |
| M1 hız ayarlı PD farkı | 1,28 [0,30; 2,27] p=0,011 | 0,86 [0,04; 1,68] p=0,041 | 1,34 p=0,009 | 1,02 p=0,028 |
| Dışarıda − aralıkta (PD) | 1,77 p=0,020 | 2,38 p=0,002 | 2,02 p=0,010 | 2,60 p=0,001 |
| Birincil şiddet (10 UPDRS) | 0,98 [0,35; 1,62] p=0,003 | 0,69 [0,08; 1,30] p=0,027 | 0,79 p=0,034 | 0,47 p=0,16 |
| İkincil (Holm) motor, H&Y | 0,027; 0,11 | 0,29; 0,29 | 0,13; 0,068 | 0,54; 0,21 |
### E3 tanılar
- Artıklar normal değil (Shapiro p < 0,01, tüm modeller) → HC3, bootstrap ve log(CV) ile karşılandı; değişen varyans yok (BP p 0,08–0,13); VIF ≤ 1,56; en büyük Cook 0,20.
- Hız spline (df = 3): PD farkı CV_ana 1,50, CV_cop 1,19; şiddet 0,86 / 0,59 (p < 0,05) → doğrusal hız varsayımı sonucu değiştirmiyor (spline ile fark biraz daha büyük).
- log(CV): PD +%18 (CV_ana) / +%23 (CV_cop); 10 UPDRS başına +%10 / +%11 (hepsi p < 0,02).
- **Plandan sapma 3:** `cr()` spline tabanı ilk sürümde sabit terimle doğrusal bağımlıydı (4 SingularMatrixWarning). `constraints="center"` ile düzeltildi; katsayılar 1,513 → 1,497 gibi yalnız üçüncü basamakta değişti. Uyarı sayısı 0.
### E4 heterojenlik
- PD farkı ve şiddet eğimi üç alt çalışmada aynı yönde; DerSimonian-Laird birleşik: CV_ana M1 1,26 [0,32; 2,19], şiddet 0,90 [0,30; 1,50]; CV_cop M1 1,09 [0,36; 1,82], şiddet 0,67 [0,11; 1,22]. I² %0–7, Q p > 0,34, etkileşim p > 0,08.
- Doğrulama: statsmodels `combine_effects` (DL) aynı sonucu verdi: 1,255 [0,317; 2,194], I² %4,5.
### E5 aracılık
- CV_ana: toplam 1,98, doğrudan 1,28, dolaylı (hız) 0,70 [0,02; 1,41] → %35. CV_cop: 1,95 / 0,86 / 1,09 [0,38; 1,84] → %56.
- Doğrulama: toplam = doğrudan + dolaylı (1,283 + 0,698 = 1,981; 0,860 + 1,089 = 1,949) — OLS özdeşliği sağlanıyor.
### E6 seçim yanlılığı
- Örtüşme ağırlıklı PD farkı: CV_ana 1,54 [0,49; 2,60]; CV_cop 1,15 [0,40; 1,89].
- Doğrulama: ağırlıklandırma sonrası ortalama hız (1,1573 / 1,1573) ve alt çalışma oranları iki grupta birebir eşit (örtüşme ağırlıklarının kuramsal özelliği).
- Yaş ve alt çalışma ayarlı: dışarıdaki PD'lerin UPDRS'i 6,0 puan yüksek [0,8; 11,2], p = 0,023 (ayarsız 4,4, p = 0,10); H&Y farkı yok (p = 0,39).
- Şiddet eğimi aralık içinde/dışında farklı değil (p = 0,45 / 0,62); PD farkı aralık dışında farklı değil (p = 0,87 / 0,32).
### E8 kesinlik
- n = 90'da %80 güçle saptanabilecek en küçük eğim ≈ 0,89 (CV_ana) / 0,86 (CV_cop) CV puanı / 10 UPDRS (≈ 0,25 SS). Bulunan CV_ana eğimi (0,98) bunun üstünde; CV_cop eğimi (0,69) altında → CV_cop için çalışma bu büyüklükte etki için yetersiz güçlü.

## E11 — Olay tespiti eşiğine duyarlılık (`e11_esik_duyarliligi.py`, `e11_cikti.txt`, `tablo_e11_esik_duyarliligi.csv`, `sekil8_esik_duyarliligi.png`)
Plan çalıştırmadan önce git'e kaydedildi (`E11_ESIK_DUYARLILIGI_PLANI.md`, commit 5e1cd40). Gerekçe: danışmanın Aşama 3 geri bildirimi ("eşik duyarlılığı yok").

Hata ve düzeltme: İlk çalıştırmada 2. aşama bir sütun adı çakışmasıyla durdu (`n_aralik`, `ort_s` iki tabloda da vardı). 1. aşamanın kişi dosyası sağlamdı. Çakışan sütunlar birleştirmeden önce atıldı; hiçbir sonuç bu düzeltmeden önce görülmedi.

### Önceden belirlenen doğrulamalar
- 20 N: M0 / M1 / şiddet = 1,98 / 1,28 / 0,98 → ana sonuçla aynı (TAMAM).
- 50 N: 2,28 / 1,82 / 0,55 → önceki 50 N sonucuyla aynı (TAMAM).
- Kişi bazlı CV farkı: 20 N'de `CV_ana` ile, 50 N'de `CV_50N` ile en büyük fark 0.
- Mutlak eşik yükseldikçe ortalama tek destek süresi tekdüze arttı: 0,369 → 0,425 s. Kalkış erken, basış geç bulunduğu için beklenen gidiş budur.

### Sonuç (plandaki yorum kuralına göre)
- **Hasta–kontrol farkı eşiğe dayanıklı.** Yön 11 eşiğin 11'inde pozitif. Hız ayarlı M1 GA'sı 11/11 eşikte 0'ı dışarıda bırakıyor (M1 1,24–1,90).
- **Şiddet eğimi eşiğe bağlı.** Tahmin her eşikte pozitif (0,52–1,02 / 10 UPDRS). GA'sı 0'ı dışarıda bırakan eşikler 5/11: 10, 15, 20, 30 N ve %2,5 VA. 40 N ve üstünde, ayrıca %5 ve %10 VA'da GA 0'ı kapsıyor (p = 0,052–0,18). Bu, sonuçta olduğu gibi raporlanmalı.
- Olası açıklama (test edilmedi): yüksek eşikte basış ve kalkış, kuvvetin yükselme ve düşme eğiminin daha dik olmayan kısmında bulunuyor. Bu durumda zamanlamaya kişinin yükleme hızındaki farklar da karışıyor. Eşikten bağımsız olay tespiti (ör. kuvvet türevi tabanlı) ileride sınanacak bir iş olarak not edildi.

## Çıktılı defter ve tam yeniden üretim testi (`12_Defter/`, 29 Ekim 2026)
- `defter_olustur.py`, betikleri dosyadan okuyarak defter hücrelerini kuruyor: hücre 1–7, E0, E1, E2b (tepe eşiği 1,25), E3–E9, E11, E10.
- Defter boş klasörde baştan çalıştırıldı (nbclient): 17 kod hücresi, hatalı hücre 0. Ham veri diske yazılmadı.
- `kisi_cv_tum_e2.csv` daha önce elle birleştirilmişti. Bu adım defterde açık bir hücre olarak yazıldı.
- Yeniden üretim: 9 tablonun 9'unda sayısal en büyük fark 0, metin sütunları aynı. Karşılaştırılan tablolar: `kisi_cv_tum`, `kisi_cv_tum_e2`, `tablo_patoz_tekrari`, `tablo_tum_orneklem_modeller`, `tablo_siddet_modelleri`, `tablo_e1_guvenilirlik`, `tablo_e_cekirdek`, `tablo_duyarlilik_ozeti`, `tablo_e11_esik_duyarliligi`.

## E12 — Alternatif olay tespit yöntemleri (19 Aralık 2026; plan commit 4735cd3, sonradan eklenen analiz)
Çıktı: `e12_cikti.txt`, `tablo_e12_olay_yontemleri.csv`, `e12_kisi_cv_yontem.csv`. 164 kişi, şiddet n = 90.

### Önceden belirlenen doğrulamalar
- Y0 (20 N): M0 / M1 / şiddet = 1,98 / 1,28 / 0,98 → ana sonuçla aynı (TAMAM); kişi bazlı CV farkı 0.
- Olay zamanı yönleri beklendiği gibi: Y2'de HS −20 ms, TO +20 ms; Y3'te HS +10 ms, TO −30 ms (Y0'a göre medyan). Y1'de HS +20 ms, TO −80 ms.

### Sonuçlar (CV yüzde puanı, HC3 %95 GA)
| Yöntem | Ort. tek destek | M0 | M1 (hız ayarlı) | Şiddet / 10 UPDRS | ICC(2,1) Y0 ile |
|---|---|---|---|---|---|
| Y0 20 N | 0,380 s | 1,98 [1,08; 2,89] | 1,28 [0,29; 2,27] | 0,98 [0,35; 1,62] | 1 |
| Y1 eğim | 0,492 s | 0,97 [0,28; 1,66] | 0,33 [−0,48; 1,15] | 0,52 [−0,03; 1,06] | 0,45 |
| Y2 taban | 0,330 s | 3,01 [1,36; 4,65] | 2,41 [0,13; 4,69] | 0,72 [−0,41; 1,84] | 0,56 |
| Y3 tepe %10 | 0,428 s | 4,52 [2,11; 6,93] | 4,07 [1,21; 6,92] | 2,48 [0,64; 4,31] | 0,34 |

### Yorum (plandaki kurala göre)
- **Yön dayanıklı:** PD–kontrol farkı (M0, M1, eşleştirmeli) ve şiddet eğimi 4 yöntemin 4'ünde pozitif.
- **Kesinlik yönteme bağlı:** M1 GA'sı 4 yöntemin 3'ünde 0'ı dışarıda bırakıyor (Y1'de değil). Şiddet GA'sı 2/4 yöntemde 0'ı dışarıda bırakıyor (Y0, Y3); Y1'de sınırda (p = 0,062), Y2'de değil (p = 0,21).
- **Yöntemler arası uyum düşük-orta** (kişi bazlı CV için ICC 0,34–0,56; Spearman 0,65–0,92). Yani olay tanımı, CV'nin büyüklüğünü belirgin biçimde değiştiriyor. Y1'de tek destek süresi 112 ms uzuyor ve CV küçülüyor.
- Hangi yöntemin doğru olduğu bu veriyle söylenemez (referans yok). Referanslı karşılaştırma WearGait-PD yürüme yoluyla yapılacak (E13).

## E13 — WearGait-PD: referanslı doğrulama ve dış tekrar (19 Aralık 2026; plan commit a05aca5, sonradan eklenen analiz)
**Veri ve çıktılar**
- Veri: WearGait-PD Sürüm 1 (Synapse syn52540892, CC BY 4.0). Synapse indirme listesinden 6 ZIP paketi indirildi: 371 dosya, 368'i görev kaydı (SelfPace + SelfPace_matTURN).
- `e13_cikar.py` gerekli 8 sütunu `WearGaitPD_veri/cikti/*.npz` dosyalarına çıkardı. Bu klasör git dışında; ham veri GitHub'a gitmez.
- Çıktılar: `e13_cikti.txt`, `tablo_e13a_olay_dogrulugu.csv`, `tablo_e13b_donus_dogrulama.csv`, `tablo_e13c_dis_tekrar.csv`, `e13a_olay_hatalari.csv`, `e13b_donus_kayit.csv`, `e13c_kisi_cv.csv`.

### Önceden belirlenen doğrulamalar
- Bütün kayıtlar klinik tabloyla eşleşti (eşleşmeyen kimlik 0). Klinik tabloda 100 PD + 85 kontrol var. MDS-UPDRS III 33 maddenin tamamı 91 PD'de dolu.
- Yürüme yolu tek destek süresinin ortalaması 0,360 s, fizyolojik aralıkta (TAMAM). Tabanlık–yol gecikmesinin medyanı 2 örnek.
- SelfPace'te video "Turn" payı 0,174, beklenen %15–35 aralığında (TAMAM). PKMAS hız ortalaması 1,021 m/s (TAMAM).
- **Plandan sapma (zorunlu):** PKMAS tablosunda SelfPace hızı 129 kişide var. CV'si olan 173 kişinin 118'inde hız bulunduğundan hız ayarlı modellerin n'i düştü. Eksik hızlar eşleştirme hatası değil; tabloda o kişilerin satırı yok.

### E13a — Olay tespiti doğruluğu (referans: yürüme yolu; 175 kişi, 346 kayıt)
Süre hatası = tabanlık − yol (ms). Hata değerleri 4 yöntemin her biri için ayrı satırda verilir.

| Yöntem | n aralık | Sapma | SD | Ort. mutlak hata | Bland–Altman | Kişi içi hata SD medyanı |
|---|---|---|---|---|---|---|
| Y0 20 N | 5499 | −10,4 | 59,3 | 39,7 | −126,6; 105,8 | 26,6 |
| Y1 eğim | 4876 | +116,4 | 57,1 | 119,8 | 4,4; 228,4 | 26,9 |
| Y2 taban | 5040 | −64,1 | 75,8 | 71,2 | −212,8; 84,5 | 29,0 |
| Y3 tepe %10 | 5075 | +61,0 | 73,1 | 62,5 | −82,2; 204,2 | 13,7 |

- Sapması en küçük ve mutlak hatası en düşük yöntem ana yöntem Y0'dır (20 N).
- Kişi içi hata SD'si en küçük yöntem Y3'tür (13,7 ms). Yani adımdan adıma gürültüsü en az olan Y3. Y3'ün genel SD'si ise kişiler arası sabit farklar yüzünden yüksek.
- Y1 ve Y2 belirgin sistematik sapma gösterdi (+116 / −64 ms).

### E13b — Dönüş tespiti doğrulaması (referans: video "Turn" etiketi; tepe eşiği 1,25)
- SelfPace (174 kayıt): duyarlılık 0,755; özgüllük 0,703; PKD 0,349; kappa 0,314.
  - Kayıt başına bulunan / videodaki dönüş sayısı 3,34 / 3,40; ortalama mutlak fark 0,66.
  - Spearman −0,16: video dönüş sayısı neredeyse sabit, yani bu ölçü anlamsız.
- SelfPace_matTURN (173 kayıt): duyarlılık 0,707; özgüllük 0,575; kappa 0,242.
- Eşik 1,0–2,25 arasında kappa 0,28–0,31 (SP). Sonuç eşiğe duyarlı değil.
- **Yorum:**
  - Dönüş adımlarının yaklaşık dörtte üçü yakalanıyor ve dönüş sayısı doğru kestiriliyor.
  - Ancak aralık düzeyindeki uyum zayıf (kappa ≈ 0,3): işaretlenen aralıkların yalnız üçte biri videoda dönüş. Bunun nedeni, yöntemin dönüş çevresindeki yavaşlama ve hızlanma adımlarını da işaretlemesi. Pencerenin her iki yanında ±1 adım tampon var.
  - Kısa (8 m) koridorda bu oran GaitPDB'deki 25–35 m'lik koridora genellenemez.

### E13c — Dış tekrar (SelfPace)
- Tabanlık CV'si çok yüksek: `CV_ana` ortalaması %19,7 (GaitPDB'de yaklaşık %5–8).
- PD–kontrol farkı, M1 (hız ayarlı, n = 118):
  - `CV_ana` 1,91 [−4,78; 8,60] (p = 0,57)
  - `CV_video` 1,78 [−6,36; 9,93]
  - `CV_kuvvet` 2,67 [−1,89; 7,23]
- Şiddet / 10 MDS-UPDRS III (n = 51): `CV_ana` 0,80 [−2,00; 3,59] (p = 0,57).
- Plandaki kurala göre her iki sonuç da **"yön tutarlı, kesinlik yetersiz"**: katsayılar pozitif, GA'lar çok geniş.
- Seçim yanlılığı: hızı 1,0–1,3 m/s dışında kalan 27 PD'de MDS-UPDRS III +4,6 [−0,7; 9,9] puan (p = 0,089); yaş farkı +2,6 yıl (p = 0,23). Yön GaitPDB'deki (c) bulgusuyla aynı, anlamlı değil.

### E13 ek — Yürüme yolu (referans) CV'si (`e13_ek_yol_cv.py`, `e13_ek_cikti.txt`; PLANDA YOK, keşif amaçlı)
Tabanlık CV'sinin neden yüksek olduğunu ayırmak için yürüme yolu temaslarından CV hesaplandı. Kişi başına medyan 11 aralık var.

**Büyüklükler**
- `CV_yol` ortalaması 6,18, medyanı 4,75. Bu değer GaitPDB düzeyinde.
- Aynı adımlarda tabanlık CV'si, yol CV'sinden medyan 1,54 puan yüksek (Spearman 0,59). Tabanlık CV'sinin büyük kısmı ise eşleşmeyen adımlardan geliyor: dönüş dışı ama yürüme yolu dışındaki başlama ve bitiş adımları.

**Modeller**
| Model | n | Katsayı [%95 GA] | p |
|---|---|---|---|
| PD–kontrol, hız ayarsız | 185 | +1,75 [0,39; 3,12] | 0,012 |
| PD–kontrol, aynı alt örneklem (hızı olanlar), hız ayarsız | 129 | +1,44 [−0,49; 3,37] | 0,14 |
| PD–kontrol, hız ayarlı | 129 | +0,07 [−1,15; 1,28] | 0,92 |
| Şiddet / 10 MDS-UPDRS III, hız ayarsız | 91 | +2,67 [0,46; 4,88] | 0,018 |
| Şiddet, aynı alt örneklem, hız ayarsız | 57 | +0,43 [−0,52; 1,38] | 0,36 |
| Şiddet, hız ayarlı | 57 | 0,00 [−0,66; 0,66] | 1,00 |

**Yorum**
- WearGait-PD'de PD'de CV daha yüksek ve şiddetle artıyor (hız ayarsız). Bu, GaitPDB M0 ve hız ayarsız şiddet sonucuyla aynı yönde.
- Hız ayarlı tekrar ise yapılamıyor. Hızı olan alt örneklem küçük; o alt örneklemde ham ilişki de zayıf.
- Bu yüzden hız ayarlı sonuç bağımsız veride **ne doğrulandı ne çürütüldü**.

## E14 — WearGait-PD'de hızın ham yürüme yolu verisinden hesaplanması (19 Aralık 2026; plan commit 31ffc3f, sonradan eklenen analiz)
**Gerekçe:** E13c'de hız 129 kişide vardı; hız ayarlı şiddet modeli yalnız 57 hastayla kurulabildi.

**Betik ve çıktılar:** `e14_hiz.py`. Çıktılar `e14_kisi_hiz.csv`, `e14_kisi_hiz_tam.csv`, `tablo_e14_hiz_tamamlama.csv`, `e14_cikti.txt`.

**Yöntem:** Hız `Walkway_X` / `WalkwayFoot` sütunlarından hesaplandı.
- Temas merkezleri hücre konumlarından bulundu (1,27 cm/hücre).
- Ardışık temaslar, aynı yöndeyse ve aralarında ≤ 1,5 s varsa aynı geçiş sayıldı.
- Geçiş hızı = konum farkı / zaman farkı.

**Düzeltme (sonuçlara bakmadan):** İlk okumada tek hücreli satırlar sayı olarak okunup atılıyordu (pandas karışık tip uyarısı). Sütunlar metin olarak okunacak biçimde düzeltildi ve betik yeniden çalıştırıldı. Modeller yalnız düzeltilmiş sürümle kuruldu.

### Doğrulama (önceden ölçüt: r ≥ 0,90 ve ICC ≥ 0,85)
- 185 kişinin 185'inde geçerli hız çıktı; kişi başına geçiş sayısının medyanı 4.
- PKMAS hızıyla karşılaştırma (n = 129): r = 0,993; ICC(2,1) = 0,993. Ortalama fark −0,008 m/s; uyum sınırları −0,064 ile 0,048. **KARŞILANDI.**

### Sonuçlar (`Hiz_tam` = PKMAS, yoksa hesaplanan hız; HC3 %95 GA)
| Ölçü | Model | n | Katsayı [%95 GA] | p | Bootstrap GA |
|---|---|---|---|---|---|
| `CV_yol` | PD–kontrol, hız ayarlı | 185 | −0,01 [−1,12; 1,10] | 0,99 | — |
| `CV_yol` | Şiddet / 10 MDS-UPDRS III, hız ayarlı | 91 | 1,46 [0,26; 2,67] | 0,018 | 0,27–2,50 |
| `CV_yol` | Şiddet, + yaş | 91 | 1,41 [0,17; 2,65] | 0,027 | — |
| `CV_ana` (tabanlık) | Şiddet | 85 | 1,80 [−0,06; 3,67] | 0,058 | — |
| `CV_ana` (tabanlık) | PD–kontrol | 173 | 2,66 [−1,42; 6,73] | 0,20 | — |

- `Hiz_ham` (herkes için hesaplanan hız) ile şiddet katsayısı 1,41 [0,20; 2,62], p = 0,023.
- **Seçim yanlılığı:** `Hiz_tam` 1,0–1,3 m/s dışında kalan 53 PD hastası şöyle ayrılıyor:
  - MDS-UPDRS III +4,71 [0,50; 8,92], p = 0,029,
  - yaş ayarlı +4,45 [0,12; 8,78], p = 0,044,
  - yaş +3,0 yıl (p = 0,078).

### Plandaki kurala göre yorum
- **Şiddet eğimi (hız ve Site ayarlı): TEKRARLANDI.** Katsayı pozitif ve GA 0'ı dışarıda bırakıyor; yaş ayarıyla da aynı.
  - Ölçek farklı (MDS-UPDRS III ↔ toplam UPDRS). Bu yüzden büyüklükler doğrudan karşılaştırılmaz.
- **PD–kontrol farkı (hız ayarlı): TEKRARLANMADI.** Katsayı sıfıra eşit (−0,01). Bu veride kontroller hastalardan yaşlı (74 ve 67 yaş) ve hızları aynı (1,03 ve 1,04 m/s).
- **Seçim yanlılığı (c): TEKRARLANDI.** Hız aralığının dışında kalan hastalar daha ağır; yaş ayarlı fark anlamlı.
- E13 ekindeki "hız ayarlı sonuç test edilemedi" bulgusunun yerini bu sonuç alır. E13'teki sorun örneklemin küçüklüğüymüş.

## Sayı denetimi (19 Aralık 2026; commit 2c85660)
- Makale + ekteki 631 sayı kişi düzeyindeki verilerden bağımsız yeniden hesaplandı (`15_Makale/denetim/`).
- Üç çift yuvarlama hatası düzeltildi:
  - M1 GA alt sınırı 0,30 → 0,29;
  - yaş ayarlı eğim p 0,004 → 0,003;
  - Tablo S3'te 0,491 → 0,492.
- Ayrıntı: `15_Makale/denetim/SAYI_DENETIMI_RAPORU.md`.

## E15 — GaitPDB rastgele pencere kontrolü (plan df1bdb0; post hoc)
- 164 kişi, 2000 tekrar, örtüşmeye izin verilen çekim 0.
- Tek/çift ICC: silme yok 0,520; algoritma 0,771; rastgele pencere medyanı 0,49 (%95 aralık 0,42–0,57).
  - Yüzdelik 100, tek yönlü p = 0,0005.
  - ΔICC 0,28, bootstrap %95 GA 0,17–0,39.
- S1, ilk/ikinci yarı: algoritma 0,631; rastgele 0,34 (0,25–0,42).
- S2, aralık sayısı eşleştirmeli blok: 0,50 (0,43–0,57).
- **S3, aykırı kırpma** (aynı sayıda en aykırı aralık): **0,965**. Algoritmadan yüksek.
- S4, silinen aralık medyanı: algoritma 11, rastgele 14. Medyan CV düşüşü: algoritma 3,36 puan, rastgele −0,24 puan.
- **Yorum (önceden kurallara göre):**
  - Artış pencerelerin yerine özgü, hedefsiz silmeyle açıklanamıyor.
  - Ama aykırı kırpma daha yüksek; `CV_cop`'un etkisi aykırı kırpmadan ayırt edilemiyor.
  - Dönüş kimliğini göstermez.
- Deterministik değerler tam duyarlıkla `e15_ozet.csv` (`e15_ozet.py`) dosyasında. 0,965 metinden okunsaydı 0,96 yuvarlanacaktı; doğrusu 0,9655 → 0,97.

## E16 — WearGait-PD video referanslı CV (plan df1bdb0; post hoc)
- Doğrulama: `CV_alg`, E13c `CV_kuvvet` ile birebir aynı (en büyük fark 0, n = 162).
- SelfPace (n = 162; 12 kişi <10 aralık), referans `CV_vid` (herhangi bir 'Turn' örneğiyle örtüşen aralık atılır):
  - **Algoritma:**
    - ICC 0,872 [0,804; 0,915],
    - yanlılık −0,59 [−1,14; −0,05],
    - UyS −7,9 / 6,8,
    - OMF 2,66.
  - Ayıklama yok: ICC 0,756, yanlılık +4,04, OMF 4,25.
  - ΔOMF −1,59 [−2,26; −0,92].
  - Rastgele pencere OMF medyanı 5,35; ICC 0,67.
  - Ölçütler:
    - ICC alt ≥ 0,75: SAĞLANDI.
    - ΔOMF < 0: SAĞLANDI.
    - Yanlılık (GA 0'ı içersin ya da |yanlılık| < 0,5): **SAĞLANMADI**.
  - → **KABUL EDİLEBİLİR UYUM YOK.**
- %50 kuralıyla aynı sonuç (yanlılık −0,82).
- matTURN (n = 90): ICC 0,855 (alt 0,748 < 0,75), yanlılık +2,15. Sağlanmadı.
- Hata ayrıştırma (SelfPace):
  - Fazla pencereler düzeltilince (alg ∩ video) OMF 0,94, ICC 0,97.
  - Kaçanlar düzeltilince (alg ∪ video) OMF 2,31.
  - Hatanın büyük kısmı fazla (yürüme) aralıkların silinmesinden.
- Olay düzeyi (SelfPace):
  - 592 video dönüşünün 77'si kaçtı (%13; olay duyarlılığı 0,87).
  - 581 pencerenin 61'i fazla (%10,5).
  - Hata ile kaçan / fazla Spearman: 0,05 / −0,13.
- İkincil: CV_alg ile CV_vid model tahminleri farklı.
  - PD–kontrol: 2,52 vs 1,53.
  - Şiddet: 0,82 vs 1,46.
  - Hepsi GA'sı sıfırı içeriyor; tabanlık CV'si gürültülü.
- **Önceden kurala göre makalede:**
  - `CV_cop` "keşifsel" olarak sunuldu.
  - ICC artışı doğrulanmış dönüş tespiti gibi yazılmadı.
  - 4. öne çıkan madde ve kapak mektubu yumuşatıldı.

## E16b — Bland–Altman ayrıntıları ve hakem kontrol listesi (20 Aralık 2026)
- Kod `e16b_ek_uyum.py`; girdi yalnız `e16_kisi_cv.csv`. Çıktılar: `tablo_e16b_ek_uyum.csv`, `tablo_e16b_oran.csv`, `e16b_cikti.txt`.
- **Duruma göre sonuçlar:**
  - **Dönüş yürüme yolunun dışında (SelfPace), CV_vid (n = 162):**
    - Uyum sınırları −7,94 [GA −8,93; −6,94] ve 6,75 [5,76; 7,75]. GA'lar Bland & Altman 1999'un yaklaşık yöntemiyle; bootstrap GA'ları benzer.
    - Orantılı yanlılık eğimi −0,012 [−0,093; 0,069], p = 0,77, yani yok.
    - |fark| ortalamayla artıyor: Spearman 0,33, p < 0,001.
    - Oran ölçeğinde bu bağımlılık kayboluyor (ρ = −0,05). Oran uyum sınırları 0,56–1,62.
  - **Dönüş yürüme yolunun üstünde (matTURN, n = 90):** oran sınırları 0,66–1,98; eğim 0,083, p = 0,12.
- Olay paydaları (SelfPace):
  - Kaçan: 174 kayıttaki 592 video dönüşünden 77'si.
  - Fazla: 581 algoritma penceresinden 61'i.
  - CV uyumunda n = 162: iki ayıklamadan sonra da en az 10 aralık kalan kayıtlar.
- Yorum değişmedi: grup düzeyinde benzer, bireysel düzeyde birbirinin yerine kullanılamaz; `CV_cop` keşifsel kalır.
- **ICC tanımları:**
  - E1/E15 ICC'si aynı kayıttaki tek ve çift numaralı aralıkların CV'leri arasında ICC(2,1)'dir (iki yönlü rastgele, mutlak uyum, tek ölçüm). Bu kayıt içi yarıya bölme güvenilirliğidir, test–tekrar test değildir.
  - E16 ICC'si de ICC(2,1); güven aralığı 2000 kişi bootstrap'ıyla.
- **E15 p:**
  - Formül (1 + #{rastgele ≥ algoritma}) / (R + 1). R = 2000'de hiçbir tekrar algoritmaya ulaşmadığı için p = 1/2001 = 0,0005; bu, ulaşılabilecek en küçük değer.
  - Tek birincil karşılaştırma olduğu için çoklu karşılaştırma düzeltmesi yapılmadı.
  - "%95 aralık", rastgeleleştirme dağılımının 2,5–97,5 yüzdelikleridir; güven aralığı değildir.
- Sayı denetimi yeniden çalıştırıldı: 858 satır, uyuşmayan 0.
- **Ek (20 Aralık):**
  - Olay eşleştirme kuralı ek S3'e yazıldı. Bir video dönüşü, ardışık "Turn" örneklerinden oluşan bir bölümdür. Algoritma penceresiyle zamanda herhangi bir örtüşme varsa bulunmuş sayılır; ek tolerans yoktur. Eşleştirme bire bir değildir.
  - CV karşılaştırmasından çıkan 12 kayıt (SelfPace, n = 174 → 162):
    - 1 kayıtta toplam aralık 10'dan az.
    - 11 kayıtta algoritma ayıklamasından sonra 10'dan az aralık kaldı; video ayıklamasından sonra bu durumda kalan kayıt yok.
    - Bu 11 kayıtta algoritma medyan 13 aralık sildi (%62), video 3 aralık. Kalan kayıtlarda algoritmanın sildiği oran medyan %38.
  - Bu yüzden 12 kaydın çıkarılması uyumu olduğundan iyi gösterebilir. Bu, ekte açıkça yazıldı.
  - Kaynak: `tablo_e16b_cikan.csv`.

## E17 — Değerlendirme sonrası ek analizler (22 Aralık 2026)
- Plan: `E17_DEGERLENDIRME_EKLERI_PLANI.md` (commit 30630cd, koddan önce). Kod `e17_ekler.py`; çıktılar `e17_cikti.txt`, `tablo_e17_modeller.csv`, `tablo_e17_diger.csv`. Hepsi post hoc, p değerleri düzeltilmemiş.
- **GaitPDB şiddet eğimi** (birincil 0,98) tek destek CV'siyle yapılan bütün denemelerde pozitif ve GA sıfırı dışlıyor: sağ ayak 0,87; iki ayak 0,79; aralık sayısıyla ağırlıklı 0,94; yaş + cinsiyet 0,90; ilk 60 aralık 0,87.
- **Lehimize olmayanlar (GaitPDB):**
  - PD–kontrol farkı yalnız sağ ayakta 0,88 [−0,21; 1,98], p = 0,11.
  - İlk 60 aralıkta 0,77, p = 0,22; 0,10 s kuralının değiştirmediği 116 kişide 0,91, p = 0,082.
  - Adım döngüsü (stride) CV'siyle şiddet eğimi 1,77 [−1,21; 4,76], p = 0,24.
- Tanı × hız etkileşimi −5,23 / (m/s), p = 0,068: saptanmadı ama belirsiz. Kural PD'de 31/92, kontrolde 17/72 kişiyi etkiledi (Fisher p = 0,17).
- Motor UPDRS eğimi 1,29 [0,27; 2,30].
- **WearGait-PD şiddet ilişkisi sağlam değil (en önemli bulgu):**
  - Yazılım hızı olan 57 hastada 0,00; olmayan 34 hastada 3,56; etkileşim p = 0,007.
  - En etkili 3 hasta (NLS124, NLS201, NLS175) çıkınca 0,51 [−0,20; 1,23], p = 0,155. Hız spline ile 0,64, p = 0,109.
  - Log ölçekte %10, p = 0,026; Spearman 0,30, p = 0,004.
  - Plandaki yorum kuralı gereği makalede "tekrarlandı" ifadesi kaldırıldı, "kısmi destek" yazıldı.
- **Plandan sapma:** G2 (en etkili 3 hasta, log, spline, Spearman) E17-G sonucu görüldükten sonra eklendi. Bunlar GaitPDB için zaten raporlanan denetimlerin aynısıdır; ek S4'te sonradan eklendiği yazıyor.

## E18 — İkinci değerlendirme turu (22 Aralık 2026)
- Plan: `E18_IKINCI_DEGERLENDIRME_PLANI.md` (commit 8e91cc4, koddan önce). Kod `e18_ikinci_tur.py`; çıktılar `e18_cikti.txt`, `tablo_e18_*.csv`. Hepsi sonradan eklenmiş (post hoc).
- **Düzeltilen yanlış beyan:** Makalede "analiz planı sonuçlar görülmeden kaydedildi" yazıyordu. Git ve dosya saatleri bunun yalnız **ek** analizler için doğru olduğunu gösteriyor: birincil modellerin çıktısı 23 Ekim 01:11–01:15, ilk plan aynı gün 17:18. Birincil model yalnız kodda önceden işaretlenmişti. Makale, kapak mektubu ve ek dosya (S5) düzeltildi.
- **Eksik beyan tamamlandı:** ilk dönüş ayıklama kuralı (3-MAD; M1 0,39, p = 0,17; şiddet 0,38, p = 0,087) ve başarısız ilk COP sürümü ek S5'te raporlandı.
- **A (20 N altı sıfırlama yok):** M1 GA'sı 10/11, şiddet GA'sı 5/11 eşikte sıfırı dışlıyor; dört olay kuralında 2/4 ve 1/4.
- **B (WearGait, ölçülmüş hız):** E13b/E16'da yazılım hızı olmayan 55/54 kayıtta tanı grubu ortanca hızı kullanılmıştı; "hız tahmin edilmedi" cümlesi yanlıştı, düzeltildi. Ölçülmüş hızla yol dışı dönüşlerde yanlılık −0,53 [−1,11; 0,02] → üç ölçüt kıl payı sağlandı; yol üstünde 2,15 [1,45; 2,95] → sağlanmadı. Uyum sınırları aynı genişlikte. Önceden belirlenen analiz E16 olarak kalıyor; ölçü keşifsel.
- **C:** pencere dışı–içi CV farkı kohort ayarlı 1,20 (p = 0,106), hız ayarlı −0,37 (p = 0,65); planlanan üçlü Holm: motor 0,040, dönüş ayıklamalı 0,055, H&Y 0,112; iki hastanın (NLS124, NLS201) tek tek çıkarılması WearGait şiddet GA'sına sıfırı sokuyor.
- **Literatür:** Peterson 2020 (doi 10.3233/JPD-191682) kural tabanlı elemede "tek destek / swing süresi yok" diye elenmişti, çünkü özetinde swing değişkenliği geçmiyor; tam metinde var. Makaleye karşıt bulgu olarak eklendi (eşit hızda swing değişkenliği farkı yok, p = 0,344). Özet düzeyinde kural tabanlı elemenin böyle çalışmaları kaçırabileceği taramanın sınırlılığıdır.
- Doğrulama: `15_Makale/denetim/` 1485 satır, uyuşmayan 0.

## E19 — Tutarsızlık denetiminden sonra eklenen sayılar (24 Aralık 2026)
- **Önceden planı yoktur.** Bir kısmı daha önce hesaplanmış ama raporlanmamıştı, bir kısmı denetimde ilk kez hesaplandı. Makalede ek S6 ve Tablo S16–S19'da böyle yazıldı.
- Betik `e19_tutarsizlik.py`, çıktı `e19_cikti.txt`, tablolar `tablo_e19_*.csv`.
- **Doğrulama:** `15_Makale/denetim/yeniden_hesapla_e19.py` aynı değerleri formül paketi kullanmadan (elle kurulan en küçük kareler ve HC3) yeniden hesapladı; makaledeki sayılarla uyuşmayan yok.
- **Çıkan sonuçlar:**
  - WearGait-PD: 85 kontrolün 51'i hastası olmayan merkezden (Bayview). Merkez ayarlanınca hastalar 0,12 m/s daha yavaş (p = 0,006), yaş farkı yok. "Kontroller daha yaşlıydı ve benzer hızda yürüdü" açıklaması yanlıştı, düzeltildi. Yalnız VA'da hız ayarlı fark 0,49 [−0,37; 1,36].
  - WearGait-PD'de pencere dışı hastaların motor puan farkı kırılgan: 91 hastadan 36'sının herhangi biri çıkınca güven aralığı sıfırı içeriyor.
  - GaitPDB: iki ayak ve dönüşsüz şiddet eğimi 0,47 [−0,19; 1,14]; pencere dışı–içi yaş farkı kohort ayarlı 5,4 yıl [1,6; 9,1]; motor puan farkı 3,5 [0,1; 6,9].
  - Güvenilirlik tek/çift: hasta 0,58, kontrol 0,29; ilk/ikinci yarı 0,41.
