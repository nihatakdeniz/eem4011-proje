# E14 — WearGait-PD'de yürüme hızının ham yürüme yolu verisinden hesaplanması: önceden kayıtlı plan

**Yazılış:** 19 Aralık 2026. Plan, hesaplanan hızla hiçbir model kurulmadan önce yazıldı ve git'e kaydedildi.

**Gerekçe.** E13c'de hız ayarlı modeller yalnız 118–129 kişiyle kurulabildi. PKMAS özet tablosunda 56 kişinin SelfPace satırı yok. Ancak her kayıtta ham yürüme yolu sütunları var:
- `Walkway_X`: basılan hücrelerin uzunlamasına konumu, 0–383 hücre.
- `WalkwayFoot`: hücrenin hangi ayağa ait olduğu (L/R/Other).

Yürüme yolu 16 ft = 487,7 cm ve 384 hücre olduğundan hücre aralığı 1,27 cm'dir. Planlamadan önce yalnız bir kaydın (WHC003) değer aralıklarına bakıldı.

Bu da sonradan eklenen bir analizdir.

## Hız hesabı (SelfPace)
1. **Ayak temasları.** Her ayak için temas, `L/R Foot Contact` sütununun 1 olduğu kesintisiz bölümdür.
   - Temas merkezi: bu süre boyunca o ayağa ait (`WalkwayFoot == L/R`) hücrelerin X ortalaması.
   - Temas zamanı: bölümün orta noktası.
   - En az 10 örnek (0,10 s) sürmeyen temaslar atılır.
2. **Geçişler.** Temaslar zamana göre sıralanır. Ardışık iki temas arasında ≤ 1,5 s varsa ve X aynı yönde ilerliyorsa, temaslar aynı geçişe aittir. Dönüşte yön değişir; orada yeni geçiş başlar.
3. **Geçiş hızı.** (son merkez − ilk merkez) × 1,27 cm / (son zaman − ilk zaman). En az 3 teması olan geçişler kullanılır.
4. **Kişi hızı.** Geçerli geçişlerin hızlarının ortalaması (m/s). Hız 0,2–2,5 m/s dışında kalırsa geçersiz sayılır.

## Doğrulama (önceden ölçüt)
- Hem PKMAS hızı hem hesaplanan hızı olan kişilerde Pearson r ve ICC(2,1) hesaplanır.
- **Ölçüt:** r ≥ 0,90 ve ICC ≥ 0,85 ise hesaplanan hız kullanılır.
- Ölçüt karşılanmazsa E14 modelleri yalnız "başarısız doğrulama" olarak raporlanır. Bu durumda E13c sonuçları geçerli kalır.
- Ortalama fark (Bland–Altman) da raporlanır.

## Modeller (ölçüt karşılanırsa)
- Hız değişkeni:
  - **Birincil `Hiz_tam`:** PKMAS hızı varsa o, yoksa hesaplanan hız.
  - **Duyarlılık `Hiz_ham`:** herkes için hesaplanan hız.
- Ölçüler: `CV_yol` (yürüme yolu CV'si; E13 ek ile aynı) ve `CV_ana` (tabanlık).
- E13c ile aynı modeller: OLS, HC3, `use_t=True`; Site terimi.
  - PD–kontrol: `CV ~ PD + Hiz + C(Site)` ve `+ Yas`.
  - Şiddet (yalnız PD): `CV ~ U3_10 + Hiz + C(Site)` ve `+ Yas`.
- Seçim yanlılığı: `Hiz_tam` 1,0–1,3 m/s dışında kalan PD hastalarında yaş ve MDS-UPDRS III (Site ayarlı; yaş ayarlı ek model).
- Kişi düzeyinde bootstrap (2000 tekrar, tohum 4011): şiddet katsayısı ve PD katsayısı için.

**Tekrar ölçütü:** E13 planındakiyle aynı. Katsayı pozitifse ve %95 GA 0'ı dışarıda bırakıyorsa "tekrarlandı". Pozitif ama GA 0'ı kapsıyorsa "yön tutarlı, kesinlik yetersiz". Negatifse "tekrarlanmadı". Sonuç ne olursa olsun raporlanır.
