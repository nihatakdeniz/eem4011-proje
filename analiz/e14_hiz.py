"""E14 — WearGait-PD SelfPace yürüme hızının ham yürüme yolu verisinden hesaplanması ve modeller.
Plan: E14_HIZ_TAMAMLAMA_PLANI.md (commit 31ffc3f).
Kullanım: python e14_hiz.py hiz  <zip1> <zip2> ...   → e14_kisi_hiz.csv
          python e14_hiz.py model                    → e14_cikti.txt içeriği (stdout)
"""
import os
import re
import sys
import zipfile
import numpy as np
import pandas as pd

HUCRE_CM = 487.68 / 384
FS = 100


def temaslar(kontak, xstr, fstr, ayak):
    k = np.nan_to_num(kontak).astype(int)
    sinir = np.flatnonzero(np.diff(np.r_[0, k, 0]))
    out = []
    for a, b in zip(sinir[::2], sinir[1::2]):
        if b - a < 10:
            continue
        xs = []
        for xx, ff in zip(xstr[a:b], fstr[a:b]):
            if isinstance(xx, str) and isinstance(ff, str):
                xv = np.array(xx.split("|"), float)
                fv = np.array(ff.split("|"))
                if len(xv) == len(fv):
                    xs.append(xv[fv == ayak])
        xs = np.concatenate(xs) if xs else np.array([])
        if len(xs):
            out.append(((a + b) / 2 / FS, xs.mean()))
    return out


def kisi_hizi(d):
    c = temaslar(d["L Foot Contact"].to_numpy(), d.Walkway_X.to_numpy(), d.WalkwayFoot.to_numpy(), "L") + \
        temaslar(d["R Foot Contact"].to_numpy(), d.Walkway_X.to_numpy(), d.WalkwayFoot.to_numpy(), "R")
    c.sort()
    gecisler, cur = [], []
    for t, x in c:
        if cur:
            yon_ok = len(cur) < 2 or np.sign(x - cur[-1][1]) == np.sign(cur[-1][1] - cur[-2][1])
            if t - cur[-1][0] <= 1.5 and yon_ok and x != cur[-1][1]:
                cur.append((t, x))
                continue
            gecisler.append(cur)
            cur = [(t, x)]
        else:
            cur = [(t, x)]
    if cur:
        gecisler.append(cur)
    hizlar = []
    for g in gecisler:
        if len(g) >= 3 and g[-1][0] > g[0][0]:
            hizlar.append(abs(g[-1][1] - g[0][1]) * HUCRE_CM / 100 / (g[-1][0] - g[0][0]))
    v = float(np.mean(hizlar)) if hizlar else np.nan
    return (v if 0.2 <= v <= 2.5 else np.nan), len(hizlar)


if sys.argv[1] == "hiz":
    satir = []
    for paket in sys.argv[2:]:
        zf = zipfile.ZipFile(paket)
        for ad in zf.namelist():
            if ad.endswith("_SelfPace.csv"):
                d = pd.read_csv(zf.open(ad), usecols=["L Foot Contact", "R Foot Contact", "Walkway_X", "WalkwayFoot"], dtype={"Walkway_X": str, "WalkwayFoot": str})
                v, n = kisi_hizi(d)
                satir.append({"ID": re.sub(r"\s*\(control\)", "", ad.split("_")[0]).strip(), "Hiz_ham": v, "n_gecis": n})
        print(os.path.basename(paket), len(satir), flush=True)
    pd.DataFrame(satir).to_csv("e14_kisi_hiz.csv", index=False)
    sys.exit()

# ---------------------------------------------------------------- model
import statsmodels.formula.api as smf
hz = pd.read_csv("e14_kisi_hiz.csv")
yol = pd.read_csv("e13_ek_yol_cv.csv")
kc = pd.read_csv("e13c_kisi_cv.csv")[["ID", "CV_ana"]]
d = yol.merge(hz, on="ID", how="left").merge(kc, on="ID", how="left")
print(f"Kişi: {len(d)}; hesaplanan hız geçerli: {d.Hiz_ham.notna().sum()}; geçiş sayısı medyanı {d.n_gecis.median()}")
o = d.dropna(subset=["Hiz", "Hiz_ham"])
r = np.corrcoef(o.Hiz, o.Hiz_ham)[0, 1]
# ICC(2,1)
Y = o[["Hiz", "Hiz_ham"]].to_numpy()
n, k = Y.shape
gm = Y.mean()
msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
mse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum() / ((n - 1) * (k - 1))
icc = (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)
fark = o.Hiz_ham - o.Hiz
print(f"Doğrulama (n={len(o)}): Pearson r = {r:.3f}; ICC(2,1) = {icc:.3f}; ortalama fark (ham − PKMAS) {fark.mean():.3f} m/s, "
      f"BA {fark.mean() - 1.96 * fark.std():.3f} / {fark.mean() + 1.96 * fark.std():.3f}")
