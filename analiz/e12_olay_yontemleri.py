"""E12 — Alternatif olay tespit yöntemleri (plan: E12_OLAY_YONTEMLERI_PLANI.md, commit 4735cd3).

Y0 sabit 20 N (ana) · Y1 eğim tabanlı · Y2 taban (başlangıç/bitiş) tabanlı · Y3 adım başına tepe kuvvetin %10'u.
1. aşama: kişi × yöntem CV'si → e12_kisi_cv_yontem.csv (varsa veri yeniden okunmaz)
2. aşama: modeller, yöntemler arası uyum → tablo_e12_olay_yontemleri.csv, e12_cikti.txt (tee ile)
Çalıştırma: python e12_olay_yontemleri.py
"""
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from ortak import ATLA, FS, kayit_oku, on_isleme, temas, cv

KISI_DOSYA = "e12_kisi_cv_yontem.csv"
PENCERE_EGIM = int(0.15 * FS)   # ±0,15 s
PENCERE_ARAMA = int(0.20 * FS)  # en çok 0,20 s
ORAN = 0.10
YONTEMLER = ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]


def olaylar(f, basis, kalkis):
    """Her yöntem için (HS dizisi, TO dizisi) örnek numarası; temaslar kaba olarak Y0'dan gelir."""
    n = len(f)
    df = np.gradient(f)
    # tam temas çiftleri (basış, sonraki kalkış)
    ciftler = []
    for b in basis:
        k = kalkis[kalkis > b]
        if len(k):
            ciftler.append((b, k[0]))
    ciftler = np.array(ciftler, dtype=int).reshape(-1, 2)
    sonuc = {"Y0_20N": (basis, kalkis)}
    hs1, to1, hs2, to2, hs3, to3 = [], [], [], [], [], []
    for b, k in ciftler:
        # Y1: eğim
        a, z = max(b - PENCERE_EGIM, 0), min(b + PENCERE_EGIM + 1, n)
        hs1.append(a + int(np.argmax(df[a:z])))
        a, z = max(k - PENCERE_EGIM, 0), min(k + PENCERE_EGIM + 1, n)
        to1.append(a + int(np.argmin(df[a:z])))
        # Y2: taban — geriye/ileriye kuvvet azalmayı bırakana kadar
        i = b
        while i > 0 and b - i < PENCERE_ARAMA and f[i - 1] < f[i]:
            i -= 1
        hs2.append(i)
        j = k
        while j < n - 1 and j - k < PENCERE_ARAMA and f[j + 1] < f[j]:
            j += 1
        to2.append(j)
        # Y3: adım başına tepe kuvvetin %10'u
        tepe = f[b:k].max()
        e = ORAN * tepe
        a, z = max(b - PENCERE_ARAMA, 0), min(k + PENCERE_ARAMA, n)
        ust = np.where(f[a:z] >= e)[0]
        if len(ust):
            hs3.append(a + int(ust[0]))
            to3.append(a + int(ust[-1]) + 1)
        else:
            hs3.append(b)
            to3.append(k)
    sonuc["Y1_egim"] = (np.array(hs1, int), np.array(to1, int))
    sonuc["Y2_taban"] = (np.array(hs2, int), np.array(to2, int))
    sonuc["Y3_tepe10"] = (np.array(hs3, int), np.array(to3, int))
    sonuc["_ciftler"] = ciftler
    return sonuc


def tek_destek(z, hs, to):
    """Sağ TO → sonraki sağ HS süresi (s); ≤0 ya da >2 s olanlar atılır."""
    hs = np.sort(hs)
    sure = []
    for t in np.sort(to):
        s = hs[hs > t]
        if len(s):
            sure.append(z[s[0]] - z[t])
    sure = np.array(sure)
    gecerli = (sure > 0) & (sure <= 2)
    return sure[gecerli], int((~gecerli).sum())


