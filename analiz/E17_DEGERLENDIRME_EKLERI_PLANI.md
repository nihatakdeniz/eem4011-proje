# E17 — Değerlendirme sonrası ek analizler (önceden kayıtlı plan)

- **Tarih:** 22 Aralık 2026. Bu dosya, E17 kodu yazılmadan ve çalıştırılmadan önce git'e işlendi.
- **Durum:** Sonradan eklenen (post hoc) analizler. Kaynağı: üç yapay zekâ değerlendirmesi (`16_Degerlendirme_Paketi/5_Gelen_Degerlendirmeler/00_BIRLESIK_RAPOR.md`, A-6, 7, 8, 14, 15, 16).
- Birincil sonuçlar (Hücre 4–6) **değişmez**. E17 yalnız duyarlılık, betimleme ve sınırlılık bilgisi verir.
- Sonucun yönü varsayılmaz; lehimize olmayan sonuç da ekte aynı tabloda yer alır.

## Plan yazılırken zaten bilinenler (dürüstlük notu)
- İki ayak birleşik CV (E9, 23 Ekim planı) önceden çalıştırılmıştı: hız ayarlı fark 1,34 (p = 0,009), şiddet 0,79 (p = 0,034); dönüş ayıklamalı şiddet 0,47 (p = 0,16). E17-A bunu makaleye taşır; yeni olan yalnız sağ tek destek ve iki ayağın CV ortalamasıdır.
- Motor UPDRS'in Holm p değeri (0,027) biliniyordu; eğim ve GA makalede yoktu.
- 0,10 s kuralı olmadan tahminler (2,60 ve 1,83) biliniyordu; gruplara göre etki bilinmiyordu.
- WearGait'te yazılım hızlı 57 kişide eğimin 0,00, herkeste 1,46 olduğu biliniyordu.
- Aralık sayısının dağılımına (yalnız n; sonuçlara değil) eşik seçmek için bakıldı.

## Ortak ayarlar
OLS, HC3, `use_t=True`, kohort (GaitPDB) ya da merkez (WearGait) sabit etkisi. M1: `CV ~ PD + hız + kohort`. Şiddet: `CV ~ UPDRS/10 + hız + kohort` (yalnız PD). Çoklu karşılaştırma düzeltmesi yapılmaz; tablo başlığında "post hoc, düzeltilmemiş" yazılır.

## E17-A — İki ayak
M1 ve şiddet modeli şu ölçülerle: sol tek destek (ana), sağ tek destek, iki ayak aralıkları birleşik (E9), sol ve sağ CV'nin kişi ortalaması. Daha etkilenen taraf GaitPDB'de kayıtlı olmadığı için taraf analizi yapılmaz.

## E17-B — Aralık sayısı (CV kesinliği)
1. Aralık sayısıyla ağırlıklı en küçük kareler (ağırlık = n − 1; HC3).
2. Aralık sayısı eş değişken.
3. Yalnız en az 75 aralığı olan kişiler.
4. Eşit sayı: her kişinin ilk 60 aralığından CV (60'tan az aralığı olan çıkar).
WearGait yürüme yolu CV'si (hız herkes için): (1) ağırlıklı ve (3') en az 10 aralık.

## E17-C — Eş değişkenler
- M1 + yaş + cinsiyet; şiddet + yaş + cinsiyet.
- Tanı × hız etkileşimi (hız örneklem ortalamasında merkezlenir): etkileşim katsayısı, GA, p. Anlamlıysa M1'in tek bir fark verdiği ifadesi yumuşatılır; değilse "saptanmadı" yazılır, "yok" denmez.
- UPDRS × hız etkileşimi (PD).

## E17-D — Motor UPDRS
Şiddet modeli `UPDRSM/10` ile: eğim, GA, ham p (Holm p değişmez). Toplam UPDRS'in motor dışı kısmı (toplam − motor) ayrıca aynı biçimde. Madde düzeyi yok; yürüme maddeleri çıkarılamaz.

## E17-E — 0,10 s kuralının gruplara etkisi
Kural nedeniyle CV'si değişen kişi sayısı (herhangi, > 0,5 puan) ve CV değişiminin medyanı / en büyüğü, PD ve kontrol ayrı; oran farkı Fisher kesin testi. Değişmeyen kişilerde M1 ve şiddet.

## E17-F — Adım döngüsü (stride) süresi CV'si
Sağ ayak basış–basış süreleri (`duruslar` tablosundan ardışık sağ basış zamanları), aynı kişiler. M0, M1, şiddet ve tek destek CV'siyle Spearman. Amaç üstünlük değil, tek destek sonucunun yaygın kullanılan ölçüyle aynı yönde olup olmadığıdır.

## E17-G — WearGait: hız alt grubu
Hız herkes için hesaplanmış şiddet modeli, (i) yazılım hızı olan 57 ve (ii) olmayan 34 hastada ayrı ayrı; UPDRS-III × "yazılım hızı var" etkileşimi. Bu iki alt grubun yaş, hız, UPDRS-III ve CV ortalamaları.
Yorum kuralı: ilişki yalnız (ii)'de görülüyorsa makalede WearGait sonucu "destekleyici ama sağlam değil" diye yazılır ve bu alt grup sonucu ana metinde anılır.

## E17-H — Betimleyici tablolar
- WearGait örneklem akışı: her analiz için n ve kişilerin neden çıktığı.
- GaitPDB ile WearGait karşılaştırması: n, yaş, kadın oranı, hız, şiddet ölçeği ve ortalaması, H&Y, protokol, koridor/yürüme yolu, kişi başı aralık, CV düzeyi.

## Çıktılar
`e17_ekler.py`, `e17_cikti.txt`, `tablo_e17_modeller.csv`, `tablo_e17_diger.csv`; sonuçlar `DOGRULAMA_GUNLUGU.md`'ye. Ek dosyada S4 bölümü. Sayılar `15_Makale/denetim/` ile bağımsız yeniden hesaplanır.
