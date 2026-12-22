"""E13 — WearGait-PD: (a) olay doğruluğu, (b) dönüş tespiti doğrulaması, (c) dış tekrar.
Plan: E13_WEARGAIT_PLANI.md (commit a05aca5). Girdi: ../WearGaitPD_veri/cikti/*.npz (e13_cikar.py) ve ham/ tabloları.
Çalıştırma: python e13_analiz.py > e13_cikti.txt
"""
import os
import re
import glob
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from ortak import on_isleme, temas, cv, FS
import e2b_donus_tespiti_v2 as e2b

# E12 olay yöntemleri (aynı kod; e12 dosyasının analiz kısmı çalıştırılmadan alınır)
_kaynak = open("e12_olay_yontemleri.py", encoding="utf-8").read().split("tablo = pd.read_csv")[0]
_ad = {}
exec(_kaynak, _ad)
olaylar, YONTEMLER = _ad["olaylar"], _ad["YONTEMLER"]

KOK = os.path.join("..", "WearGaitPD_veri")
TOHUM, B = 4011, 2000
KORIDOR = {"SelfPace": 26 * 0.3048, "SelfPace_matTURN": 16 * 0.3048}
e2b.ESIK = 1.25


# ---------------------------------------------------------------- klinik
def puan(x):
    m = re.match(r"^\s*([0-4])(\D|$)", str(x))
    return float(m.group(1)) if m else np.nan


def klinik():
    pdk = pd.read_csv(os.path.join(KOK, "ham", "PD - Demographic+Clinical - datasetV1.csv"), header=None)
    lab = pdk.iloc[1].astype(str).tolist()
    v = pdk.iloc[2:].reset_index(drop=True)
    v.columns = lab
    iii = [c for c in lab if c.startswith("MDSUPDRS_3")]
    i12 = [c for c in lab if c.startswith("MDSUPDRS_1") or c.startswith("MDSUPDRS_2")]
    p3 = v[iii].map(puan)
    p12 = v[i12].map(puan)
    pdt = pd.DataFrame({
        "ID": v["Subject ID"].astype(str).str.strip(), "PD": 1,
        "Yas": pd.to_numeric(v["Age (years)"], errors="coerce"),
        "Kadin": (v["Sex"].astype(str).str.strip().str.lower() == "female").astype(int),
        "HY": pd.to_numeric(v["Modified Hoehn & Yahr Score"], errors="coerce"),
        "UPDRS3": p3.sum(axis=1, min_count=len(iii)).where(p3.notna().all(axis=1)),
        "UPDRS123": (p3.sum(axis=1) + p12.sum(axis=1)).where(p3.notna().all(axis=1) & p12.notna().all(axis=1)),
        "n_III_madde": len(iii),
    })
    ko = pd.read_csv(os.path.join(KOK, "ham", "CONTROLS - Demographic+Clinical - datasetV1.csv"), header=None)
    lab = ko.iloc[1].astype(str).tolist()
    w = ko.iloc[2:].reset_index(drop=True)
    w.columns = lab
    kot = pd.DataFrame({
        "ID": w["Subject ID"].astype(str).str.strip(), "PD": 0,
        "Yas": pd.to_numeric(w["Age"], errors="coerce"),
        "Kadin": (w["Sex"].astype(str).str.strip().str.lower() == "female").astype(int),
    })
    k = pd.concat([pdt, kot], ignore_index=True)
    k = k[k.ID.str.match(r"^[A-Z]+\d+$")]
    pk = pd.read_csv(os.path.join(KOK, "ham", "PKMAS Walkway Gait Metrics - HP+SP.csv"))
    pk = pk[pk.Task.astype(str).str.strip() == "SelfPace"]
    hiz = pk.groupby(pk["Participant ID"].astype(str).str.strip())["Velocity (cm./sec.)"].mean() / 100
    k["Hiz"] = k.ID.map(hiz)
    k["Site"] = k.ID.str.extract(r"^([A-Z]+)")[0].replace({"WPD": "VA", "WHC": "VA", "NLS": "JHOC", "HC": "Bayview"})
    return k, len(iii)


# ---------------------------------------------------------------- sinyal
def parcalar(x, en_cok=5):
    """En çok 5 örneklik NaN boşluklarını doldurur; uzun boşluklarda böler. (başlangıç, bitiş) listesi."""
    x = pd.Series(x).interpolate(limit=en_cok, limit_area="inside").to_numpy()
    gecerli = ~np.isnan(x)
    sinir = np.flatnonzero(np.diff(np.r_[0, gecerli.astype(int), 0]))
    return x, [(a, b) for a, b in zip(sinir[::2], sinir[1::2]) if b - a > 30]


