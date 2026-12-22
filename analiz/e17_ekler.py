"""E17 — Değerlendirme sonrası ek analizler. Plan: E17_DEGERLENDIRME_EKLERI_PLANI.md (commit 30630cd).
Çalıştırma: python e17_ekler.py > e17_cikti.txt"""
import pickle
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from ortak import cv

t = pd.read_csv("kisi_cv_tum_e2.csv")
t["PD"] = (t.Grup == "PD").astype(int)
t["U10"], t["UM10"], t["UN10"] = t.UPDRS / 10, t.UPDRSM / 10, (t.UPDRS - t.UPDRSM) / 10
t["Kadin"] = (t.Gender == 2).astype(int)
t["Hiz_m"] = t.Speed_01 - t.Speed_01.mean()
t["w"] = t.n_aralik - 1
ol = pickle.load(open("adim_olaylari.pkl", "rb"))
t["CV_ort_ayak"] = (t.CV_ana + t.CV_sag_tek_destek) / 2
ilk = {k: v["sol_tek_destek"][:, 1] for k, v in ol.items()}
t["CV_ilk60"] = t.ID.map(lambda k: cv(ilk[k][:60]) if len(ilk[k]) >= 60 else np.nan)


def adim_dongusu(o):
    d = o["duruslar"]
    return np.diff(np.sort(d[d.ayak == "sag"].bas_t.to_numpy()))


t["CV_stride"] = t.ID.map(lambda k: cv(adim_dongusu(ol[k])))
t["stride_ort"] = t.ID.map(lambda k: adim_dongusu(ol[k]).mean())
SAT, DIG = [], []


def ekle(bolum, ad, model, f, v, terim, w=None):
    v = v.dropna(subset=[c for c in v.columns if c in f.replace("~", " ").replace("+", " ").replace("*", " ").replace("(", " ").replace(")", " ").split()])
    m = (smf.ols(f, data=v) if w is None else smf.wls(f, data=v, weights=v[w])).fit(cov_type="HC3", use_t=True)
    a, b = m.conf_int().loc[terim]
    SAT.append({"bolum": bolum, "ad": ad, "model": model, "n": int(m.nobs), "tahmin": m.params[terim], "alt": a, "ust": b, "p": m.pvalues[terim]})
    return m


def dig(anahtar, deger):
    DIG.append({"anahtar": anahtar, "deger": deger})


M1, SD = "{} ~ PD + Speed_01 + C(Study)", "{} ~ U10 + Speed_01 + C(Study)"
pd_ = t[t.PD == 1]


def cift(bolum, ad, y, v=t, w=None, ek=""):
    ekle(bolum, ad, "M1", M1.format(y) + ek, v, "PD", w)
    ekle(bolum, ad, "Siddet", SD.format(y) + ek, v[v.PD == 1], "U10", w)


cift("Ana", "ana", "CV_ana")
cift("A", "sag", "CV_sag_tek_destek"); cift("A", "iki_birlesik", "CV_iki_ayak"); cift("A", "iki_ort", "CV_ort_ayak")
dig("sol_sag_spearman", stats.spearmanr(t.CV_ana, t.CV_sag_tek_destek)[0])
cift("B", "agirlik", "CV_ana", w="w"); cift("B", "n_esdegisken", "CV_ana", ek=" + n_aralik")
cift("B", "en_az75", "CV_ana", v=t[t.n_aralik >= 75]); cift("B", "ilk60", "CV_ilk60")
cift("C", "yas_cinsiyet", "CV_ana", ek=" + Age + Kadin")
ekle("C", "tani_x_hiz", "M1", "CV_ana ~ PD * Hiz_m + C(Study)", t, "PD:Hiz_m")
ekle("C", "tani_x_hiz_ortalamada_PD", "M1", "CV_ana ~ PD * Hiz_m + C(Study)", t, "PD")
ekle("C", "updrs_x_hiz", "Siddet", "CV_ana ~ U10 * Hiz_m + C(Study)", pd_, "U10:Hiz_m")
ekle("D", "motor", "Siddet", "CV_ana ~ UM10 + Speed_01 + C(Study)", pd_, "UM10")
ekle("D", "motor_disi", "Siddet", "CV_ana ~ UN10 + Speed_01 + C(Study)", pd_, "UN10")

# E: 0,10 s kuralı
t["dCV"] = t.CV_kuralsiz - t.CV_ana
for g, v in t.groupby("Grup"):
    dig(f"kural_{g}_n", len(v)); dig(f"kural_{g}_degisen", int((v.dCV.abs() > 1e-9).sum())); dig(f"kural_{g}_05", int((v.dCV.abs() > .5).sum()))
    d = v.dCV[v.dCV.abs() > 1e-9]
    dig(f"kural_{g}_medyan", d.median()); dig(f"kural_{g}_enbuyuk", d.max()); dig(f"kural_{g}_enkucuk", d.min())
for ad, esik in [("degisen", 1e-9), ("05", .5)]:
    dig(f"kural_fisher_{ad}", stats.fisher_exact(pd.crosstab(t.PD, t.dCV.abs() > esik))[1])
cift("E", "kural_degismeyen", "CV_ana", v=t[t.dCV.abs() <= 1e-9])

