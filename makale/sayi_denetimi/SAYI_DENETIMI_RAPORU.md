# Makale–kod–çıktı sayı denetimi (19 Aralık 2026)

## Ne yapıldı
1. **Envanter** (`envanter.py` → `sayi_envanteri.csv`): `main.tex`, `supplement.tex` ve `ek_e12_e13.tex` içindeki her sayı çıkarıldı. Makrolar (`sonuclar.tex`, `sonuclar_e13.tex`) açıldı, yorumlar atıldı. Toplam **631 sayı**: makalede 383, ekte 248.
2. **Bağımsız yeniden hesap** (`yeniden_hesapla.py` → `yeniden_hesaplanan.csv`, 404 değer):
   - Özet tablolar (`tablo_*.csv`) okunmadı.
   - Her model kişi düzeyindeki dosyalardan yeniden kuruldu:
     - `kisi_cv_tum_e2.csv`, `adim_olaylari.pkl`, `e2_donus_v2.pkl`,
     - `e11_kisi_cv_esik.csv`, `e12_kisi_cv_yontem.csv`,
     - `e13a_olay_hatalari.csv`, `e13b_donus_kayit.csv`, `e13c_kisi_cv.csv`,
     - `e13_ek_yol_cv.csv`, `e14_kisi_hiz_tam.csv`.
   - Bootstrap'lar aynı tohumla (4011, 2000 tekrar) tekrarlandı.
3. **Eşleştirme** (`sayi_denetimi.py` → `sayi_denetimi.csv`):
   - Her sayıya beklenen analiz **elle** atandı; anahtarlar örneklemi de taşır (ör. `sid_ana` = 90 PD, hız+kohort ayarlı).
   - Sayı değerine bakarak otomatik eşleştirme yapılmadı. Böylece doğru görünen bir sayının yanlış analizden ya da yanlış örneklemden gelmesi de yakalanır.
   - Karşılaştırma, metindeki ondalık sayısına göre yuvarlanmış tam değerle yapıldı.
4. **Yöntem sabitleri** (`sabit_denetimi.csv`): makalede yazan 19 ayar kaynak kodda arandı:
   - 20 N, 15 Hz / 4. derece, filtfilt, 5 s, 0,10 s, 100 Hz;
   - 15 adım, 0,02 / 0,05, 3 adım, 0,6 L/v, 1,25, 1,5 / 4 / +1;
   - 25 / 35 m, 2000 / 4011;
   - eşik listesi;
   - E12 pencereleri;
   - WearGait koridorları.

> **Güncelleme (22 Aralık 2026):** E15–E18 eklendikten sonra 1491 satır denetlendi; 1172 eşleşti, uyuşmayan 0. Aşağısı 19 Aralık sürümünün kaydıdır.

## Sonuç

| Durum | Sayı |
|---|---|
| Sonuç sayısı, yeniden hesapla **eşleşti** | 436 (+ sözle yazılmış 3 kontrol) |
| Yöntem sabiti (koddaki değerle eşleşti: 19/19 ayar) | 94 |
| Literatür / veri seti tanımı / tarama | 26 |
| Sonuç olmayan (denklem no, %95, adres, sürüm, "10 puan başına") | 75 |
| **Uyuşmayan (düzeltildi)** | 3 farklı sayı, 5 yerde |

### Bulunan ve düzeltilen hatalar
| Yer | Yazan | Doğru | Neden | Düzeltme |
|---|---|---|---|---|
| Özet, Sonuçlar (satır 174), Tablo 2: hız ayarlı fark GA alt sınırı (`CV_ana`) | 0.30 | **0.29** (tam 0.2948) | Çift yuvarlama: `tablo_e_cekirdek.csv` sayıyı "0.295" metni olarak tutuyor, `sonuc_uret.py` bunu yeniden yuvarlıyordu. Ek Tablo S3 zaten 0.29 diyordu (iki belge çelişiyordu). | `sonuc_uret.py` ana modelleri artık kişi tablosundan tam duyarlıkla kuruyor. |
| Sonuçlar (satır 206): yaş eklenince şiddet eğimi p | 0.004 | **0.003** (tam 0.00349) | Çift yuvarlama (0.00349 → 0.0035 → 0.004). | `main.tex`'te düzeltildi. |
| Ek Tablo S3: eğim yöntemi ortalama tek destek | 0.491 | **0.492** (tam 0.49150) | Tablo 4 ondalık tutuyor; 0.4915 aşağı yuvarlanmış. | `ek_tablolar_e12_e13.py` ortalamayı kişi düzeyinden alıyor. |