def kayit_isle(yol):
    z = np.load(yol, allow_pickle=False)
    t, et = z["t"], z["etiket"]
    sonuc = {"t": t, "etiket": et, "yol_R": z["yol_R"], "yol_L": z["yol_L"]}
    FR, pr = parcalar(z["F_R"])
    FL, pl = parcalar(z["F_L"])
    sonuc["F_R_ham"] = FR
    # her yöntem için global HS/TO (sağ ayak), parça içi
    ev = {y: ([], []) for y in YONTEMLER}
    for a, b in pr:
        f = on_isleme(FR[a:b])
        _, bs, ks = temas(f)
        ol = olaylar(f, bs, ks)
        for y in YONTEMLER:
            hs, to = ol[y]
            ev[y][0].append(np.asarray(hs) + a)
            ev[y][1].append(np.asarray(to) + a)
    sonuc["ev"] = {y: (np.concatenate(ev[y][0]) if ev[y][0] else np.array([], int),
                       np.concatenate(ev[y][1]) if ev[y][1] else np.array([], int)) for y in YONTEMLER}
    sonuc["parca_R"] = pr
    # duruş fazları (iki ayak, Y0) — dönüş tespiti için
    dur = []
    for ayak, F, pp, cop in [("sag", FR, pr, z["cop_R"]), ("sol", FL, pl, z["cop_L"])]:
        cop = np.asarray(cop, float)
        for a, b in pp:
            f = on_isleme(F[a:b])
            _, bs, ks = temas(f)
            for h in bs:
                k = ks[ks > h]
                if not len(k):
                    break
                k = k[0]
                dur.append((ayak, t[a + h], (k - h) / FS, np.nanmean(cop[a + h:a + k]), et[a + h]))
    d = pd.DataFrame(dur, columns=["ayak", "bas_t", "durus_s", "cop", "etiket"])
    for ayak in ["sag", "sol"]:
        m = d.ayak == ayak
        c = d.loc[m, "cop"]
        iqr = c.quantile(.75) - c.quantile(.25)
        d.loc[m, "lat_cop"] = (c - c.median()) / (iqr if iqr > 0 else 1)
    sonuc["duruslar"] = d.sort_values("bas_t").reset_index(drop=True)
    return sonuc


def araliklar(s, y):
    """Sol tek destek aralıkları (sağ TO → sonraki sağ HS), aynı parça içinde; ≤0 ya da >2 s atılır."""
    hs, to = s["ev"][y]
    t = s["t"]
    out = []
    for a, b in s["parca_R"]:
        h = np.sort(hs[(hs >= a) & (hs < b)])
        for o in np.sort(to[(to >= a) & (to < b)]):
            sonra = h[h > o]
            if len(sonra):
                sure = (sonra[0] - o) / FS
                if 0 < sure <= 2:
                    out.append((o, sonra[0], t[o], sure))
    return np.array(out).reshape(-1, 4)


def etiket_payi(s, i0, i1, ad):
    return np.mean(s["etiket"][int(i0):int(i1) + 1] == ad)


# ---------------------------------------------------------------- E13a
def yol_tek_destek(s):
    """Yürüme yolu referansı: sağ ayak yol temasında 1→0 (TO) ile sonraki 0→1 (HS); bu sürede sol ayak sürekli yolda."""
    r, l = np.nan_to_num(s["yol_R"]), np.nan_to_num(s["yol_L"])
    to = np.flatnonzero((r[:-1] == 1) & (r[1:] == 0)) + 1
    hs = np.flatnonzero((r[:-1] == 0) & (r[1:] == 1)) + 1
    out = []
    for o in to:
        h = hs[hs > o]
        if len(h) and np.all(l[o:h[0]] == 1) and 0 < (h[0] - o) / FS <= 2:
            out.append((o, h[0]))
    return np.array(out, int).reshape(-1, 2)


def gecikme(s):
    """Tabanlık sağ temas (F>20 N) ile yol sağ temas arasında ±1 s çapraz korelasyon; örnek cinsinden (tabanlık − yol)."""
    a = (np.nan_to_num(s["F_R_ham"]) > 20).astype(float)
    b = np.nan_to_num(s["yol_R"])
    if b.sum() < 10:
        return np.nan
    a, b = a - a.mean(), b - b.mean()
    lags = np.arange(-100, 101)
    c = [np.sum(a[max(0, L):len(a) + min(0, L)] * b[max(0, -L):len(b) - max(0, L)]) for L in lags]
    return int(lags[int(np.argmax(c))])


