"""E19 — Tutarsızlık denetiminden sonra eklenen sayılar (24 Aralık 2026).
ÖNCEDEN PLANI YOKTUR: bu değerlerin bir kısmı daha önce hesaplanmış ama makalede raporlanmamıştı, bir kısmı denetim sırasında
(15_Makale/HAFTA5_TUTARSIZLIK_LISTESI.md) ilk kez hesaplandı. Makalenin ek dosyasında (S6) böyle yazılır. Hepsi sonradan eklenmiştir.
Yalnız kişi düzeyindeki kayıtlı tabloları okur. Çalıştırma: python e19_tutarsizlik.py > e19_cikti.txt"""
import pickle

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

SAT, DIG = [], []


def cv(x):
    return 100 * np.std(x, ddof=1) / np.mean(x)


def icc21(Y):
    n, k = Y.shape; gm = Y.mean()
    msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1); msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
    mse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum() / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


def ekle(ad, f, v, terim, z=False):
    m = smf.ols(f, data=v).fit(cov_type="HC3", use_t=True)
    a, b = m.conf_int().loc[terim]
    SAT.append(dict(ad=ad, n=int(m.nobs), tahmin=m.params[terim], alt=a, ust=b, p=m.pvalues[terim], formul=f))
    return m


def student(ad, x, y):
    r = stats.ttest_ind(x, y); g = r.confidence_interval()
    SAT.append(dict(ad=ad, n=len(x) + len(y), tahmin=x.mean() - y.mean(), alt=g.low, ust=g.high, p=r.pvalue, formul="Student t"))


def dig(k, v):
    DIG.append(dict(anahtar=k, deger=v))


# ---------------- GaitPDB
t = pd.read_csv("kisi_cv_tum_e2.csv")
t["PD"] = (t.Grup == "PD").astype(int)
t["U10"], t["M10"], t["dis"] = t.UPDRS / 10, t.UPDRSM / 10, (~t.Patoz_araliginda).astype(int)
p = t[t.PD == 1].copy()
M1, SD = "{} ~ PD + Speed_01 + C(Study)", "{} ~ {} + Speed_01 + C(Study)"
ekle("iki_cop_M1", M1.format("CV_iki_ayak_cop"), t, "PD"); ekle("iki_cop_sid", SD.format("CV_iki_ayak_cop", "U10"), p, "U10")
ekle("motor_cop", SD.format("CV_cop", "M10"), p, "M10"); ekle("hy_cop", SD.format("CV_cop", "HoehnYahr"), p, "HoehnYahr")
ekle("dis_yas_kohort", "Age ~ dis + C(Study)", p, "dis")
ekle("dis_motor", "UPDRSM ~ dis + Age + C(Study)", p, "dis")
v = p.dropna(subset=["UPDRSM"]); w = stats.ttest_ind(v[v.dis == 1].UPDRSM, v[v.dis == 0].UPDRSM, equal_var=False)
dig("dis_motor_ham", v[v.dis == 1].UPDRSM.mean() - v[v.dis == 0].UPDRSM.mean()); dig("dis_motor_ham_p", w.pvalue)
for s in ["Ga", "Ju", "Si"]:
    q = t[t.Study == s]
    for y, k in [("CV_ana", "ana"), ("CV_cop", "cop")]:
        ekle(f"koh_{k}_M1_{s}", f"{y} ~ PD + Speed_01", q, "PD"); ekle(f"koh_{k}_sid_{s}", f"{y} ~ U10 + Speed_01", q[q.PD == 1], "U10")
es = t[t.Patoz_araliginda]
for y, k in [("CV_ana", "ana"), ("CV_cop", "cop"), ("CV_iki_ayak", "iki"), ("CV_sag_tek_destek", "sag")]:
    student(f"es_{k}", es[es.PD == 1][y], es[es.PD == 0][y])
u = p.dropna(subset=["UPDRS"])
r = stats.spearmanr(u.UPDRS, u.Speed_01); dig("updrs_hiz_rho", r[0]); dig("updrs_hiz_rho_p", r[1])
r = stats.spearmanr(p.Age, p.Speed_01); dig("yas_hiz_rho", r[0]); dig("yas_hiz_rho_p", r[1])
ekle("updrs_hiz_kohort", "UPDRS ~ Speed_01 + C(Study)", u, "Speed_01")
ui = u[u.dis == 0]; r = stats.pearsonr(ui.UPDRS, ui.Speed_01); dig("updrs_hiz_ic_r", r[0]); dig("updrs_hiz_ic_p", r[1]); dig("updrs_hiz_ic_n", len(ui))
for y, k in [("CV_ana", "ana"), ("CV_cop", "cop")]:
    sp0 = smf.ols(f"{y} ~ PD + C(Study)", t).fit().params["PD"]
    sp1 = smf.ols(f'{y} ~ PD + cr(Speed_01, df=3, constraints="center") + C(Study)', t).fit().params["PD"]
    dig(f"spline_azalma_{k}", 100 * (1 - sp1 / sp0))