def icc21(x, y):
    """ICC(2,1), iki yöntem (Shrout & Fleiss)."""
    m = np.column_stack([x, y])
    m = m[~np.isnan(m).any(axis=1)]
    n, k = m.shape
    gm = m.mean()
    msr = k * ((m.mean(axis=1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((m.mean(axis=0) - gm) ** 2).sum() / (k - 1)
    sse = ((m - m.mean(axis=1, keepdims=True) - m.mean(axis=0, keepdims=True) + gm) ** 2).sum()
    mse = sse / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


tablo = pd.read_csv("kisi_cv_tum.csv")

# ---------- 1. aşama ----------
if not os.path.exists(KISI_DOSYA):
    satirlar = []
    for i, s in tablo.iterrows():
        d = kayit_oku(s.ID)
        zaman = d[:, 0]
        bas = zaman >= ATLA
        z, f = zaman[bas], on_isleme(d[:, 18])[bas]
        _, basis, kalkis = temas(f)
        ol = olaylar(f, basis, kalkis)
        c = ol["_ciftler"]
        for y in YONTEMLER:
            hs, to = ol[y]
            sure, atilan = tek_destek(z, hs, to)
            satir = {"ID": s.ID, "yontem": y, "n_aralik": len(sure), "atilan": atilan,
                     "ort_s": sure.mean() if len(sure) else np.nan, "CV": cv(sure)}
            if y != "Y0_20N" and len(c):
                satir["HS_fark_ms"] = 1000 * np.median((hs - c[:, 0]) / FS)
                satir["TO_fark_ms"] = 1000 * np.median((to - c[:, 1]) / FS)
            satirlar.append(satir)
        if i % 20 == 0:
            print(f"{i + 1}/{len(tablo)} kişi okundu", flush=True)
    pd.DataFrame(satirlar).to_csv(KISI_DOSYA, index=False)

kisi = pd.read_csv(KISI_DOSYA)

# ---------- 2. aşama ----------
tablo["PD"] = (tablo.Grup == "PD").astype(int)
tablo["UPDRS10"] = tablo.UPDRS / 10


def katsayi(veri, formul, terim):
    m = smf.ols(formul, data=veri).fit(cov_type="HC3", use_t=True)
    alt, ust = m.conf_int().loc[terim]
    return m.params[terim], alt, ust, m.pvalues[terim]


y0 = kisi[kisi.yontem == "Y0_20N"].set_index("ID").CV
sonuc = []
for y in YONTEMLER:
    k = kisi[kisi.yontem == y]
    v = tablo.drop(columns=["n_aralik", "ort_s"]).merge(k[["ID", "n_aralik", "atilan", "ort_s", "CV"]], on="ID").dropna(subset=["CV"])
    es = v[v.Patoz_araliginda]
    pd_e, ko_e = es[es.PD == 1].CV, es[es.PD == 0].CV
    w = stats.ttest_ind(pd_e, ko_e, equal_var=False)
    wa, wu = w.confidence_interval()
    m0 = katsayi(v, "CV ~ PD + C(Study)", "PD")
    m1 = katsayi(v, "CV ~ PD + Speed_01 + C(Study)", "PD")
    pdg = v[(v.PD == 1) & v.UPDRS.notna()]
    sd = katsayi(pdg, "CV ~ UPDRS10 + Speed_01 + C(Study)", "UPDRS10")
    cy = k.set_index("ID").CV.reindex(y0.index)
    sonuc.append({
        "Yöntem": y, "n": len(v), "n PD": int(v.PD.sum()), "Medyan aralık": int(v.n_aralik.median()),
        "Atılan aralık (toplam)": int(k.atilan.sum()), "Ort. tek destek (s)": v.ort_s.mean(),
        "HS farkı medyan (ms)": k.HS_fark_ms.median() if "HS_fark_ms" in k else np.nan,
        "TO farkı medyan (ms)": k.TO_fark_ms.median() if "TO_fark_ms" in k else np.nan,
        "CV PD": v[v.PD == 1].CV.mean(), "CV kontrol": v[v.PD == 0].CV.mean(),
        "Eşleştirmeli fark": pd_e.mean() - ko_e.mean(), "E alt": wa, "E üst": wu, "E p": w.pvalue,
        "M0": m0[0], "M0 alt": m0[1], "M0 üst": m0[2], "M0 p": m0[3],
        "M1": m1[0], "M1 alt": m1[1], "M1 üst": m1[2], "M1 p": m1[3],
        "Şiddet": sd[0], "Ş alt": sd[1], "Ş üst": sd[2], "Ş p": sd[3], "n şiddet": len(pdg),
        "ICC(2,1) Y0 ile": icc21(y0.values, cy.values),
        "Spearman Y0 ile": stats.spearmanr(y0.values, cy.values, nan_policy="omit")[0],
    })
s = pd.DataFrame(sonuc)
s.round(4).to_csv("tablo_e12_olay_yontemleri.csv", index=False)

print("E12 — yöntem başına özet (CV yüzde puanı; [HC3 ya da Welch %95 GA])")
for _, r in s.iterrows():
    print(f"{r['Yöntem']:>10} n={r.n} aralık={r['Medyan aralık']} atılan={r['Atılan aralık (toplam)']} "
          f"ort={r['Ort. tek destek (s)']:.3f}s HSfark={r['HS farkı medyan (ms)']:.0f}ms TOfark={r['TO farkı medyan (ms)']:.0f}ms\n"
          f"           CV PD {r['CV PD']:.2f} K {r['CV kontrol']:.2f} | Eşl {r['Eşleştirmeli fark']:.2f} [{r['E alt']:.2f};{r['E üst']:.2f}] p={r['E p']:.3g} | "
          f"M0 {r.M0:.2f} [{r['M0 alt']:.2f};{r['M0 üst']:.2f}] p={r['M0 p']:.3g} | "
          f"M1 {r.M1:.2f} [{r['M1 alt']:.2f};{r['M1 üst']:.2f}] p={r['M1 p']:.3g} | "
          f"Şiddet {r['Şiddet']:.2f} [{r['Ş alt']:.2f};{r['Ş üst']:.2f}] p={r['Ş p']:.3g} (n={r['n şiddet']}) | "
          f"ICC {r['ICC(2,1) Y0 ile']:.3f} rho {r['Spearman Y0 ile']:.3f}")

print("\nDoğrulama (önceden belirlenen):")
a = s.set_index("Yöntem")
bul = tuple(round(a.loc["Y0_20N", c], 2) for c in ["M0", "M1", "Şiddet"])
print(f"  Y0: beklenen (1.98, 1.28, 0.98), bulunan {bul} → {'TAMAM' if bul == (1.98, 1.28, 0.98) else 'FARKLI'}")
fark = np.nanmax(np.abs(y0 - tablo.set_index("ID").CV_ana.reindex(y0.index)))
print(f"  Y0 kişi bazlı CV ile CV_ana en büyük fark: {fark:.2e}")
print(f"  Y2 HS ≤ 0 ms ve TO ≥ 0 ms: {a.loc['Y2_taban', 'HS farkı medyan (ms)'] <= 0 and a.loc['Y2_taban', 'TO farkı medyan (ms)'] >= 0}")
print(f"  Y3 HS ≥ 0 ms ve TO ≤ 0 ms: {a.loc['Y3_tepe10', 'HS farkı medyan (ms)'] >= 0 and a.loc['Y3_tepe10', 'TO farkı medyan (ms)'] <= 0}")
print("  PD–kontrol farkı (M0, M1, eşleştirmeli) tüm yöntemlerde pozitif:", bool((s[["M0", "M1", "Eşleştirmeli fark"]] > 0).all().all()))
print("  M1 GA'sı 0'ı dışarıda bırakan yöntem:", int((s["M1 alt"] > 0).sum()), "/", len(s))
print("  Şiddet eğimi tüm yöntemlerde pozitif:", bool((s["Şiddet"] > 0).all()))
print("  Şiddet GA'sı 0'ı dışarıda bırakan yöntem:", int((s["Ş alt"] > 0).sum()), "/", len(s))
print("\nKaydedildi: e12_kisi_cv_yontem.csv, tablo_e12_olay_yontemleri.csv")