def kappa(a, b):
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    po = np.mean(a == b)
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


# ---------------------------------------------------------------- ana akış
k, n_iii = klinik()
dosyalar = sorted(glob.glob(os.path.join(KOK, "cikti", "*.npz")))
print(f"Kayıt dosyası: {len(dosyalar)}; klinik satır: {len(k)} (PD {int(k.PD.sum())}, kontrol {int((k.PD == 0).sum())}); MDS-UPDRS III madde sayısı {n_iii}")
print(f"UPDRS3 hesaplanabilen PD: {k.UPDRS3.notna().sum()}; PKMAS SelfPace hızı olan: {k.Hiz.notna().sum()}")

olay_hata, donus_satir, kisi_satir, donus_sayi = [], [], [], []
for yol in dosyalar:
    ad = os.path.basename(yol).replace(".npz", "")
    kim = re.sub(r"\s*\(control\)", "", ad.split("_")[0]).strip()
    gorev = ad.split("_", 1)[1]
    s = kayit_isle(yol)
    sat = k[k.ID == kim]
    hiz = sat.Hiz.iloc[0] if len(sat) and pd.notna(sat.Hiz.iloc[0]) else np.nan
    grup_pd = int(sat.PD.iloc[0]) if len(sat) else np.nan

    # E13a: olay doğruluğu
    ref = yol_tek_destek(s)
    L = gecikme(s)
    if len(ref) and not np.isnan(L):
        for y in YONTEMLER:
            ar = araliklar(s, y)
            if not len(ar):
                continue
            for o, h in ref:
                j = np.argmin(np.abs(ar[:, 0] - (o + L)))
                if abs(ar[j, 0] - (o + L)) <= 0.15 * FS:
                    olay_hata.append({"ID": kim, "gorev": gorev, "yontem": y, "gecikme": L,
                                      "sure_hata_ms": 1000 * (ar[j, 3] - (h - o) / FS),
                                      "TO_hata_ms": 1000 * (ar[j, 0] - o - L) / FS,
                                      "HS_hata_ms": 1000 * (ar[j, 1] - h - L) / FS,
                                      "yol_sure_s": (h - o) / FS})

    # E13b: dönüş tespiti
    d = s["duruslar"]
    d = d[d.etiket != "Standing"].reset_index(drop=True)
    ar0 = araliklar(s, "Y0_20N")
    if len(d) > 10 and len(ar0):
        h_use = hiz if pd.notna(hiz) else np.nan
        if np.isnan(h_use):
            h_use = k.loc[k.PD == grup_pd, "Hiz"].median() if not np.isnan(grup_pd) else k.Hiz.median()
        esikler = [1.0, 1.25, 1.5, 1.75, 2.0, 2.25]
        ayakta = np.array([etiket_payi(s, a, b, "Standing") > 0.5 for a, b, _, _ in ar0])
        ref_donus = np.array([etiket_payi(s, a, b, "Turn") > 0.5 for a, b, _, _ in ar0])
        tam_yuru = np.array([etiket_payi(s, a, b, "Walk") == 1 for a, b, _, _ in ar0])
        et = s["etiket"]
        video_donus = int(np.sum((et[1:] == "Turn") & (et[:-1] != "Turn")))
        for es in esikler:
            e2b.ESIK = es
            p = e2b.donusler(d.rename(columns={}), h_use, KORIDOR[gorev])
            bulunan = np.zeros(len(ar0), bool)
            for a_, b_, _ in p:
                bulunan |= (ar0[:, 2] < b_) & (ar0[:, 2] + ar0[:, 3] > a_)
            m = ~ayakta
            donus_satir.append({"ID": kim, "gorev": gorev, "esik": es, "n": int(m.sum()),
                                "TP": int((bulunan & ref_donus & m).sum()), "FP": int((bulunan & ~ref_donus & m).sum()),
                                "FN": int((~bulunan & ref_donus & m).sum()), "TN": int((~bulunan & ~ref_donus & m).sum()),
                                "kappa": kappa(bulunan[m], ref_donus[m]) if m.sum() > 5 else np.nan,
                                "n_bulunan": len(p), "n_video": video_donus})
            if es == 1.25:
                kuvvet_tut = ~bulunan
        e2b.ESIK = 1.25

        # E13c: kişi düzeyi CV (yalnız SelfPace)
        if gorev == "SelfPace":
            sure = ar0[:, 3]
            m = ~ayakta
            satir = {"ID": kim, "n_ana": int(m.sum()), "CV_ana": cv(sure[m]) if m.sum() >= 10 else np.nan,
                     "n_video": int(tam_yuru.sum()), "CV_video": cv(sure[tam_yuru]) if tam_yuru.sum() >= 10 else np.nan,
                     "n_kuvvet": int((m & kuvvet_tut).sum()),
                     "CV_kuvvet": cv(sure[m & kuvvet_tut]) if (m & kuvvet_tut).sum() >= 10 else np.nan,
                     "ort_s": sure[m].mean() if m.sum() else np.nan}
            for y in YONTEMLER[1:]:
                ary = araliklar(s, y)
                if len(ary):
                    my = np.array([etiket_payi(s, a, b, "Standing") <= 0.5 for a, b, _, _ in ary])
                    satir[f"CV_{y}"] = cv(ary[my, 3]) if my.sum() >= 10 else np.nan
            kisi_satir.append(satir)

