# E12 — Alternatif olay tespit yöntemleri: önceden kayıtlı plan

Yazıldığı tarih: 19 Aralık 2026. Plan, analiz çalıştırılmadan önce yazıldı ve git ile zaman damgalandı.
Bu analiz ilk analiz planında yoktu. Makalede **"sonradan eklenen duyarlılık analizi" (post hoc)** olarak raporlanır.
Gerekçe: E11, şiddet eğiminin kesinliğinin eşiğe bağlı olduğunu gösterdi (GA'sı 0'ı dışarıda bırakan eşik sayısı: 11'de 5). E11 yalnız tek bir ilkeyi (sabit eşik) denedi. E12'de olay zamanını farklı ilkelerle bulan yöntemler denenecek.

## Sabit kalanlar
Ön işleme ana yöntemle birebir aynıdır: 20 N altı sıfırlanır, 15 Hz 4. derece Butterworth (filtfilt) uygulanır, ilk 5 s atılır. Temaslar önce ana yöntemle (20 N + 0,10 s kalite kuralı) kabaca bulunur. Yöntemler yalnız her temasın **basış (HS) ve kalkış (TO) anını** farklı biçimde yerleştirir. Ölçü sol tek destek süresidir (sağ TO → sonraki sağ HS) ve CV'si alınır (`CV_ana` tanımı, dönüşler dahil).

## Yöntemler
- **Y0 — Sabit eşik (ana yöntem):** F = 20 N geçişi. Kontrol için yeniden hesaplanır.
- **Y1 — Eğim tabanlı:** HS, kaba basış anının ±0,15 s çevresinde dF/dt'nin en büyük olduğu an; TO, kaba kalkış anının ±0,15 s çevresinde dF/dt'nin en küçük (en negatif) olduğu an. Bu yöntem eşikten bağımsız olarak yük alma ve yük bırakma hızının en yüksek olduğu anı kullanır.
- **Y2 — Taban (başlangıç) tabanlı:** HS, kaba basıştan geriye doğru kuvvetin azalmayı bıraktığı ilk örnek (kuvvetin tabana indiği nokta). TO, kaba kalkıştan ileriye doğru kuvvetin azalmayı bıraktığı ilk örnek. Arama en çok 0,20 s ile sınırlıdır. Bu yöntem eşiksiz bir başlangıç ve bitiş tanımıdır.
- **Y3 — Adım başına göreli eşik:** Her temasın kendi tepe kuvvetinin %10'u. HS bu düzeyin ilk aşıldığı an, TO son aşıldığı an; arama kaba sınırların ±0,20 s çevresinde yapılır. Bu, sinyal genliğindeki kişi içi ve kişiler arası farklara uyarlanan bir eşiktir.

Bir aralık için tek destek süresi ≤ 0 ya da > 2 s çıkarsa o aralık atılır; atılan aralık sayısı raporlanır.

## Her yöntemde raporlanacaklar (E11 ile aynı)
1. CV hesaplanabilen kişi sayısı, medyan aralık sayısı ve ortalama tek destek süresi.
2. Grup ortalaması CV (PD, kontrol).
3. Hız eşleştirmeli Welch farkı (1,0–1,3 m/s).
4. M0 ve M1 PD katsayısı (OLS, HC3, `use_t=True`).
5. Şiddet modeli: `CV ~ UPDRS/10 + Speed_01 + C(Study)` (yalnız PD).
6. Yöntemler arası uyum: kişi bazlı CV'de Y0 ile her yöntem arasında ICC(2,1) ve Spearman r; olay zamanlarında Y0'a göre medyan fark (ms).

## Doğrulama (önceden belirlendi)
- Y0 satırı ana sonuçları birebir vermeli: M0 1,98; M1 1,28; şiddet 0,98.
- Beklenen olay zamanı yönleri: Y2'de HS, Y0'dan erken ya da aynı; TO, Y0'dan geç ya da aynı (taban, eşikten aşağıda kalır). Y3'te tepe kuvvetin %10'u genelde 20 N'den yüksek olduğu için HS, Y0'dan geç; TO, Y0'dan erken. Bu yönler kontrol edilir. Tek destek süresinin ortalamasına yön iddiası yapılmaz, çünkü HS ve TO kaymaları birbirini kısmen dengeler.

## Yorum kuralı (önceden)
- Ana sonuç değişmez (Y0, 20 N).
- PD–kontrol farkının yönü dört yöntemde de aynıysa ve hız ayarlı GA'ların çoğu 0'ı dışarıda bırakıyorsa, grup farkı "olay tespit yöntemine dayanıklı" diye yazılır.
- Şiddet eğimi için de aynı kural uygulanır; GA'sı 0'ı kapsayan yöntem varsa olduğu gibi raporlanır.
- Hangi yöntemin "doğru" olduğu bu veriyle söylenemez, çünkü GaitPDB'de referans yoktur. Doğruluk, referanslı ikinci veri setinde (WearGait-PD yürüme yolu) ayrıca test edilir (E13).