# F: stride
ekle("F", "stride", "M0", "CV_stride ~ PD + C(Study)", t, "PD"); cift("F", "stride", "CV_stride")
dig("stride_spearman", stats.spearmanr(t.CV_ana, t.CV_stride)[0])
for g in ["PD", "Kontrol"]:
    dig(f"stride_cv_{g}", t[t.Grup == g].CV_stride.mean()); dig(f"stride_s_{g}", t[t.Grup == g].stride_ort.mean())

# ---- WearGait
y = pd.read_csv("e13_ek_yol_cv.csv").merge(pd.read_csv("e14_kisi_hiz_tam.csv")[["ID", "Hiz_tam"]], on="ID", how="left")
y["U10"], y["w"], y["yazilim"] = y.UPDRS3 / 10, y.n_yol - 1, y.Hiz.notna().astype(int)
WM, WS = "CV_yol ~ PD + Hiz_tam + C(Site)", "CV_yol ~ U10 + Hiz_tam + C(Site)"
yp = y[y.PD == 1]
for ad, v, w in [("wg_ana", y, None), ("wg_agirlik", y, "w"), ("wg_en_az10", y[y.n_yol >= 10], None)]:
    ekle("B", ad, "M1", WM, v, "PD", w); ekle("B", ad, "Siddet", WS, v[v.PD == 1], "U10", w)
ekle("G", "yazilim_var", "Siddet", WS, yp[yp.yazilim == 1], "U10"); ekle("G", "yazilim_yok", "Siddet", WS, yp[yp.yazilim == 0], "U10")
ekle("G", "etkilesim", "Siddet", "CV_yol ~ U10 * yazilim + Hiz_tam + C(Site)", yp, "U10:yazilim")
yu = yp.dropna(subset=["UPDRS3"])
for k, v in yu.groupby("yazilim"):
    for s in ["Yas", "Hiz_tam", "UPDRS3", "CV_yol", "HY", "n_yol"]:
        dig(f"wg_yaz{k}_{s}_ort", v[s].mean()); dig(f"wg_yaz{k}_{s}_sd", v[s].std())
print(pd.crosstab(yu.Site, yu.yazilim))

# G2: plandan SONRA eklendi (E17-G sonucu görüldükten sonra; günlükte sapma olarak yazılı).
# GaitPDB'de zaten raporlanan üç denetimin (en etkili 3 hasta, log ölçek, sıra tabanlı) WearGait karşılığı.
v = yp.dropna(subset=["U10", "Hiz_tam"]).copy()
ols = smf.ols(WS, data=v).fit()
v["cook"] = ols.get_influence().cooks_distance[0]
et = v.nlargest(3, "cook")
print("WearGait en etkili 3 hasta:\n", et[["ID", "CV_yol", "UPDRS3", "Hiz_tam", "yazilim", "cook"]].round(3).to_string(index=False))
ekle("G2", "wg_etkili3_disi", "Siddet", WS, v.drop(et.index), "U10")
ekle("G2", "wg_log", "Siddet", WS.replace("CV_yol ~", "np.log(CV_yol) ~"), v, "U10")
ekle("G2", "wg_hiz_spline", "Siddet", WS.replace("Hiz_tam", 'cr(Hiz_tam, df=3, constraints="center")'), v, "U10")
ekle("G2", "wg_etkili3_disi_yazilim_yok", "Siddet", WS, v.drop(et.index).query("yazilim == 0"), "U10")
r = stats.spearmanr(v.CV_yol, v.UPDRS3); dig("wg_spearman", r[0]); dig("wg_spearman_p", r[1])
dig("wg_etkili3_yazilim_yok", int((et.yazilim == 0).sum()))
dig("wg_etkili3_cv_min", et.CV_yol.min()); dig("wg_etkili3_cv_max", et.CV_yol.max())

# H: karşılaştırma
for ds, v, sut in [("gp", t, dict(yas="Age", hiz="Speed_01", cv="CV_ana", n="n_aralik", sid="UPDRSM", hy="HoehnYahr", kadin="Kadin")),
                   ("wg", y, dict(yas="Yas", hiz="Hiz_tam", cv="CV_yol", n="n_yol", sid="UPDRS3", hy="HY", kadin="Kadin"))]:
    for g, gv in [("PD", v[v.PD == 1]), ("CO", v[v.PD == 0])]:
        dig(f"{ds}_{g}_n", len(gv))
        for a, s in sut.items():
            if g == "CO" and a in ("sid", "hy"):
                continue
            dig(f"{ds}_{g}_{a}_ort", gv[s].mean()); dig(f"{ds}_{g}_{a}_sd", gv[s].std()); dig(f"{ds}_{g}_{a}_gecerli", int(gv[s].notna().sum()))
        dig(f"{ds}_{g}_n_med", gv[sut["n"]].median()); dig(f"{ds}_{g}_kadin_n", int(gv.Kadin.sum()))
    for a in ["yas", "hiz"]:
        dig(f"{ds}_{a}_p", stats.ttest_ind(v[v.PD == 1][sut[a]].dropna(), v[v.PD == 0][sut[a]].dropna(), equal_var=False).pvalue)

s = pd.DataFrame(SAT); d = pd.DataFrame(DIG)
s.to_csv("tablo_e17_modeller.csv", index=False); d.to_csv("tablo_e17_diger.csv", index=False)
pd.set_option("display.width", 200, "display.max_rows", 500)
print(s.round(4).to_string(index=False)); print(d.round(4).to_string(index=False))