oh = pd.DataFrame(olay_hata)
dn = pd.DataFrame(donus_satir)
kc = pd.DataFrame(kisi_satir)
oh.to_csv("e13a_olay_hatalari.csv", index=False)
dn.to_csv("e13b_donus_kayit.csv", index=False)
kc.to_csv("e13c_kisi_cv.csv", index=False)

# ---------------------------------------------------------------- E13a özet
print("\n=== E13a — Olay tespiti doğruluğu (referans: yürüme yolu; süre hatası = tabanlık − yol, ms) ===")
print(f"Kayıt: {oh.ID.nunique()} kişi, {oh.groupby(['ID', 'gorev']).ngroups} kayıt; gecikme medyanı {oh.groupby(['ID', 'gorev']).gecikme.first().median():.0f} örnek")
print(f"Yürüme yolu tek destek süresi ortalaması: {oh[oh.yontem == 'Y0_20N'].yol_sure_s.mean():.3f} s")
ea = []
for y in YONTEMLER:
    e = oh[oh.yontem == y]
    sh = e.sure_hata_ms
    ea.append({"Yöntem": y, "n aralık": len(e), "n kişi": e.ID.nunique(), "Sapma (ms)": sh.mean(), "SD (ms)": sh.std(),
               "OMH (ms)": sh.abs().mean(), "BA alt": sh.mean() - 1.96 * sh.std(), "BA üst": sh.mean() + 1.96 * sh.std(),
               "TO hata SD": e.TO_hata_ms.std(), "HS hata SD": e.HS_hata_ms.std(),
               "Kişi içi SD medyanı": e.groupby(["ID", "gorev"]).sure_hata_ms.std().median()})
ea = pd.DataFrame(ea)
print(ea.round(1).to_string(index=False))
ea.round(3).to_csv("tablo_e13a_olay_dogrulugu.csv", index=False)

# ---------------------------------------------------------------- E13b özet
print("\n=== E13b — Dönüş tespiti (referans: video 'Turn' etiketi; aralık düzeyi, Standing dışı) ===")
eb = []
for (g, es), v in dn.groupby(["gorev", "esik"]):
    TP, FP, FN, TN = v.TP.sum(), v.FP.sum(), v.FN.sum(), v.TN.sum()
    r = stats.spearmanr(v.n_bulunan, v.n_video)[0]
    eb.append({"Görev": g, "Eşik": es, "Kayıt": len(v), "Duyarlılık": TP / (TP + FN), "Özgüllük": TN / (TN + FP),
               "PKD": TP / (TP + FP) if TP + FP else np.nan,
               "Kappa (havuz)": kappa(np.r_[np.ones(TP), np.zeros(FN), np.ones(FP), np.zeros(TN)],
                                      np.r_[np.ones(TP + FN), np.zeros(FP + TN)]),
               "Kappa medyan (kayıt)": v.kappa.median(),
               "Bulunan/video dönüş": f"{v.n_bulunan.mean():.2f}/{v.n_video.mean():.2f}", "Spearman sayı": r,
               "Mutlak fark": (v.n_bulunan - v.n_video).abs().mean(),
               "Video dönüş payı": (TP + FN) / (TP + FP + FN + TN)})
eb = pd.DataFrame(eb)
print(eb.round(3).to_string(index=False))
eb.round(4).to_csv("tablo_e13b_donus_dogrulama.csv", index=False)