# güvenilirlik: E1 ile aynı hesap, yuvarlanmamış değerler (tablo_e1_guvenilirlik.csv üç basamağa yuvarlıydı)
ol = pickle.load(open("adim_olaylari.pkl", "rb"))
gv = []
for ad, bol in [("yari", lambda x: (x[:len(x) // 2], x[len(x) // 2:])), ("tek", lambda x: (x[0::2], x[1::2]))]:
    Y = np.array([[cv(z) for z in bol(ol[k]["sol_tek_destek"][:, 1])] for k in t.ID])
    for gr, mk in [("Tümü", t.PD >= 0), ("PD", t.PD == 1), ("Kontrol", t.PD == 0)]:
        Z = Y[mk.to_numpy()]; rng = np.random.default_rng(4011); i = icc21(Z)
        lo, hi = np.percentile([icc21(Z[rng.integers(0, len(Z), len(Z))]) for _ in range(2000)], [2.5, 97.5])
        gv.append(dict(bolme=ad, grup=gr, n=len(Z), icc=i, alt=lo, ust=hi, sb=2 * i / (1 + i)))
gv = pd.DataFrame(gv); gv.to_csv("tablo_e19_guvenilirlik.csv", index=False); print(gv.round(4).to_string(index=False))
# hız × süre (m): Ju kohortu sabit uzaklık yürüdü
t["yol_m"] = t.Speed_01 * t.kayit_s
for s, q in t.groupby("Study"):
    dig(f"sure_med_{s}", q.kayit_s.median()); dig(f"sure_min_{s}", q.kayit_s.min()); dig(f"sure_max_{s}", q.kayit_s.max()); dig(f"yol_med_{s}", q.yol_m.median())
e12 = pd.read_csv("e12_kisi_cv_yontem.csv"); e12 = e12[e12.ID.isin(t.ID)]
for y, q in e12.groupby("yontem"):
    dig(f"e12_atilan_{y}", int(q.atilan.sum())); dig(f"e12_aralik_{y}", int(q.n_aralik.sum()))

# ---------------- WearGait-PD
y = pd.read_csv("e13_ek_yol_cv.csv").merge(pd.read_csv("e14_kisi_hiz_tam.csv")[["ID", "Hiz_tam"]], on="ID")
y["U10"], y["UI10"] = y.UPDRS3 / 10, y.UPDRS123 / 10
yer = y.groupby(["Site", "PD"]).agg(n=("ID", "size"), yas=("Yas", "mean"), yas_sd=("Yas", "std"), hiz=("Hiz_tam", "mean"), hiz_sd=("Hiz_tam", "std"),
                                     cv=("CV_yol", "mean"), cv_sd=("CV_yol", "std")).reset_index()
yer.to_csv("tablo_e19_merkez.csv", index=False)
ekle("wg_hiz_farki", "Hiz_tam ~ PD + C(Site)", y, "PD"); ekle("wg_yas_farki", "Yas ~ PD + C(Site)", y, "PD")
va, bs = y[y.Site == "VA"], y[y.Site != "Bayview"]
assert len(va) == 59, len(va)
ekle("wg_va_M0", "CV_yol ~ PD", va, "PD"); ekle("wg_va_M1", "CV_yol ~ PD + Hiz_tam", va, "PD"); ekle("wg_bayviewsiz_M1", "CV_yol ~ PD + Hiz_tam + C(Site)", bs, "PD")
py = y[y.PD == 1].copy(); py["dis"] = (~py.Hiz_tam.between(1.0, 1.3)).astype(int)
F = "UPDRS3 ~ dis + Yas + C(Site)"
ekle("wg_sec", F, py, "dis"); ekle("wg_sec_yassiz", "UPDRS3 ~ dis + C(Site)", py, "dis"); ekle("wg_sec_yas", "Yas ~ dis + C(Site)", py, "dis")
d = py.dropna(subset=["UPDRS3", "Yas"]).reset_index(drop=True)
loo = [smf.ols(F, d.drop(index=i)).fit(cov_type="HC3", use_t=True).conf_int().loc["dis", 0] <= 0 for i in d.index]
dig("wg_sec_loo", int(sum(loo))); dig("wg_sec_loo_N", len(loo))
c = smf.ols(F, d).fit().get_influence().cooks_distance[0]
ekle("wg_sec_etkili3", F, d.drop(index=np.argsort(c)[-3:]), "dis")
ds = d.assign(U10=d.UPDRS3 / 10).reset_index(drop=True)  # şiddet modelinde en etkili üç hasta (E17-G2 ile aynı kişiler)
c3 = smf.ols("CV_yol ~ U10 + Hiz_tam + C(Site)", ds).fit().get_influence().cooks_distance[0]
ekle("wg_sec_siddet3", F, ds.drop(index=np.argsort(c3)[-3:]), "dis")
g = p.dropna(subset=["UPDRS"]).reset_index(drop=True); FG = "UPDRS ~ dis + Age + C(Study)"
dig("gp_sec_loo", int(sum(smf.ols(FG, g.drop(index=i)).fit(cov_type="HC3", use_t=True).conf_int().loc["dis", 0] <= 0 for i in g.index))); dig("gp_sec_loo_N", len(g))
es_ = y.dropna(subset=["CV_yol_eslesen"])
dig("ayni_n", len(es_)); dig("ayni_tabanlik", es_.CV_tabanlik_eslesen.mean()); dig("ayni_yol", es_.CV_yol_eslesen.mean())
dig("ayni_rho", stats.spearmanr(es_.CV_tabanlik_eslesen, es_.CV_yol_eslesen)[0])
oh = pd.read_csv("e13a_olay_hatalari.csv").query("yontem == 'Y0_20N'")
dig("yol_sapma_ms", oh.sure_hata_ms.mean()); dig("yol_ort_sure_ms", 1000 * oh.yol_sure_s.mean()); dig("hata_ici_sd", oh.groupby(["ID", "gorev"]).sure_hata_ms.std().median())
e13c = pd.read_csv("tablo_e13c_dis_tekrar.csv"); al = e13c[e13c["Ölçü"].isin(["CV_Y1_egim", "CV_Y2_taban", "CV_Y3_tepe10"])]
for m, k in [("M1", "M1"), ("Şiddet", "sid")]:
    q = al[al.Model == m]; dig(f"tab_yontem_{k}_min", q.tahmin.min()); dig(f"tab_yontem_{k}_max", q.tahmin.max()); dig(f"tab_yontem_{k}_sifirici", int(((q.alt < 0) & (q.ust > 0)).sum()))
al = e13c[e13c.Model == "M2"]; dig("tab_M2_min", al.tahmin.min()); dig("tab_M2_max", al.tahmin.max()); assert ((al.alt < 0) & (al.ust > 0)).all()
al = e13c[e13c.Model.isin(["Şiddet+yaş", "Şiddet I–III"])]; dig("tab_sid2_min", al.tahmin.min()); dig("tab_sid2_max", al.tahmin.max()); assert ((al.alt < 0) & (al.ust > 0)).all()
kc = pd.read_csv("e13c_kisi_cv.csv").merge(y[["ID", "PD", "Yas", "UPDRS3", "Site", "Hiz", "Hiz_tam", "U10", "UI10"]], on="ID")
WM, WS = "{} ~ PD + {} + C(Site)", "{} ~ {} + {} + C(Site)"
ekle("wg_tab_M1_tam", WM.format("CV_ana", "Hiz_tam"), kc, "PD")
kp = kc[kc.PD == 1]
pl = kp[kp.Hiz.notna()]; ekle("wg_sec_plan", F, pl.assign(dis=(~pl.Hiz.between(1.0, 1.3)).astype(int)), "dis")
ekle("wg_tab_I_III", WS.format("CV_ana", "UI10", "Hiz"), kp, "UI10")
ekle("wg_kuv_M1", WM.format("CV_kuvvet", "Hiz"), kc, "PD"); ekle("wg_kuv_sid", WS.format("CV_kuvvet", "U10", "Hiz"), kp, "U10")
e16 = pd.read_csv("e16_kisi_cv.csv").query("gorev == 'SelfPace'").merge(y[["ID", "PD", "Site", "Hiz_tam", "U10"]], on="ID").dropna(subset=["CV_alg", "CV_vid"])
for k in ["CV_alg", "CV_vid"]:
    ekle(f"wg_{k}_M1", WM.format(k, "Hiz_tam"), e16, "PD"); ekle(f"wg_{k}_sid", WS.format(k, "U10", "Hiz_tam"), e16[e16.PD == 1], "U10")
dig("wg_hy_n", int(py.HY.notna().sum())); dig("wg_u3_n", int(py.UPDRS3.notna().sum())); dig("gp_hy_n", int(p.HoehnYahr.notna().sum()))
s, dg = pd.DataFrame(SAT), pd.DataFrame(DIG)
s.to_csv("tablo_e19_modeller.csv", index=False); dg.to_csv("tablo_e19_diger.csv", index=False)
pd.set_option("display.width", 220, "display.max_rows", 500, "display.max_colwidth", 60)
print(yer.round(3).to_string(index=False)); print(s.round(4).to_string(index=False)); print(dg.round(4).to_string(index=False))
