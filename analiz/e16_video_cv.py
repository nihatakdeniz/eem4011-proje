"""E16 — WearGait-PD: video referanslı CV karşılaştırması (plan: E15_E16_DONUS_PLANI.md, commit df1bdb0).
Sınıflama başarısı (olay düzeyi kaçan/fazla) ve CV ölçüm uyumu ayrı raporlanır.
E13 fonksiyonları e13_analiz.py'den aynen alınır (ana akış çalıştırılmadan)."""
import glob
import os
import re
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

_kaynak = open("e13_analiz.py", encoding="utf-8").read().split("# ---------------------------------------------------------------- ana akış")[0]
E = {}
exec(_kaynak, E)
kayit_isle, araliklar, etiket_payi, klinik, e2b, cv, KORIDOR, KOK = (E[a] for a in
    ["kayit_isle", "araliklar", "etiket_payi", "klinik", "e2b", "cv", "KORIDOR", "KOK"])
e2b.ESIK = 1.25
R_RAND, B = 500, 2000
rng = np.random.default_rng(4011)


def ortusur(bas, son, pencereler):
    m = np.zeros(len(bas), bool)
    for a, b in pencereler:
        m |= (bas < b) & (son > a)
    return m


def cv10(x):
    return cv(x) if len(x) >= 10 else np.nan


k, _ = klinik()
dosyalar = sorted(glob.glob(os.path.join(KOK, "cikti", "*.npz")))
kisi, rand = [], {}
for yol in dosyalar:
    ad = os.path.basename(yol).replace(".npz", "")
    kim = re.sub(r"\s*\(control\)", "", ad.split("_")[0]).strip()
    gorev = ad.split("_", 1)[1]
    s = kayit_isle(yol)
    sat = k[k.ID == kim]
    hiz = sat.Hiz.iloc[0] if len(sat) and pd.notna(sat.Hiz.iloc[0]) else np.nan
    grup_pd = int(sat.PD.iloc[0]) if len(sat) else np.nan
    d = s["duruslar"]
    d = d[d.etiket != "Standing"].reset_index(drop=True)
    ar0 = araliklar(s, "Y0_20N")
    if not (len(d) > 10 and len(ar0)):
        continue
    # E13 ile aynı hız kuralı (pencereler E13b/CV_kuvvet ile birebir aynı olsun)
    h_use = hiz if pd.notna(hiz) else (k.loc[k.PD == grup_pd, "Hiz"].median() if not np.isnan(grup_pd) else k.Hiz.median())
    p = [(a_, b_) for a_, b_, _ in e2b.donusler(d, h_use, KORIDOR[gorev])]
    ayakta = np.array([etiket_payi(s, a, b, "Standing") > 0.5 for a, b, _, _ in ar0])
    vid_herhangi = np.array([etiket_payi(s, a, b, "Turn") > 0 for a, b, _, _ in ar0])
    vid_yari = np.array([etiket_payi(s, a, b, "Turn") > 0.5 for a, b, _, _ in ar0])
    taban = ~ayakta
    bas, son, sure = ar0[:, 2], ar0[:, 2] + ar0[:, 3], ar0[:, 3]
    alg = ortusur(bas, son, p)
    # video dönüş bölümleri (ardışık 'Turn' örnekleri)
    et, t = s["etiket"], s["t"]
    tr = np.r_[0, (et == "Turn").astype(int), 0]
    sinir = np.flatnonzero(np.diff(tr))
    bolum = [(t[a], t[b - 1]) for a, b in zip(sinir[::2], sinir[1::2])]
    bulunan = [any(a < pb and b > pa for pa, pb in p) for a, b in bolum]
    fazla = [not any(a < vb and b > va for va, vb in bolum) for a, b in p]
    satir = {"ID": kim, "gorev": gorev, "n_taban": int(taban.sum()),
             "CV_tum": cv10(sure[taban]), "CV_vid": cv10(sure[taban & ~vid_herhangi]), "CV_vid50": cv10(sure[taban & ~vid_yari]),
             "CV_alg": cv10(sure[taban & ~alg]), "CV_birlesim": cv10(sure[taban & ~alg & ~vid_herhangi]),
             "CV_kesisim": cv10(sure[taban & ~(alg & vid_herhangi)]),
             "n_vid_sil": int((taban & vid_herhangi).sum()), "n_alg_sil": int((taban & alg).sum()),
             "n_bolum": len(bolum), "n_kacan": int(len(bolum) - sum(bulunan)), "n_pencere": len(p), "n_fazla": int(sum(fazla))}
    # rastgele pencereler: aynı sayı ve genişlik, taban aralıklarının kapsadığı süre içinde, örtüşmesiz
    rr = np.full(R_RAND, np.nan)
    if taban.sum() and len(p):
        w = np.array([b - a for a, b in p])
        T0, T1 = bas[taban].min(), son[taban].max()
        for r in range(R_RAND):
            for _ in range(1000):
                a0 = T0 + rng.random(len(w)) * np.maximum(T1 - T0 - w, 0)
                o = np.argsort(a0)
                if np.all(a0[o][1:] >= (a0 + w)[o][:-1]):
                    break
            rr[r] = cv10(sure[taban & ~ortusur(bas, son, list(zip(a0, a0 + w)))])
    elif taban.sum():
        rr[:] = satir["CV_tum"]
    rand[(kim, gorev)] = rr
    kisi.append(satir)