gecti = r >= 0.90 and icc >= 0.85
print("Önceden ölçüt (r ≥ 0,90 ve ICC ≥ 0,85):", "KARŞILANDI" if gecti else "KARŞILANMADI")
if not gecti:
    sys.exit()

d["Hiz_tam"] = d.Hiz.fillna(d.Hiz_ham)
d["U3_10"] = d.UPDRS3 / 10
print(f"Hiz_tam olan: {d.Hiz_tam.notna().sum()} (PD {int(d[d.Hiz_tam.notna()].PD.sum())}); UPDRS3 + Hiz_tam olan PD: {d[(d.PD == 1)].dropna(subset=['UPDRS3', 'Hiz_tam']).shape[0]}")
print(f"Ortalama hız (Hiz_tam): PD {d[d.PD == 1].Hiz_tam.mean():.3f}, kontrol {d[d.PD == 0].Hiz_tam.mean():.3f}")
rng = np.random.default_rng(4011)


def fit(veri, formul, terim, boot=False):
    gerek = [c for c in ["CV_yol", "CV_ana", "Hiz_tam", "Hiz_ham", "Yas", "U3_10", "UPDRS3"] if re.search(rf"\b{c}\b", formul)]
    v = veri.dropna(subset=gerek)
    m = smf.ols(formul, data=v).fit(cov_type="HC3", use_t=True)
    a, b = m.conf_int().loc[terim]
    s = {"tahmin": m.params[terim], "alt": a, "ust": b, "p": m.pvalues[terim], "n": int(m.nobs)}
    if boot:
        bs = [smf.ols(formul, data=v.iloc[rng.integers(0, len(v), len(v))]).fit().params[terim] for _ in range(2000)]
        s["boot_alt"], s["boot_ust"] = np.percentile(bs, [2.5, 97.5])
    return s


sat = []
for olcu in ["CV_yol", "CV_ana"]:
    for hz_ in ["Hiz_tam", "Hiz_ham"]:
        birincil = olcu == "CV_yol" and hz_ == "Hiz_tam"
        for ad, f, t, pd_ in [
            ("PD–kontrol", f"{olcu} ~ PD + {hz_} + C(Site)", "PD", False),
            ("PD–kontrol + yaş", f"{olcu} ~ PD + {hz_} + Yas + C(Site)", "PD", False),
            ("Şiddet", f"{olcu} ~ U3_10 + {hz_} + C(Site)", "U3_10", True),
            ("Şiddet + yaş", f"{olcu} ~ U3_10 + {hz_} + Yas + C(Site)", "U3_10", True)]:
            r_ = fit(d[d.PD == 1] if pd_ else d, f, t, boot=birincil and ad in ("PD–kontrol", "Şiddet"))
            sat.append({"Ölçü": olcu, "Hız": hz_, "Model": ad, **r_})
t = pd.DataFrame(sat)
pd.set_option("display.width", 250)
print(t.round(4).to_string(index=False))
t.round(5).to_csv("tablo_e14_hiz_tamamlama.csv", index=False)
d[["ID", "PD", "Site", "Hiz", "Hiz_ham", "Hiz_tam", "n_gecis"]].to_csv("e14_kisi_hiz_tam.csv", index=False)

print("\nSeçim yanlılığı (PD; Hiz_tam 1,0–1,3 m/s dışı vs içi):")
p_ = d[(d.PD == 1) & d.Hiz_tam.notna()].copy()
p_["disi"] = (~p_.Hiz_tam.between(1.0, 1.3)).astype(int)
for y, f in [("Yas", "Yas ~ disi + C(Site)"), ("UPDRS3", "UPDRS3 ~ disi + C(Site)"), ("UPDRS3 yaş ayarlı", "UPDRS3 ~ disi + Yas + C(Site)")]:
    r_ = fit(p_, f, "disi")
    print(f"  {y}: fark {r_['tahmin']:.2f} [{r_['alt']:.2f}; {r_['ust']:.2f}] p={r_['p']:.3g} n={r_['n']} (dışı {int(p_.disi.sum())})")