Düzeltmelerden sonra yeniden çalıştırıldı: **uyuşmayan sayı 0**. Hiçbir sonuç yön ya da anlamlılık değiştirmedi.

### Yanlış analiz / yanlış örneklem kontrolü
- Her model sayısı n ile birlikte doğrulandı:
  - 164 / 92 / 72 / 90;
  - eşleştirmeli 54 / 42;
  - dışarıdaki 38 (34 yavaş + 4 hızlı);
  - WearGait 185 / 173 / 118 / 129 / 91 / 85 / 57 / 51 / 53.
- Aynı değerin birden çok yerde geçtiği sayılar (ör. 1.28) ayrı ayrı doğru anahtara bağlandı:
  - `CV_ana` hız ayarlı fark 1.28 ile `CV_cop` eşleştirmeli fark 1.28 farklı analizlerdir; ikisi de doğru yerde.
  - Ek Tablo S3'teki 20 N satırı ana modellerle aynıdır.
- Sözle yazılan sayılar da kontrol edildi:
  - "her eşikte" GA sıfırı dışladı: 11/11;
  - şiddet GA'sı "on bir eşiğin beşinde" sıfırı dışladı: 5;
  - "on bir eşik": 11.
- Literatür sayıları:
  - 1344 kayıt = 1142 (`kayitlar_tekil.csv`) + 202 yeni tekil kayıt (`ek_veritabani/birlestir_cikti.txt`); `RAPOR_sistematik_tarama.md` satır 96.
  - Patoz 54/39 ve 1,4 puan: `hucre4_patoz_tekrari.py` içindeki PATOZ sabiti.

### Kaynağı zayıf olan sayılar (artık yeniden üretilebilir)
Aşağıdaki sayıların kaydedilmiş bir betiği yoktu; yalnız çıktı ya da günlük dosyasında duruyordu:
- `hucre6_dogrulama.txt`: yaş eklenmiş eğim 0.96, en etkili 3 kişi çıkarılınca 0.76, Spearman 0.27, M1 + yaş 1.27.
- `DOGRULAMA_GUNLUGU.md` satır 112: `CV_cop` güvenilirliği ICC 0.77 [0.62–0.86].

Hepsi `yeniden_hesapla.py` ile kişi verisinden bağımsız olarak yeniden üretildi ve eşleşti. Bundan sonra bu betik bu sayıların kaynak kodudur.

### Şekiller
- `makale_sekilleri.py` yeniden çalıştırıldı; kendi iç doğrulamaları TAMAM.
- Şekiller kayıtlı kişi düzeyindeki çıktılardan çizildiği için şekil içindeki sayılar yukarıdaki modellerle aynı kaynaktan gelir.
- Şekil başlıklarındaki sayılar (eşik, GA düzeyi) envantere dahildir.

## Dosyalar
- `sayi_envanteri.csv`: her sayı, dosya:satır, bölüm, bağlam.
- `yeniden_hesaplanan.csv`: anahtar, değer, analiz/örneklem, kaynak kod, kaynak çıktı.
- `sayi_denetimi.csv`:
  - yer, sayı, bağlam, beklenen anahtar, analiz, kod, çıktı,
  - yeniden hesaplanan değer, durum, not.
- `sabit_denetimi.csv`: yöntem sabitleri ↔ kod.

Yeniden çalıştırma (`15_Makale/denetim` klasöründe):

```
python envanter.py
python yeniden_hesapla.py
python sayi_denetimi.py
```

## Güncelleme — E15/E16 eklendikten sonra (aynı gün)
- Makale ve eke E15/E16 sayıları girdi. Denetim yeniden çalıştırıldı.
- **763 sayı**:
  - 558 sonuç sayısı + 3 sözle yazılmış kontrol **eşleşti**,
  - 98 yöntem sabiti,
  - 26 literatür,
  - 81 sonuç dışı.