kisi = pd.DataFrame(kisi)
kisi.to_csv("e16_kisi_cv.csv", index=False)


def icc21(x, y):
    Y = np.c_[x, y]
    n, kk = Y.shape
    gm = Y.mean()
    msr = kk * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((Y.mean(0) - gm) ** 2).sum() / (kk - 1)
    mse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum() / ((n - 1) * (kk - 1))
    return (msr - mse) / (msr + (kk - 1) * mse + kk * (msc - mse) / n)


def uyum(x, ref, etiket, ids):
    x, ref = np.asarray(x), np.asarray(ref)
    f = x - ref
    n = len(f)
    rb = np.random.default_rng(4011)
    bs = []
    for _ in range(B):
        ix = rb.integers(0, n, n)
        bs.append((icc21(x[ix], ref[ix]), f[ix].mean(), np.abs(f[ix]).mean()))
    bs = np.array(bs)
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    egim = stats.linregress((x + ref) / 2, f)
    buyuk = np.argsort(-np.abs(f))[:5]
    return {"Karşılaştırma": etiket, "n": n, "ICC": icc21(x, ref), "ICC alt": lo[0], "ICC üst": hi[0],
            "Yanlılık": f.mean(), "Yanlılık alt": lo[1], "Yanlılık üst": hi[1],
            "UyS alt": f.mean() - 1.96 * f.std(ddof=1), "UyS üst": f.mean() + 1.96 * f.std(ddof=1),
            "Orantılı yanlılık eğimi": egim.slope, "Orantılı p": egim.pvalue,
            "OMF": np.abs(f).mean(), "OMF alt": lo[2], "OMF üst": hi[2],
            "Medyan fark": np.median(f), "Ç1": np.percentile(f, 25), "Ç3": np.percentile(f, 75),
            "%5": np.percentile(f, 5), "%95": np.percentile(f, 95),
            "|fark|≤1 (%)": 100 * np.mean(np.abs(f) <= 1), "|fark|≤2 (%)": 100 * np.mean(np.abs(f) <= 2),
            "En büyük 5": "; ".join(f"{ids[i]} {f[i]:+.2f}" for i in buyuk)}


pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 60)
tablo, kf = [], []
for gorev in ["SelfPace", "SelfPace_matTURN"]:
    for ref in ["CV_vid", "CV_vid50"]:
        v = kisi[kisi.gorev == gorev].dropna(subset=["CV_tum", "CV_alg", ref]).reset_index(drop=True)
        cikan = int((kisi.gorev == gorev).sum() - len(v))
        ids = v.ID.tolist()
        print(f"\n=== {gorev} — referans {ref} (n = {len(v)}; <10 aralık nedeniyle çıkan {cikan}) ===")
        for x, ad in [("CV_alg", "algoritma"), ("CV_tum", "ayıklama yok"), ("CV_birlesim", "alg ∪ video (kaçanlar düzeltilmiş)"),
                      ("CV_kesisim", "alg ∩ video (fazlalar düzeltilmiş)")]:
            vv = v.dropna(subset=[x])
            u = uyum(vv[x], vv[ref], f"{ad} vs {ref}", vv.ID.tolist())
            tablo.append({"Görev": gorev, "Referans": ref, **u})
        # ΔOMF (algoritma − ayıklama yok), eşli bootstrap
        fa, ft = np.abs(v.CV_alg - v[ref]).to_numpy(), np.abs(v.CV_tum - v[ref]).to_numpy()
        rb = np.random.default_rng(4011)
        dd = [(fa[ix] - ft[ix]).mean() for ix in (rb.integers(0, len(v), len(v)) for _ in range(B))]
        d_lo, d_hi = np.percentile(dd, [2.5, 97.5])
        # rastgele pencere dağılımı
        Rm = np.array([rand[(i, gorev)] for i in ids])
        omf_r = np.nanmean(np.abs(Rm - v[ref].to_numpy()[:, None]), axis=0)
        icc_r = np.array([icc21(Rm[:, r][~np.isnan(Rm[:, r])], v[ref].to_numpy()[~np.isnan(Rm[:, r])]) for r in range(R_RAND)])
        u_alg = [r for r in tablo if r["Görev"] == gorev and r["Referans"] == ref][0]
        ozet = {"Görev": gorev, "Referans": ref, "n": len(v), "ΔOMF (alg − yok)": fa.mean() - ft.mean(), "ΔOMF alt": d_lo, "ΔOMF üst": d_hi,
                "Rastgele OMF medyan": np.median(omf_r), "Rastgele OMF %2,5": np.percentile(omf_r, 2.5), "Rastgele OMF %97,5": np.percentile(omf_r, 97.5),
                "Alg OMF rastgele yüzdelik (küçük iyi)": 100 * np.mean(omf_r < u_alg["OMF"]),
                "Rastgele ICC medyan": np.median(icc_r), "Rastgele ICC %2,5": np.percentile(icc_r, 2.5), "Rastgele ICC %97,5": np.percentile(icc_r, 97.5),
                "Alg ICC rastgele yüzdelik": 100 * np.mean(icc_r < u_alg["ICC"]),
                "Ölçüt ICC alt ≥ 0,75": u_alg["ICC alt"] >= 0.75, "Ölçüt ΔOMF GA < 0": d_hi < 0,
                "Ölçüt yanlılık": (u_alg["Yanlılık alt"] <= 0 <= u_alg["Yanlılık üst"]) or abs(u_alg["Yanlılık"]) < 0.5}
        ozet["KABUL EDİLEBİLİR UYUM"] = bool(ozet["Ölçüt ICC alt ≥ 0,75"] and ozet["Ölçüt ΔOMF GA < 0"] and ozet["Ölçüt yanlılık"])
        kf.append(ozet)
        print(pd.DataFrame([r for r in tablo if r["Görev"] == gorev and r["Referans"] == ref]).drop(columns=["Görev", "Referans"]).round(3).to_string(index=False))
        print(pd.Series(ozet).to_string())