# ---------------------------------------------------------------- E13c
print("\n=== E13c — Dış tekrar (SelfPace) ===")
v = k.merge(kc, on="ID", how="inner")
print(f"CV hesaplanan: {v.CV_ana.notna().sum()} (PD {int(v[v.CV_ana.notna()].PD.sum())}); hızı olan: {v[v.CV_ana.notna()].Hiz.notna().sum()}")
print(f"Ortalama hız PD {v[v.PD == 1].Hiz.mean():.3f}, kontrol {v[v.PD == 0].Hiz.mean():.3f} m/s; yaş PD {v[v.PD == 1].Yas.mean():.1f}, kontrol {v[v.PD == 0].Yas.mean():.1f}")
print(f"Aralık sayısı medyanı (ana): {v.n_ana.median():.0f}; ort. tek destek {v.ort_s.mean():.3f} s")
v["U3_10"] = v.UPDRS3 / 10
v["U123_10"] = v.UPDRS123 / 10
rng = np.random.default_rng(TOHUM)


def model(veri, formul, terim, boot=False):
    veri = veri.dropna(subset=[c for c in re.findall(r"[A-Za-z_0-9]+", formul) if c in veri.columns])
    m = smf.ols(formul, data=veri).fit(cov_type="HC3", use_t=True)
    a, u = m.conf_int().loc[terim]
    sonuc = {"tahmin": m.params[terim], "alt": a, "ust": u, "p": m.pvalues[terim], "n": int(m.nobs),
             "std": m.params[terim] / veri[formul.split("~")[0].strip()].std()}
    if boot:
        bs = []
        for _ in range(B):
            o = veri.iloc[rng.integers(0, len(veri), len(veri))]
            try:
                bs.append(smf.ols(formul, data=o).fit().params[terim])
            except Exception:
                pass
        sonuc["boot_alt"], sonuc["boot_ust"] = np.percentile(bs, [2.5, 97.5])
    return sonuc


ec = []
for olcu in ["CV_ana", "CV_video", "CV_kuvvet"] + [f"CV_{y}" for y in YONTEMLER[1:]]:
    if olcu not in v:
        continue
    for ad, f, t, b, alt in [
        ("M0", f"{olcu} ~ PD + C(Site)", "PD", False, None),
        ("M1", f"{olcu} ~ PD + Hiz + C(Site)", "PD", olcu == "CV_ana", None),
        ("M2", f"{olcu} ~ PD + Hiz + Yas + C(Site)", "PD", False, None),
        ("Şiddet", f"{olcu} ~ U3_10 + Hiz + C(Site)", "U3_10", olcu == "CV_ana", 1),
        ("Şiddet+yaş", f"{olcu} ~ U3_10 + Hiz + Yas + C(Site)", "U3_10", False, 1),
        ("Şiddet I–III", f"{olcu} ~ U123_10 + Hiz + C(Site)", "U123_10", False, 1)]:
        veri = v if alt is None else v[v.PD == 1]
        r = model(veri, f, t, b)
        ec.append({"Ölçü": olcu, "Model": ad, **r})
ec = pd.DataFrame(ec)
pd.set_option("display.width", 250)
print(ec.round(4).to_string(index=False))
ec.round(5).to_csv("tablo_e13c_dis_tekrar.csv", index=False)

print("\nSeçim yanlılığı (PD; hız 1,0–1,3 m/s dışı vs içi; Site ayarlı):")
p_ = v[(v.PD == 1) & v.Hiz.notna()].copy()
p_["disi"] = (~p_.Hiz.between(1.0, 1.3)).astype(int)
for y in ["Yas", "UPDRS3"]:
    r = model(p_, f"{y} ~ disi + C(Site)", "disi")
    print(f"  {y}: dışı {p_[p_.disi == 1][y].mean():.1f} (n={int(p_.disi.sum())}) vs içi {p_[p_.disi == 0][y].mean():.1f}; fark {r['tahmin']:.2f} [{r['alt']:.2f}; {r['ust']:.2f}] p={r['p']:.3g}")
r = model(p_, "UPDRS3 ~ disi + Yas + C(Site)", "disi")
print(f"  UPDRS3 yaş ayarlı fark {r['tahmin']:.2f} [{r['alt']:.2f}; {r['ust']:.2f}] p={r['p']:.3g}")

print("\nDoğrulamalar:")
print(f"  Video 'Turn' payı (SelfPace, Standing dışı aralıklar): {eb[(eb['Görev'] == 'SelfPace') & (eb['Eşik'] == 1.25)]['Video dönüş payı'].iloc[0]:.3f}")
print(f"  PKMAS hız ortalaması: {k.Hiz.mean():.3f} m/s")
print(f"  Klinikle eşleşmeyen kayıt kimliği: {sorted(set(re.sub(r'[ (].*', '', os.path.basename(f).split('_')[0]) for f in dosyalar) - set(k.ID))}")