- **Uyuşmayan: 0.**
- Kaynaklar:
  - E15 deterministik ICC'ler olay dosyalarından yeniden hesaplandı.
  - Rastgele dağılım özetleri tekrar düzeyindeki `e15_rastgele_icc.csv`'den.
  - E16 uyum ölçüleri kişi düzeyindeki `e16_kisi_cv.csv`'den (bootstrap aynı tohumla).
- İstisnalar (özet tablodan okundu):
  - ΔICC'nin bootstrap GA'sı;
  - E16 rastgele pencere özetleri (tekrar düzeyi saklanmadı).
- Bu sırada bir çift yuvarlama daha önlendi: aykırı kırpma ICC'si metin çıktısında 0.965 görünüyordu (tam 0.9655 → **0.97**). Değer artık `e15_ozet.csv`'den tam duyarlıkla okunuyor.

## Sayım nasıl yapılıyor (20 Aralık; "763 mü 766 mı?" sorusu)
- Envanter (`sayi_envanteri.csv`) yalnız **rakamla yazılmış** sayıları içerir.
- `sayi_denetimi.csv` bunlara **yazıyla yazılmış 3 sayının** kontrolünü ayrı satır olarak ekler: "eleven thresholds" iki kez, "five of eleven" bir kez.
  - Yani denetim satırı sayısı = envanterdeki sayı sayısı + 3.
- Her satır **tek bir kategoriye** girer; kategoriler örtüşmez.
- 19 Aralık akşamki sürüm için doğru okuma:
  - 763 rakamla yazılmış sayı + 3 yazıyla yazılmış sayı = **766 denetim satırı**.
  - Bunların dağılımı: 558 + 3 sonuç (eşleşti) + 98 sabit + 81 sonuç dışı + 26 literatür = 766.
  - Raporda "763 sayı" yazıp yanına 3 sözlü kontrolü de koyunca toplam 766 çıkıyordu; bu bir sayım hatası değil, eksik açıklamaydı.
- İlk sürümden (commit 2c85660) E15/E16 sürümüne (commit 63f7f7a) eşleşen sonuç sayısı 439'dan (436 + 3) 561'e (558 + 3) çıktı, yani +122:

| Değişiklik | Fark |
|---|---|
| E15 sayıları (Tablo S7, metin) | +27 |
| E16 sayıları (Tablo S8, metin) | +104 |
| Başka bir satırda geçen örneklem büyüklüğü (N) | +1 |
| Özetten çıkarılan ICC sayıları | −2 |
| Sonuçlar'dan çıkarılan ayarsız yürüme yolu CV cümlesi | −8 |
| **Toplam** | **+122** |

## Güncelleme — hakem kontrol listesi (20 Aralık)
Bu turda eklenenler:
- yeni ek analiz `10_Analiz_Genisletilmis/e16b_ek_uyum.py`;
- Ek S3'e yöntem ayrıntıları ve olay paydaları;
- yeni Tablo S9.

| Kategori | Satır |
|---|---|
| Sonuç, yeniden hesaplanan değerle **eşleşti** | 622 + 3 sözle yazılmış = 625 |
| Yöntem sabiti (koddaki değerle eşleşti: 19/19 ayar) | 106 |
| Sonuç dışı | 101 |
| Literatür / tanım | 26 |
| **Toplam denetim satırı** | **858** (855 rakamla yazılmış + 3 yazıyla) |
| **Uyuşmayan** | **0** |

Eşleşen sonuçlardaki artış 561'den 625'e, yani +64:

| Değişiklik | Fark |
|---|---|
| E16b: uyum sınırı GA'ları, orantılı yanlılık, Spearman, oran ölçeği (Tablo S9 ve S3 metni) | +58 |
| E16 olay paydaları (592 video dönüşü, 174 kayıt, 77 kaçan, 581 pencere, 61 fazla) ile S3'teki n = 162 ve ICC 0.87 | +7 |
| Sonuçlar'dan çıkarılan iki ortalama mutlak fark (Tablo S8'de duruyor) | −2 |
| S3 metninde E15 p değeri | +1 |
| **Toplam** | **+64** |

