# E18 planı — ikinci değerlendirme turu (22 Aralık 2026)

Bu plan, 4 Claude alt ajanının (istatistik, biyomekanik/kod, editör, literatür) düzeltilmiş makaleyi okumasından sonra ve E18 kodu yazılmadan önce kaydedildi. Ana sonuçların hepsi biliniyordu; analizlerin tamamı **sonradan eklenmiş (post hoc)** sayılır. Hiçbiri birincil analizin yerine geçmez. İstatistikçi ajan C1–C3'teki bazı sayıları kendi denetiminde hesaplayıp bildirdi; bu değerler plan yazılırken biliniyordu.

## A — 20 N altı sıfırlama olmadan eşik ve olay yöntemi (GaitPDB)
Neden: ana ön işleme 20 N altını süzgeçten önce sıfırlıyor. Bu yüzden 10 N, 15 N ve çoğu kişide vücut ağırlığının %2,5'i eşikleri ile "taban" yöntemi 20 N'den bağımsız değil.
- E11'in 11 eşiği ve E12'nin 4 yöntemi, sıfırlama adımı çıkarılarak (süzgeç, 5 s atma, 0,10 s kuralı aynı) yeniden hesaplanır.
- Rapor: M1 PD farkı ve şiddet eğimi, HC3 GA; GA'sı sıfırı dışlayan eşik/yöntem sayısı. Aralık bulunamayan kişi varsa n yazılır.

## B — Dönüş doğrulaması: herkes için ölçülmüş hız (WearGait-PD)
Neden: E13b ve E16'da yazılım hızı olmayan kişilere tanı grubunun ortanca hızı verilmişti (yalnız dönüş tespitindeki tepe aralığı için). Ek dosyadaki "hiçbir hız tahmin edilmedi" cümlesi bu yüzden yanlış.
- E13b (eşik 1,25) ve E16 (algoritma ile video referanslı CV: ICC, yanlılık, uyum sınırları) `Hiz_tam` (E14, ham yürüme yolundan) ile yinelenir. Rastgele pencere kısmı yinelenmez.
- Karar ölçütü değişmez: ICC alt sınırı ≥ 0,75; yanlılık GA'sı sıfırı içerir ya da |yanlılık| < 0,5; algoritma ortalama mutlak farkı, ayıklama yapılmamasına göre küçük.

## C — Metin için eksik kalan sayılar (yeni model değil, var olanların tam raporu)
1. Pencere dışı/içi PD CV farkı: kohort ayarlı; kohort + hız ayarlı; kohort + yaş ayarlı.
2. WearGait şiddet eğimi: en etkili kişiler tek tek çıkarıldığında.
3. İkincil şiddet testlerinde planlanan üçlü Holm düzeltmesi (motor UPDRS, H&Y, dönüş ayıklamalı CV).
4. Dönüş sayısı uyumu, beklenen değer yuvarlanmadan ve aşağı yuvarlanarak.
5. İlk dönüş ayıklama ölçüsünün (3-MAD, `CV_donus_ayikli`) M1 ve şiddet tahminleri: ek dosyada raporlanacak.
6. PD × hız etkileşiminin 0,8 ve 1,2 m/s'deki PD–kontrol farkı; 1,0 ve 0,8 m/s altındaki kişi sayıları.