tablo = pd.DataFrame(tablo)
tablo.to_csv("tablo_e16_cv_uyumu.csv", index=False)
pd.DataFrame(kf).to_csv("tablo_e16_karar.csv", index=False)

# ---------------- sınıflama: olay düzeyi kaçan / fazla (CV'den ayrı)
print("\n=== Olay düzeyi sınıflama (video dönüş bölümü ↔ algoritma penceresi) ===")
kc = []
for gorev, v in kisi.groupby("gorev"):
    kc.append({"Görev": gorev, "Kayıt": len(v), "Video bölüm": int(v.n_bolum.sum()), "Kaçan": int(v.n_kacan.sum()),
               "Olay duyarlılığı": 1 - v.n_kacan.sum() / v.n_bolum.sum(), "Pencere": int(v.n_pencere.sum()),
               "Fazla pencere": int(v.n_fazla.sum()), "Fazla oranı": v.n_fazla.sum() / v.n_pencere.sum(),
               "Kayıt başı kaçan (ort)": v.n_kacan.mean(), "Kayıt başı fazla (ort)": v.n_fazla.mean(),
               "Kaçanı olan kayıt %": 100 * (v.n_kacan > 0).mean(), "Fazlası olan kayıt %": 100 * (v.n_fazla > 0).mean()})
    vv = v.dropna(subset=["CV_alg", "CV_vid"])
    hata = vv.CV_alg - vv.CV_vid
    r1, p1 = stats.spearmanr(hata, vv.n_kacan)
    r2, p2 = stats.spearmanr(hata, vv.n_fazla)
    kc[-1].update({"Spearman hata–kaçan": r1, "p kaçan": p1, "Spearman hata–fazla": r2, "p fazla": p2})
kc = pd.DataFrame(kc)
print(kc.round(3).T.to_string())
kc.to_csv("tablo_e16_kacan_fazla.csv", index=False)

# ---------------- ikincil: iki ölçüyle model tahminleri (betimsel)
print("\n=== İkincil: CV_alg ve CV_vid ile model tahminleri (SelfPace; hız Hiz_tam + site) ===")
hz = pd.read_csv("e14_kisi_hiz_tam.csv")[["ID", "Hiz_tam"]]
v = kisi[kisi.gorev == "SelfPace"].merge(k[["ID", "PD", "Yas", "UPDRS3", "Site"]], on="ID").merge(hz, on="ID", how="left")
v["U3_10"] = v.UPDRS3 / 10
v = v.dropna(subset=["CV_alg", "CV_vid", "Hiz_tam"])
for olcu in ["CV_vid", "CV_alg", "CV_tum"]:
    for ad, f, terim, veri in [("PD–kontrol", f"{olcu} ~ PD + Hiz_tam + C(Site)", "PD", v),
                               ("Şiddet", f"{olcu} ~ U3_10 + Hiz_tam + C(Site)", "U3_10", v[v.PD == 1].dropna(subset=["U3_10"]))]:
        m = smf.ols(f, data=veri).fit(cov_type="HC3", use_t=True)
        a, b = m.conf_int().loc[terim]
        print(f"  {olcu:7s} {ad:10s} {m.params[terim]:6.2f} [{a:6.2f}; {b:6.2f}] p={m.pvalues[terim]:.3g} n={int(m.nobs)}")
print(f"\nDoğrulama: CV_alg, E13c CV_kuvvet ile aynı olmalı (SelfPace): ", end="")
e13 = pd.read_csv("e13c_kisi_cv.csv")[["ID", "CV_kuvvet"]].merge(kisi[kisi.gorev == "SelfPace"][["ID", "CV_alg"]], on="ID").dropna()
print(f"en büyük mutlak fark {np.abs(e13.CV_kuvvet - e13.CV_alg).max():.2e} (n={len(e13)})")