E16b değerleri `yeniden_hesapla.py` içinde kişi düzeyindeki `e16_kisi_cv.csv`'den bağımsız olarak yeniden hesaplandı. Bu turda özet tablodan okunan değer yok.

## Neyin bağımsız yeniden hesaplandığı, neyin hesaplanmadığı (20 Aralık, hakem sorusu)
"0 uyuşmayan" sonucu, her sayının sıfırdan, bağımsız olarak hesaplandığı anlamına gelmez. Sayılar dört düzeyde denetlendi.

**1. Bağımsız yeniden hesaplanan sayılar (çoğunluk)**
- Model, ICC, bootstrap ve Bland–Altman değerleri bu klasördeki `yeniden_hesapla.py` ile, kişi ya da olay düzeyindeki dosyalardan yeniden kuruldu. Kullanılan dosyalar:
  - `kisi_cv_tum_e2.csv`, `adim_olaylari.pkl`, `e2_donus_v2.pkl`,
  - `e11/e12/e13*/e14` kişi tabloları,
  - `e16_kisi_cv.csv`.
- Bu yeniden hesaplamada özet tablolar (`tablo_*.csv`) kullanılmadı.

**2. Yarı bağımsız olanlar**
- E15'in rastgele pencere özetleri (medyan, 2,5–97,5 yüzdelikleri, yüzdelik sıra, p), tekrar düzeyindeki `e15_rastgele_icc.csv`'den yeniden özetlendi.
- Yani 2000 rastgele çekilişin kendisi yeniden çekilmedi; yalnız özetleme bağımsız.

**3. Özet tablodan okunan istisnalar (10 değer)**
Bunlar bağımsız olarak yeniden hesaplanmadı; değerler, analizi yapan kodun kendi tablosundan karşılaştırıldı.
- E15 ΔICC'nin bootstrap güven aralığı: 0,17 ve 0,39. Kaynak `tablo_e15_rastgele_pencere.csv`; makalede Tablo S7 başlığında geçiyor.
- E16 rastgele pencere özetleri, iki görev için ICC medyanı, 2,5 ve 97,5 yüzdelikleri ve OMF medyanı (2 × 4 = 8 değer). Kaynak `tablo_e16_karar.csv`; makalede Tablo S8'de "Random windows" satırları.
- Neden: kişi × tekrar düzeyindeki rastgele CV'ler kaydedilmedi. Bu değerleri bağımsız olarak yeniden üretmek için rastgele pencere analizini ayrı bir kodla yeniden yazmak gerekir.

**4. Ortak girdi**
- Bütün yeniden hesaplamalar, ana iş akışının ürettiği kişi ve olay dosyalarına dayanıyor.
- Ham sinyalden olay çıkarma adımı bu denetimde ikinci bir kodla yeniden yapılmadı. O adımın denetimi ayrı yapıldı: `12_Defter` defteri baştan çalıştırıldı ve 9 tablonun birebir aynı çıktığı görüldü.

**Son çalıştırma (20 Aralık, eşleştirme kuralı ve çıkan kayıtlar eklendikten sonra):**
- Toplam 869 denetim satırı: 866 rakamla + 3 yazıyla yazılmış sayı.
- Dağılım:
  - 634 sonuç eşleşti (önceki 625'e +9 yeni sayı: çıkan 12 kaydın dökümü),
  - 108 yöntem sabiti,
  - 101 sonuç dışı,
  - 26 literatür.
- Uyuşmayan 0. Sabitlerin 19'u da kodla eşleşti.

## Güncelleme — 22 Aralık 2026 (E17 ve metin düzeltmeleri)
- Envantere `ek_e17.tex` ve `sonuclar_e17.tex` eklendi. `yeniden_hesapla.py` içindeki `e17()` bölümü E17 sonuçlarını olay dosyasından ve kişi tablolarından yeniden hesaplar; `tablo_e17_*.csv` okunmaz.
- Satır eşlemeleri yeni `main.tex`'e göre yenilendi.
- Sonuç: 927 eşleşti, 121 yöntem sabiti, 118 sonuç olmayan sayı, 29 literatür/tanım; **uyuşmayan 0**.
- Lord 2011'in n = 50 bilgisi ve model tanımı PubMed özetinden alındı; tam metin okunmadı.
