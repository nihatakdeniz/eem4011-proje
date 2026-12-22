"""Sayı denetimi — adım 2: makaledeki sonuçların kişi düzeyindeki verilerden BAĞIMSIZ olarak yeniden hesaplanması.
Özet tablolar (tablo_*.csv) okunmaz; modeller kişi tablolarından ve olay dosyalarından yeniden kurulur.
Her değer: anahtar → (değer, analiz/örneklem tanımı, kaynak kod, kaynak çıktı).
"""
import pickle
import re
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests

A = Path(__file__).resolve().parents[2] / "10_Analiz_Genisletilmis"
sys.path.insert(0, str(A))
V = {}


def kaydet(anahtar, deger, analiz, kod, cikti):
    V[anahtar] = {"deger": deger, "analiz": analiz, "kod": kod, "cikti": cikti}


def fit(f, v):
    return smf.ols(f, data=v).fit(cov_type="HC3", use_t=True)


def coef(anahtar, m, terim, analiz, kod, cikti):
    a, b = m.conf_int().loc[terim]
    kaydet(anahtar, m.params[terim], analiz + f" (n={int(m.nobs)})", kod, cikti)
    kaydet(anahtar + "_alt", a, analiz + " %95 GA alt", kod, cikti)
    kaydet(anahtar + "_ust", b, analiz + " %95 GA üst", kod, cikti)
    kaydet(anahtar + "_p", m.pvalues[terim], analiz + " p", kod, cikti)
    kaydet(anahtar + "_n", int(m.nobs), analiz + " n", kod, cikti)


def cv(x):
    x = np.asarray(x, float)
    return 100 * x.std(ddof=1) / x.mean()


def icc21(Y):
    n, k = Y.shape
    gm = Y.mean()
    msr = k * ((Y.mean(1) - gm) ** 2).sum() / (n - 1)
    msc = n * ((Y.mean(0) - gm) ** 2).sum() / (k - 1)
    mse = ((Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm) ** 2).sum() / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


# ======================================================================= GaitPDB
t = pd.read_csv(A / "kisi_cv_tum_e2.csv")
t["PD"] = (t.Grup == "PD").astype(int)
t["UPDRS10"], t["UPDRSM10"] = t.UPDRS / 10, t.UPDRSM / 10
t["Boy_m"] = np.where(t.Height > 3, t.Height / 100, t.Height)
pdg = t[t.PD == 1].copy()
ko = t[t.PD == 0]
K, CK = "kisi_cv_tum_e2.csv (hucre3 + e2b + e3_e9)", "kisi_cv_tum_e2.csv"

# --- Örneklem ve Tablo 1
kaydet("N", len(t), "GaitPDB tüm örneklem", K, CK)
kaydet("nPD", len(pdg), "PD", K, CK)
kaydet("nCO", len(ko), "Kontrol", K, CK)
kaydet("nUPDRS", int(pdg.UPDRS.notna().sum()), "UPDRS'i dolu PD", K, CK)
for g, v in [("PD", pdg), ("CO", ko)]:
    kaydet(f"kadin_{g}", int((v.Gender == 2).sum()), f"{g} kadın sayısı (Gender==2)", K, CK)
    kaydet(f"kadin_{g}_yuzde", 100 * (v.Gender == 2).mean(), f"{g} kadın %", K, CK)
    for s in ["Ga", "Ju", "Si"]:
        kaydet(f"n_{g}_{s}", int((v.Study == s).sum()), f"{g} kohort {s}", K, CK)
    for ad, sut in [("yas", "Age"), ("boy", "Boy_m"), ("kilo", "Weight"), ("hiz", "Speed_01"), ("aralik", "n_aralik"),
                    ("CVana", "CV_ana"), ("CVcop", "CV_cop")]:
        kaydet(f"{ad}_{g}_ort", v[sut].mean(), f"{g} {sut} ortalama (n={v[sut].notna().sum()})", K, CK)
        kaydet(f"{ad}_{g}_sd", v[sut].std(), f"{g} {sut} SS", K, CK)
for ad, sut in [("yas", "Age"), ("boy", "Boy_m"), ("kilo", "Weight"), ("hiz", "Speed_01"), ("aralik", "n_aralik")]:
    kaydet(f"{ad}_p", stats.ttest_ind(pdg[sut].dropna(), ko[sut].dropna(), equal_var=False).pvalue, f"{sut} Welch p", K, CK)
for ad, sut in [("updrs", "UPDRS"), ("updrsm", "UPDRSM"), ("hy", "HoehnYahr")]:
    kaydet(f"{ad}_ort", pdg[sut].mean(), f"PD {sut} ortalama (n={pdg[sut].notna().sum()})", K, CK)
    kaydet(f"{ad}_sd", pdg[sut].std(), f"PD {sut} SS", K, CK)
    kaydet(f"{ad}_n", int(pdg[sut].notna().sum()), f"PD {sut} n", K, CK)
kaydet("hy_min", pdg.HoehnYahr.min(), "PD H&Y en küçük", K, CK)
kaydet("hy_max", pdg.HoehnYahr.max(), "PD H&Y en büyük", K, CK)
kaydet("boy_eksik_PD", int(pdg.Height.isna().sum()), "Boyu eksik PD", K, CK)
kaydet("kilo_eksik_PD", int(pdg.Weight.isna().sum()), "Kilosu eksik PD", K, CK)
kaydet("kilo_eksik_CO", int(ko.Weight.isna().sum()), "Kilosu eksik kontrol", K, CK)
kaydet("boy_cm_kohort", int(t[t.Height > 3].Study.nunique()), "Boyu cm kaydeden kohort sayısı", K, CK)

# --- Dönüş tespiti doğrulaması (e2b)
d2 = pd.read_csv(A / "e2_donus_ozet_v2.csv")
K2, C2 = "e2b_donus_tespiti_v2.py (eşik 1,25)", "e2_donus_ozet_v2.csv"
kaydet("donus_spearman", stats.spearmanr(d2.n_donus, d2.beklenen)[0], "Bulunan–beklenen dönüş Spearman (n=164)", K2, C2)
kaydet("donus_pm1", 100 * (np.abs(d2.n_donus - np.floor(d2.beklenen)) <= 1).mean(), "±1 içinde % (beklenen aşağı yuvarlanmış)", K2, C2)
kaydet("donus_oran", d2.oran_arasi.median(), "Dönüşler arası / (L/v) medyanı", K2, C2)
kaydet("donus_atilan", 100 * (1 - d2.n_tutulan / d2.n_toplam).median(), "Atılan aralık % medyanı", K2, C2)

# --- Güvenilirlik (olay dosyalarından)
ol = pickle.load(open(A / "adim_olaylari.pkl", "rb"))
don = pickle.load(open(A / "e2_donus_v2.pkl", "rb")).set_index("ID")
from e2b_donus_tespiti_v2 import donus_disi  # noqa: E402
Ya, Yc = [], []
for k in t.ID:
    s = ol[k]["sol_tek_destek"]
    Ya.append([cv(s[0::2, 1]), cv(s[1::2, 1])])
    c = donus_disi(s, don.loc[k, "pencereler"])
    Yc.append([cv(c[0::2, 1]), cv(c[1::2, 1])])
Ya, Yc = np.array(Ya), np.array(Yc)
rng = np.random.default_rng(4011)
bs_a = np.percentile([icc21(Ya[rng.integers(0, len(Ya), len(Ya))]) for _ in range(2000)], [2.5, 97.5])
rng = np.random.default_rng(4011)
bs_c = np.percentile([icc21(Yc[rng.integers(0, len(Yc), len(Yc))]) for _ in range(2000)], [2.5, 97.5])
K3, C3 = "e1_guvenilirlik.py (CV_ana); CV_cop ICC için betik yok (DOGRULAMA_GUNLUGU satır 112)", "tablo_e1_guvenilirlik.csv / e1_cikti.txt"
kaydet("icc_ana", icc21(Ya), "ICC(2,1) tek/çift, tüm aralıklar (n=164)", K3, C3)
kaydet("icc_ana_alt", bs_a[0], "ICC tüm aralıklar bootstrap alt", K3, C3)
kaydet("icc_ana_ust", bs_a[1], "ICC tüm aralıklar bootstrap üst", K3, C3)
kaydet("icc_cop", icc21(Yc), "ICC(2,1) tek/çift, dönüşler çıkarılmış (n=164)", K3, C3)
kaydet("icc_cop_alt", bs_c[0], "ICC dönüşsüz bootstrap alt", K3, C3)
kaydet("icc_cop_ust", bs_c[1], "ICC dönüşsüz bootstrap üst", K3, C3)

# --- Hız eşleştirmeli karşılaştırma (Student t, Patoz gibi)
es = t[t.Patoz_araliginda]
K4, C4 = "e3_e9_saglamlik.py / hucre4_patoz_tekrari.py", "tablo_e_cekirdek.csv, hucre4_cikti.txt"
kaydet("es_nPD", int(es.PD.sum()), "Eşleştirmeli PD", K4, C4)
kaydet("es_nCO", int((es.PD == 0).sum()), "Eşleştirmeli kontrol", K4, C4)
kaydet("es_hiz_PD", es[es.PD == 1].Speed_01.mean(), "Eşleştirmeli PD hız ort.", K4, C4)
kaydet("es_hiz_CO", es[es.PD == 0].Speed_01.mean(), "Eşleştirmeli kontrol hız ort.", K4, C4)
kaydet("es_hiz_p", stats.ttest_ind(es[es.PD == 1].Speed_01, es[es.PD == 0].Speed_01).pvalue, "Eşleştirmeli hız Student p", K4, C4)
for y, ad in [("CV_ana", "ana"), ("CV_cop", "cop")]:
    a, b = es.loc[es.PD == 1, y], es.loc[es.PD == 0, y]
    sp = np.sqrt(((len(a) - 1) * a.var() + (len(b) - 1) * b.var()) / (len(a) + len(b) - 2))
    kaydet(f"es_{ad}", a.mean() - b.mean(), f"Eşleştirmeli fark {y}", K4, C4)
    kaydet(f"es_{ad}_p", stats.ttest_ind(a, b).pvalue, f"Eşleştirmeli Student p {y}", K4, C4)
    kaydet(f"es_{ad}_d", (a.mean() - b.mean()) / sp, f"Cohen d {y}", K4, C4)
kaydet("patoz_fark", 5.0 - 3.6, "Patoz 2023 bildirilen PD−kontrol (5,0 − 3,6)", "hucre4_patoz_tekrari.py (PATOZ sabiti, makaleden)", "Patoz 2023")

# --- Tüm örneklem modelleri
K5, C5 = "hucre5 / e3_e9_saglamlik.py", "tablo_e_cekirdek.csv, e3_e9_cikti.txt"
for y, ad in [("CV_ana", "ana"), ("CV_cop", "cop")]:
    coef(f"M0_{ad}", fit(f"{y} ~ PD + C(Study)", t), "PD", f"M0 {y}", K5, C5)
    coef(f"M1_{ad}", fit(f"{y} ~ PD + Speed_01 + C(Study)", t), "PD", f"M1 {y}", K5, C5)
    coef(f"spline_{ad}", fit(f'{y} ~ PD + cr(Speed_01, df=3, constraints="center") + C(Study)', t), "PD", f"M1 spline {y}", K5, C5)
    lm = fit(f"np.log({y}) ~ PD + Speed_01 + C(Study)", t)
    kaydet(f"log_{ad}", 100 * (np.exp(lm.params["PD"]) - 1), f"M1 log(CV) % fark {y}", K5, C5)
    ps = smf.logit("PD ~ Speed_01 + C(Study)", data=t).fit(disp=0).predict(t)
    w = np.where(t.PD == 1, 1 - ps, ps)
    coef(f"ow_{ad}", smf.wls(f"{y} ~ PD", data=t, weights=w).fit(cov_type="HC3", use_t=True), "PD", f"Örtüşme ağırlıklı {y}", K5, C5)
coef("M1_ana_yas", fit("CV_ana ~ PD + Speed_01 + Age + C(Study)", t), "PD", "M1 + yaş CV_ana", "hucre6_dogrulama.txt (betik yok)", "hucre6_dogrulama.txt")
# aracılık (bootstrap, e3_e9 ile aynı sıra: önce CV_ana sonra CV_cop, tek rng)
rng = np.random.default_rng(4011)
for y, ad in [("CV_ana", "ana"), ("CV_cop", "cop")]:
    def parca(v):
        a_ = smf.ols("Speed_01 ~ PD + C(Study)", data=v).fit().params["PD"]
        m_ = smf.ols(f"{y} ~ PD + Speed_01 + C(Study)", data=v).fit()
        top = smf.ols(f"{y} ~ PD + C(Study)", data=v).fit().params["PD"]
        return top, m_.params["PD"], a_ * m_.params["Speed_01"]
    top, dog, dol = parca(t)
    bs = np.array([parca(t.iloc[rng.integers(0, len(t), len(t))]) for _ in range(2000)])
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    kaydet(f"dolayli_{ad}", dol, f"Dolaylı etki (hız) {y}", K5, C5)
    kaydet(f"dolayli_{ad}_alt", lo[2], f"Dolaylı etki alt {y}", K5, C5)
    kaydet(f"dolayli_{ad}_ust", hi[2], f"Dolaylı etki üst {y}", K5, C5)
    kaydet(f"oran_{ad}", 100 * dol / top, f"Aracılık oranı % {y}", K5, C5)


def dl(b, se):
    w = 1 / se ** 2
    sabit = (w * b).sum() / w.sum()
    Q = (w * (b - sabit) ** 2).sum()
    df = len(b) - 1
    tau2 = max(0, (Q - df) / (w.sum() - (w ** 2).sum() / w.sum()))
    wr = 1 / (se ** 2 + tau2)
    est = (wr * b).sum() / wr.sum()
    s = np.sqrt(1 / wr.sum())
    return est, est - 1.96 * s, est + 1.96 * s, max(0, (Q - df) / Q) * 100 if Q > 0 else 0


for ad, f, terim, v in [("dl_M1", "CV_ana ~ PD + Speed_01", "PD", t),
                        ("dl_sid", "CV_ana ~ UPDRS10 + Speed_01", "UPDRS10", pdg.dropna(subset=["UPDRS"]))]:
    b, se = [], []
    for s in ["Ga", "Ju", "Si"]:
        m = fit(f, v[v.Study == s])
        b.append(m.params[terim]); se.append(m.bse[terim])
    est, lo, hi, i2 = dl(np.array(b), np.array(se))
    for k_, x in zip(["", "_alt", "_ust", "_I2"], [est, lo, hi, i2]):
        kaydet(ad + k_, x, f"DerSimonian–Laird {ad}{k_}", K5, C5)

# --- Seçim yanlılığı
K6, C6 = "hucre6 / e3_e9_saglamlik.py (E6)", "hucre6_cikti.txt, e3_e9_cikti.txt"
ic, dis = pdg[pdg.Patoz_araliginda], pdg[~pdg.Patoz_araliginda]
kaydet("dis_n", len(dis), "Aralık dışı PD", K6, C6)
kaydet("dis_yavas", int((pdg.Speed_01 < 1.0).sum()), "Yavaş (<1,0) PD", K6, C6)
kaydet("dis_hizli", int((pdg.Speed_01 > 1.3).sum()), "Hızlı (>1,3) PD", K6, C6)
kaydet("dis_yas", dis.Age.mean(), "Aralık dışı PD yaş ort.", K6, C6)
kaydet("ic_yas", ic.Age.mean(), "Aralıktaki PD yaş ort.", K6, C6)
kaydet("dis_yas_p", stats.ttest_ind(dis.Age, ic.Age, equal_var=False).pvalue, "Yaş Welch p", K6, C6)
m = fit("UPDRS ~ Patoz_araliginda + Age + C(Study)", pdg.dropna(subset=["UPDRS"]))
a_, b_ = m.conf_int().loc["Patoz_araliginda[T.True]"]
kaydet("dis_updrs", -m.params["Patoz_araliginda[T.True]"], "UPDRS dışı−içi, yaş+kohort ayarlı", K6, C6)
kaydet("dis_updrs_alt", -b_, "alt", K6, C6)
kaydet("dis_updrs_ust", -a_, "üst", K6, C6)
kaydet("dis_updrs_p", m.pvalues["Patoz_araliginda[T.True]"], "p", K6, C6)
kaydet("dis_updrs_ham", dis.UPDRS.mean() - ic.UPDRS.mean(), "UPDRS dışı−içi ayarsız", K6, C6)
kaydet("dis_updrs_ham_p", stats.ttest_ind(dis.UPDRS.dropna(), ic.UPDRS.dropna(), equal_var=False).pvalue, "UPDRS ayarsız Welch p", K6, C6)
for y, ad in [("CV_ana", "ana"), ("CV_cop", "cop")]:
    kaydet(f"dis_{ad}", dis[y].mean() - ic[y].mean(), f"{y} dışı−içi", K6, C6)
    kaydet(f"dis_{ad}_p", stats.ttest_ind(dis[y], ic[y], equal_var=False).pvalue, f"{y} Welch p", K6, C6)
kaydet("dis_hy_p", fit("HoehnYahr ~ Patoz_araliginda + Age + C(Study)", pdg).pvalues["Patoz_araliginda[T.True]"], "H&Y yaş ayarlı p", K6, C6)
etk = []
for y in ["CV_ana", "CV_cop"]:
    etk.append(fit(f"{y} ~ PD * Patoz_araliginda + Speed_01 + C(Study)", t).pvalues["PD:Patoz_araliginda[T.True]"])
    etk.append(fit(f"{y} ~ UPDRS10 * Patoz_araliginda + Speed_01 + C(Study)", pdg.dropna(subset=["UPDRS"])).pvalues["UPDRS10:Patoz_araliginda[T.True]"])
kaydet("etk_min", min(etk), "Etkileşim p en küçük (4 model)", K6, C6)
kaydet("etk_max", max(etk), "Etkileşim p en büyük (4 model)", K6, C6)

# --- Şiddet
K7, C7 = "hucre6 / e3_e9_saglamlik.py", "tablo_siddet_modelleri.csv, tablo_e_cekirdek.csv, e3_e9_cikti.txt"
pu = pdg.dropna(subset=["UPDRS"])
coef("sid_ana", fit("CV_ana ~ UPDRS10 + Speed_01 + C(Study)", pu), "UPDRS10", "Şiddet CV_ana", K7, C7)
coef("sid_cop", fit("CV_cop ~ UPDRS10 + Speed_01 + C(Study)", pu), "UPDRS10", "Şiddet CV_cop", K7, C7)
rng = np.random.default_rng(4011)
bs = [smf.ols("CV_ana ~ UPDRS10 + Speed_01 + C(Study)", data=pu.iloc[rng.integers(0, len(pu), len(pu))]).fit().params["UPDRS10"] for _ in range(2000)]
kaydet("sid_boot_alt", np.percentile(bs, 2.5), "Şiddet bootstrap alt", "hucre6_secim_yanliligi_siddet.py", "tablo_siddet_modelleri.csv")
kaydet("sid_boot_ust", np.percentile(bs, 97.5), "Şiddet bootstrap üst", "hucre6_secim_yanliligi_siddet.py", "tablo_siddet_modelleri.csv")
coef("sid_hizsiz", fit("CV_ana ~ UPDRS10 + C(Study)", pu), "UPDRS10", "Şiddet hız ayarsız", K7, C7)
coef("sid_yas", fit("CV_ana ~ UPDRS10 + Speed_01 + Age + C(Study)", pu), "UPDRS10", "Şiddet + yaş", "hucre6_dogrulama.txt (betik yok)", "hucre6_dogrulama.txt")
coef("sid_spline", fit('CV_ana ~ UPDRS10 + cr(Speed_01, df=3, constraints="center") + C(Study)', pu), "UPDRS10", "Şiddet spline", K7, C7)
lm = fit("np.log(CV_ana) ~ UPDRS10 + Speed_01 + C(Study)", pu)
kaydet("sid_log", 100 * (np.exp(lm.params["UPDRS10"]) - 1), "Şiddet log % / 10 puan", K7, C7)
kaydet("sid_log_p", lm.pvalues["UPDRS10"], "Şiddet log p", K7, C7)
m0 = smf.ols("CV_ana ~ UPDRS10 + Speed_01 + C(Study)", data=pu).fit()
cook = m0.get_influence().cooks_distance[0]
uc = pu.iloc[np.argsort(cook)[-3:]].ID.tolist()
coef("sid_etkili", fit("CV_ana ~ UPDRS10 + Speed_01 + C(Study)", pu[~pu.ID.isin(uc)]), "UPDRS10", f"Şiddet, en etkili 3 (Cook) çıkarılmış {uc}", "hucre6_dogrulama.txt (betik yok)", "hucre6_dogrulama.txt")
art = smf.ols("CV_ana ~ Speed_01 + C(Study)", data=pu).fit().resid
r_, p_ = stats.spearmanr(art, pu.UPDRS)
kaydet("sid_spearman", r_, "Hız+kohort artıkları–UPDRS Spearman", "hucre6_dogrulama.txt (betik yok)", "hucre6_dogrulama.txt")
kaydet("sid_spearman_p", p_, "Spearman p", "hucre6_dogrulama.txt (betik yok)", "hucre6_dogrulama.txt")
ik = [fit("CV_ana ~ UPDRSM10 + Speed_01 + C(Study)", pdg.dropna(subset=["UPDRSM"])).pvalues["UPDRSM10"],
      fit("CV_ana ~ HoehnYahr + Speed_01 + C(Study)", pdg).pvalues["HoehnYahr"]]
h = multipletests(ik, method="holm")[1]
kaydet("holm_motor", h[0], "Holm p UPDRS motor", K7, C7)
kaydet("holm_hy", h[1], "Holm p H&Y", K7, C7)
kaydet("mde", fit("CV_ana ~ UPDRS10 + Speed_01 + C(Study)", pu).bse["UPDRS10"] * (stats.norm.ppf(0.975) + stats.norm.ppf(0.8)), "%80 güç en küçük eğim", K7, C7)

# --- Eşik duyarlılığı
e11 = pd.read_csv(A / "e11_kisi_cv_esik.csv")
K8, C8 = "e11_esik_duyarliligi.py", "tablo_e11_esik_duyarliligi.csv"
m1s, sds, sd_sig, m1_sig = [], [], [], []
taban = t.drop(columns=["n_aralik", "ort_s"])
for e in e11.esik.unique():
    v = taban.merge(e11[e11.esik == e][["ID", "CV"]], on="ID").dropna(subset=["CV"])
    m = fit("CV ~ PD + Speed_01 + C(Study)", v)
    s = fit("CV ~ UPDRS10 + Speed_01 + C(Study)", v[v.PD == 1].dropna(subset=["UPDRS"]))
    m1s.append(m.params["PD"]); sds.append(s.params["UPDRS10"])
    m1_sig.append(m.conf_int().loc["PD"][0] > 0)
    if s.conf_int().loc["UPDRS10"][0] > 0:
        sd_sig.append(e)
kaydet("esik_sayi", e11.esik.nunique(), "Eşik sayısı", K8, C8)
kaydet("esik_m1_min", min(m1s), "Eşikler arası M1 en küçük", K8, C8)
kaydet("esik_m1_max", max(m1s), "Eşikler arası M1 en büyük", K8, C8)
kaydet("esik_m1_sig", int(sum(m1_sig)), "M1 GA'sı 0'ı dışlayan eşik sayısı", K8, C8)
kaydet("esik_sid_min", min(sds), "Şiddet en küçük", K8, C8)
kaydet("esik_sid_max", max(sds), "Şiddet en büyük", K8, C8)
kaydet("esik_sid_sig", len(sd_sig), f"Şiddet GA'sı 0'ı dışlayan eşikler: {sd_sig}", K8, C8)

# --- Kalite kuralı olmadan (sınırlılıklar)
coef("kuralsiz_M1", fit("CV_kuralsiz ~ PD + Speed_01 + C(Study)", t), "PD", "0,10 s kuralı yok M1", "hucre3 (CV_kuralsiz)", "tablo_duyarlilik_ozeti.csv")
coef("kuralsiz_sid", fit("CV_kuralsiz ~ UPDRS10 + Speed_01 + C(Study)", pu), "UPDRS10", "0,10 s kuralı yok şiddet", "hucre3 (CV_kuralsiz)", "tablo_duyarlilik_ozeti.csv")

# ======================================================================= E12
e12 = pd.read_csv(A / "e12_kisi_cv_yontem.csv")
K9, C9 = "e12_olay_yontemleri.py", "e12_kisi_cv_yontem.csv / tablo_e12_olay_yontemleri.csv"
y0 = e12[e12.yontem == "Y0_20N"].set_index("ID").CV
for y in ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]:
    v = taban.merge(e12[e12.yontem == y][["ID", "CV", "ort_s"]], on="ID").dropna(subset=["CV"])
    kaydet(f"e12_{y}_ort", v.ort_s.mean(), f"E12 {y} ort. tek destek", K9, C9)
    coef(f"e12_{y}_M1", fit("CV ~ PD + Speed_01 + C(Study)", v), "PD", f"E12 {y} M1", K9, C9)
    coef(f"e12_{y}_sid", fit("CV ~ UPDRS10 + Speed_01 + C(Study)", v[v.PD == 1].dropna(subset=["UPDRS"])), "UPDRS10", f"E12 {y} şiddet", K9, C9)
    cy = v.set_index("ID").CV.reindex(y0.index)
    ok = cy.notna()
    kaydet(f"e12_{y}_icc", icc21(np.c_[y0[ok].values, cy[ok].values]), f"E12 {y} ICC Y0 ile", K9, C9)
kaydet("e12_M1_sig", sum(V[f"e12_{y}_M1_alt"]["deger"] > 0 for y in ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]), "E12 M1 GA>0 yöntem sayısı", K9, C9)
kaydet("e12_sid_sig", sum(V[f"e12_{y}_sid_alt"]["deger"] > 0 for y in ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]), "E12 şiddet GA>0 yöntem sayısı", K9, C9)

# ======================================================================= E13 / E14 (WearGait-PD)
K10, C10 = "e13_analiz.py", "e13a_olay_hatalari.csv / e13b_donus_kayit.csv / e13c_kisi_cv.csv"
oh = pd.read_csv(A / "e13a_olay_hatalari.csv")
for y in ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]:
    e = oh[oh.yontem == y].sure_hata_ms
    kaydet(f"e13a_{y}_n", len(e), f"E13a {y} aralık", K10, C10)
    kaydet(f"e13a_{y}_sapma", e.mean(), f"E13a {y} sapma ms", K10, C10)
    kaydet(f"e13a_{y}_sd", e.std(), f"E13a {y} SD", K10, C10)
    kaydet(f"e13a_{y}_omh", e.abs().mean(), f"E13a {y} OMH", K10, C10)
    kaydet(f"e13a_{y}_ba_alt", e.mean() - 1.96 * e.std(), f"E13a {y} BA alt", K10, C10)
    kaydet(f"e13a_{y}_ba_ust", e.mean() + 1.96 * e.std(), f"E13a {y} BA üst", K10, C10)
    kaydet(f"e13a_{y}_ici", oh[oh.yontem == y].groupby(["ID", "gorev"]).sure_hata_ms.std().median(), f"E13a {y} kişi içi SD medyan", K10, C10)
dn = pd.read_csv(A / "e13b_donus_kayit.csv")
for g in ["SelfPace", "SelfPace_matTURN"]:
    v = dn[(dn.gorev == g) & (dn.esik == 1.25)]
    TP, FP, FN, TN = v.TP.sum(), v.FP.sum(), v.FN.sum(), v.TN.sum()
    a_ = np.r_[np.ones(TP), np.zeros(FN), np.ones(FP), np.zeros(TN)].astype(bool)
    b_ = np.r_[np.ones(TP + FN), np.zeros(FP + TN)].astype(bool)
    po = (a_ == b_).mean(); pe = a_.mean() * b_.mean() + (1 - a_.mean()) * (1 - b_.mean())
    for k_, x in [("kayit", len(v)), ("duy", TP / (TP + FN)), ("ozg", TN / (TN + FP)), ("pkd", TP / (TP + FP)), ("kappa", (po - pe) / (1 - pe)),
                  ("bulunan", v.n_bulunan.mean()), ("video", v.n_video.mean())]:
        kaydet(f"e13b_{g}_{k_}", x, f"E13b {g} {k_} (eşik 1,25)", K10, C10)
kap = []
for es_ in sorted(dn.esik.unique()):
    v = dn[(dn.gorev == "SelfPace") & (dn.esik == es_)]
    TP, FP, FN, TN = v.TP.sum(), v.FP.sum(), v.FN.sum(), v.TN.sum()
    a_ = np.r_[np.ones(TP), np.zeros(FN), np.ones(FP), np.zeros(TN)].astype(bool)
    b_ = np.r_[np.ones(TP + FN), np.zeros(FP + TN)].astype(bool)
    po = (a_ == b_).mean(); pe = a_.mean() * b_.mean() + (1 - a_.mean()) * (1 - b_.mean())
    kap.append((po - pe) / (1 - pe))
kaydet("e13b_kappa_min", min(kap), "E13b SP kappa en küçük (1,0–2,25)", K10, C10)
kaydet("e13b_kappa_max", max(kap), "E13b SP kappa en büyük", K10, C10)

yol = pd.read_csv(A / "e13_ek_yol_cv.csv")
kc = pd.read_csv(A / "e13c_kisi_cv.csv")
hz = pd.read_csv(A / "e14_kisi_hiz_tam.csv")[["ID", "Hiz_ham", "Hiz_tam"]]
w = yol.merge(kc[["ID", "CV_ana", "CV_video"]], on="ID", how="left").merge(hz, on="ID", how="left")
w["U3_10"] = w.UPDRS3 / 10
K11, C11 = "e13_analiz.py / e13_ek_yol_cv.py / e14_hiz.py", "e13c_kisi_cv.csv, e13_ek_yol_cv.csv, e14_kisi_hiz_tam.csv"
kaydet("wg_nPD", int((w.PD == 1).sum()), "WearGait PD", K11, C11)
kaydet("wg_nCO", int((w.PD == 0).sum()), "WearGait kontrol", K11, C11)
kaydet("wg_hiz_n", int(w.Hiz.notna().sum()), "PKMAS hızı olan", K11, C11)
kaydet("wg_insole_cv", kc.CV_ana.mean(), "Tabanlık CV ort. (SelfPace)", K11, C11)
kaydet("wg_yol_cv", w.CV_yol.mean(), "Yürüme yolu CV ort.", K11, C11)
kaydet("wg_yol_n_med", w.n_yol.median(), "Yürüme yolu aralık medyanı", K11, C11)
o = w.dropna(subset=["Hiz", "Hiz_ham"])
kaydet("wg_hiz_r", np.corrcoef(o.Hiz, o.Hiz_ham)[0, 1], "Hesaplanan–PKMAS hız r", K11, C11)
kaydet("wg_hiz_fark", (o.Hiz_ham - o.Hiz).mean(), "Hesaplanan − PKMAS ort. fark", K11, C11)
wp = w[w.PD == 1]
for ad, f, v in [
        ("c_ana_M0", "CV_ana ~ PD + C(Site)", w), ("c_ana_M1", "CV_ana ~ PD + Hiz + C(Site)", w), ("c_ana_sid", "CV_ana ~ U3_10 + Hiz + C(Site)", wp),
        ("c_vid_M1", "CV_video ~ PD + Hiz + C(Site)", w), ("c_vid_sid", "CV_video ~ U3_10 + Hiz + C(Site)", wp),
        ("y_M0", "CV_yol ~ PD + C(Site)", w), ("y_M0_hizli", "CV_yol ~ PD + C(Site)", w.dropna(subset=["Hiz"])),
        ("y_M1", "CV_yol ~ PD + Hiz + C(Site)", w), ("y_sid0", "CV_yol ~ U3_10 + C(Site)", wp),
        ("y_sid0_hizli", "CV_yol ~ U3_10 + C(Site)", wp.dropna(subset=["Hiz"])), ("y_sid1", "CV_yol ~ U3_10 + Hiz + C(Site)", wp),
        ("t_M1", "CV_yol ~ PD + Hiz_tam + C(Site)", w), ("t_sid", "CV_yol ~ U3_10 + Hiz_tam + C(Site)", wp),
        ("t_sid_yas", "CV_yol ~ U3_10 + Hiz_tam + Yas + C(Site)", wp), ("t_ana_sid", "CV_ana ~ U3_10 + Hiz_tam + C(Site)", wp)]:
    terim = "PD" if "PD +" in f else "U3_10"
    gerek = [c for c in ["CV_ana", "CV_video", "CV_yol", "Hiz", "Hiz_tam", "U3_10", "Yas"] if re.search(rf"\b{c}\b", f)]
    coef(ad, fit(f, v.dropna(subset=gerek)), terim, f"WearGait {f}", K11, C11)
p_ = wp.dropna(subset=["Hiz_tam", "UPDRS3", "Yas"]).copy()
p_["disi"] = (~p_.Hiz_tam.between(1.0, 1.3)).astype(int)
coef("wg_sec", fit("UPDRS3 ~ disi + Yas + C(Site)", p_), "disi", "WearGait seçim, yaş ayarlı", K11, C11)
kaydet("wg_sec_n", int((~wp.Hiz_tam.between(1.0, 1.3)).sum()), "WearGait aralık dışı PD", K11, C11)



# ======================================================================= E15 / E16 (19 Aralık, post hoc)
def e15_e16():
    K15, C15 = "e15_rastgele_pencere.py / e15_ozet.py", "e15_rastgele_icc.csv (tekrar düzeyi), yeniden: kişi olaylarından"
    # deterministik ICC'ler olay dosyalarından burada yeniden (yukarıdaki Ya, Yc ile aynı tek/çift CV)
    kaydet("e15_yok", icc21(Ya), "E15 silme yok ICC", K15, C15)
    kaydet("e15_alg", icc21(Yc), "E15 algoritma ICC", K15, C15)
    sys.path.insert(0, str(A))
    Kk = []
    for k in t.ID:
        s = ol[k]["sol_tek_destek"]
        m = len(s) - len(donus_disi(s, don.loc[k, "pencereler"]))
        x = pd.Series(s[:, 1])
        med = x.rolling(15, center=True, min_periods=5).median()
        mad = (x - med).abs().rolling(15, center=True, min_periods=5).median() * 1.4826
        z = np.nan_to_num(np.abs(((x - med) / mad.clip(lower=0.02)).to_numpy()), nan=-1)
        tut = np.ones(len(s), bool)
        if m:
            tut[np.argsort(-z)[:m]] = False
        Kk.append([cv(s[tut, 1][0::2]), cv(s[tut, 1][1::2])])
    kaydet("e15_kirp", icc21(np.array(Kk)), "E15 aykırı kırpma ICC", K15, C15)
    yarim = []
    for k in t.ID:
        c = donus_disi(ol[k]["sol_tek_destek"], don.loc[k, "pencereler"])[:, 1]
        h = len(c) // 2
        yarim.append([cv(c[:h]), cv(c[h:])])
    kaydet("e15_yari_alg", icc21(np.array(yarim)), "E15 ilk/ikinci yarı algoritma ICC", K15, C15)
    r = pd.read_csv(A / "e15_rastgele_icc.csv")
    for sut, ad in [("icc_rastgele", "r"), ("icc_yari_rastgele", "y"), ("icc_blok", "b")]:
        a_ = V["e15_alg"]["deger"] if ad != "y" else V["e15_yari_alg"]["deger"]
        kaydet(f"e15_{ad}_med", r[sut].median(), f"E15 {sut} medyan (2000)", K15, C15)
        kaydet(f"e15_{ad}_lo", np.percentile(r[sut], 2.5), f"E15 {sut} %2,5", K15, C15)
        kaydet(f"e15_{ad}_hi", np.percentile(r[sut], 97.5), f"E15 {sut} %97,5", K15, C15)
        kaydet(f"e15_{ad}_yuz", 100 * np.mean(r[sut] < a_), f"E15 {sut} yüzdelik", K15, C15)
        kaydet(f"e15_{ad}_p", (1 + np.sum(r[sut] >= a_)) / (len(r) + 1), f"E15 {sut} tek yönlü p", K15, C15)
    kaydet("e15_delta", V["e15_alg"]["deger"] - V["e15_r_med"]["deger"], "E15 ΔICC", K15, C15)
    tb = pd.read_csv(A / "tablo_e15_rastgele_pencere.csv").iloc[0]["ΔICC %95 GA"].split("–")
    kaydet("e15_delta_lo", float(tb[0]), "E15 ΔICC GA alt (bootstrap; tablo, 3 ondalık)", K15, "tablo_e15_rastgele_pencere.csv")
    kaydet("e15_delta_hi", float(tb[1]), "E15 ΔICC GA üst", K15, "tablo_e15_rastgele_pencere.csv")

    K16, C16 = "e16_video_cv.py", "e16_kisi_cv.csv (kişi düzeyi)"
    kc16 = pd.read_csv(A / "e16_kisi_cv.csv")
    for g, gg in [("SelfPace", "sp"), ("SelfPace_matTURN", "mt")]:
        v = kc16[kc16.gorev == g].dropna(subset=["CV_tum", "CV_alg", "CV_vid"])
        for x, ad in [("CV_alg", "alg"), ("CV_tum", "yok"), ("CV_birlesim", "bir"), ("CV_kesisim", "kes")]:
            w = v.dropna(subset=[x])
            f_ = w[x] - w.CV_vid
            rb = np.random.default_rng(4011)
            bs = []
            for _ in range(2000):
                ix = rb.integers(0, len(w), len(w))
                bs.append((icc21(np.c_[w[x].values[ix], w.CV_vid.values[ix]]), f_.values[ix].mean()))
            lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
            for kk, val in [("n", len(w)), ("icc", icc21(np.c_[w[x], w.CV_vid])), ("icc_lo", lo[0]), ("icc_hi", hi[0]),
                            ("bias", f_.mean()), ("bias_lo", lo[1]), ("bias_hi", hi[1]),
                            ("loa_lo", f_.mean() - 1.96 * f_.std()), ("loa_hi", f_.mean() + 1.96 * f_.std()), ("mad", f_.abs().mean())]:
                kaydet(f"e16_{gg}_{ad}_{kk}", val, f"E16 {g} {x} vs CV_vid {kk}", K16, C16)
        o = kc16[kc16.gorev == g]
        kaydet(f"e16_{gg}_kacan", 100 * o.n_kacan.sum() / o.n_bolum.sum(), f"E16 {g} kaçan video dönüş %", K16, C16)
        kaydet(f"e16_{gg}_fazla", 100 * o.n_fazla.sum() / o.n_pencere.sum(), f"E16 {g} fazla pencere %", K16, C16)

    # E16 ek (hakem listesi, 20 Aralık): olay paydaları, BA uyum sınırı GA'ları, orantılı yanlılık, oran ölçeği
    from scipy import stats as _st
    K16b = "e16b_ek_uyum.py"
    for g, gg in [("SelfPace", "sp"), ("SelfPace_matTURN", "mt")]:
        o = kc16[kc16.gorev == g]
        for kk, val in [("kayit", len(o)), ("bolum", o.n_bolum.sum()), ("kacan_n", o.n_kacan.sum()),
                        ("pencere", o.n_pencere.sum()), ("fazla_n", o.n_fazla.sum())]:
            kaydet(f"e16_{gg}_{kk}", val, f"E16 {g} olay sayısı {kk}", K16, C16)
        for ref, rr in [("CV_vid", "vid"), ("CV_vid50", "vid50")]:
            w = o.dropna(subset=["CV_alg", ref])
            fa = (w.CV_alg - w[ref]).to_numpy(); mm = ((w.CV_alg + w[ref]) / 2).to_numpy()
            n_, b_, s_ = len(fa), fa.mean(), fa.std(ddof=1)
            se_ = np.sqrt(s_**2 / n_ + 1.96**2 * s_**2 / (2 * (n_ - 1))); tq_ = _st.t.ppf(0.975, n_ - 1)
            lo_, hi_ = b_ - 1.96 * s_, b_ + 1.96 * s_
            lr_ = _st.linregress(mm, fa); t2_ = _st.t.ppf(0.975, n_ - 2)
            for kk, val in [("n", n_), ("loa_lo", lo_), ("loa_lo_lo", lo_ - tq_ * se_), ("loa_lo_hi", lo_ + tq_ * se_),
                            ("loa_hi", hi_), ("loa_hi_lo", hi_ - tq_ * se_), ("loa_hi_hi", hi_ + tq_ * se_), ("loa_gen", hi_ - lo_),
                            ("egim", lr_.slope), ("egim_lo", lr_.slope - t2_ * lr_.stderr), ("egim_hi", lr_.slope + t2_ * lr_.stderr),
                            ("egim_p", lr_.pvalue), ("rho", _st.spearmanr(mm, np.abs(fa))[0]), ("rho_p", _st.spearmanr(mm, np.abs(fa))[1])]:
                kaydet(f"e16b_{gg}_{rr}_{kk}", val, f"E16b {g} alg vs {ref} {kk}", K16b, C16)
        w = o.dropna(subset=["CV_alg", "CV_vid"])
        lf = np.log(w.CV_alg.to_numpy()) - np.log(w.CV_vid.to_numpy())
        kaydet(f"e16b_{gg}_oran_lo", np.exp(lf.mean() - 1.96 * lf.std(ddof=1)), f"E16b {g} oran UyS alt", K16b, C16)
        kaydet(f"e16b_{gg}_oran_hi", np.exp(lf.mean() + 1.96 * lf.std(ddof=1)), f"E16b {g} oran UyS üst", K16b, C16)
        kaydet(f"e16b_{gg}_log_rho", _st.spearmanr((w.CV_alg + w.CV_vid) / 2, np.abs(lf))[0], f"E16b {g} log ölçek rho", K16b, C16)
    # CV karşılaştırmasından çıkan kayıtlar (SelfPace)
    o = kc16[kc16.gorev == "SelfPace"]
    top_az = o.CV_tum.isna(); alg_az = o.CV_tum.notna() & o.CV_alg.isna()
    vid_az = o.CV_tum.notna() & o.CV_alg.notna() & o.CV_vid.isna(); kal = o.CV_alg.notna() & o.CV_vid.notna()
    for kk, val in [("cik_top", top_az.sum()), ("cik_alg", alg_az.sum()), ("cik_vid", vid_az.sum()),
                    ("cik_alg_med", o[alg_az].n_alg_sil.median()), ("cik_vid_med", o[alg_az].n_vid_sil.median()),
                    ("cik_alg_oran", 100 * (o[alg_az].n_alg_sil / o[alg_az].n_taban).median()),
                    ("kal_alg_oran", 100 * (o[kal].n_alg_sil / o[kal].n_taban).median())]:
        kaydet(f"e16_sp_{kk}", val, f"E16 SelfPace çıkan kayıtlar {kk}", "e16b_ek_uyum.py", C16)
    kr = pd.read_csv(A / "tablo_e16_karar.csv")
    for g, gg in [("SelfPace", "sp"), ("SelfPace_matTURN", "mt")]:
        q = kr[(kr["Görev"] == g) & (kr["Referans"] == "CV_vid")].iloc[0]
        for kk, sut in [("r_icc", "Rastgele ICC medyan"), ("r_icc_lo", "Rastgele ICC %2,5"), ("r_icc_hi", "Rastgele ICC %97,5"), ("r_mad", "Rastgele OMF medyan")]:
            kaydet(f"e16_{gg}_{kk}", q[sut], f"E16 {g} {sut} (rastgele; tablo)", K16, "tablo_e16_karar.csv")


e15_e16()

def e17():
    """E17: olay dosyasından ve kişi tablolarından yeniden hesaplama (tablo_e17_*.csv ve e17_ekler.py kullanılmaz)."""
    K17, C17 = "e17_ekler.py", "tablo_e17_modeller.csv / tablo_e17_diger.csv"
    q = t[["ID", "Study", "PD", "Age", "Gender", "Speed_01", "UPDRS", "UPDRSM", "CV_kuralsiz"]].copy()
    q["U"], q["UM"], q["UN"], q["kadin"] = q.UPDRS / 10, q.UPDRSM / 10, (q.UPDRS - q.UPDRSM) / 10, (q.Gender == 2) * 1
    sol = {k: np.asarray(ol[k]["sol_tek_destek"])[:, 1] for k in q.ID}
    sag = {k: np.asarray(ol[k]["sag_tek_destek"])[:, 1] for k in q.ID}
    q["sol"] = [cv(sol[k]) for k in q.ID]
    q["sagcv"] = [cv(sag[k]) for k in q.ID]
    q["bir"] = [cv(np.concatenate([sol[k], sag[k]])) for k in q.ID]
    q["ort"] = q[["sol", "sagcv"]].mean(axis=1)
    q["m"] = [len(sol[k]) for k in q.ID]
    q["ilk"] = [cv(sol[k][:60]) if len(sol[k]) >= 60 else np.nan for k in q.ID]
    dg = []
    for k in q.ID:
        r = ol[k]["duruslar"]
        r = r.loc[r.ayak == "sag", "bas_t"].sort_values().to_numpy()
        dg.append(cv(r[1:] - r[:-1]))
    q["dongu"] = dg
    q["ag"] = q.m - 1
    q["hm"] = q.Speed_01 - q.Speed_01.mean()

    def wfit(f, v, a):
        return (smf.wls(f, data=v, weights=v[a]) if a else smf.ols(f, data=v)).fit(cov_type="HC3", use_t=True)

    kural = (q.CV_kuralsiz - q.sol).abs() > 1e-6
    for ad, y, v, a, ek in [("ana", "sol", q, None, ""), ("sag", "sagcv", q, None, ""), ("bir", "bir", q, None, ""), ("ort", "ort", q, None, ""),
                            ("agr", "sol", q, "ag", ""), ("nes", "sol", q, None, " + m"), ("n75", "sol", q[q.m >= 75], None, ""),
                            ("ilk", "ilk", q[q.ilk.notna()], None, ""), ("yc", "sol", q, None, " + Age + kadin"),
                            ("kur", "sol", q[~kural], None, ""), ("don", "dongu", q, None, "")]:
        coef(f"e17_{ad}_M1", wfit(f"{y} ~ PD + Speed_01 + C(Study){ek}", v, a), "PD", f"E17 M1 {ad}", K17, C17)
        coef(f"e17_{ad}_sid", wfit(f"{y} ~ U + Speed_01 + C(Study){ek}", v[(v.PD == 1) & v.U.notna()], a), "U", f"E17 şiddet {ad}", K17, C17)
    h = q[(q.PD == 1) & q.U.notna()]
    coef("e17_mot", wfit("sol ~ UM + Speed_01 + C(Study)", h, None), "UM", "Motor UPDRS eğimi", K17, C17)
    coef("e17_mdis", wfit("sol ~ UN + Speed_01 + C(Study)", h, None), "UN", "Motor dışı UPDRS eğimi", K17, C17)
    e = wfit("sol ~ PD + hm + PD:hm + C(Study)", q, None)
    coef("e17_txh", e, "PD:hm", "Tanı × hız", K17, C17)
    coef("e17_txh_ort", e, "PD", "Ortalama hızda PD farkı", K17, C17)
    coef("e17_uxh", wfit("sol ~ U + hm + U:hm + C(Study)", h, None), "U:hm", "UPDRS × hız", K17, C17)
    kaydet("e17_solsag", stats.spearmanr(q.sol, q.sagcv)[0], "Sol–sağ CV Spearman", K17, C17)
    a1, a0 = int(kural[q.PD == 1].sum()), int(kural[q.PD == 0].sum())
    kaydet("e17_kural_PD", a1, "0,10 s kuralıyla CV'si değişen PD", K17, C17)
    kaydet("e17_kural_CO", a0, "0,10 s kuralıyla CV'si değişen kontrol", K17, C17)
    kaydet("e17_kural_p", stats.fisher_exact([[a1, len(pdg) - a1], [a0, len(ko) - a0]])[1], "Fisher", K17, C17)
    # WearGait
    y = pd.read_csv(A / "e13_ek_yol_cv.csv").merge(pd.read_csv(A / "e14_kisi_hiz.csv"), on="ID", how="left")
    y["h"] = y.Hiz.where(y.Hiz.notna(), y.Hiz_ham)
    y["U"], y["ag"], y["yz"] = y.UPDRS3 / 10, y.n_yol - 1, y.Hiz.notna() * 1
    z = y[(y.PD == 1) & y.UPDRS3.notna()].reset_index(drop=True)
    F = "CV_yol ~ U + h + C(Site)"
    ck = smf.ols(F, data=z).fit().get_influence().cooks_distance[0]
    en3 = np.argsort(ck)[-3:]
    kal = z.drop(index=en3)
    for ad, v, a, f in [("w_ana", z, None, F), ("w_agr", z, "ag", F), ("w_n10", z[z.n_yol >= 10], None, F),
                        ("w_spl", z, None, 'CV_yol ~ U + cr(h, df=3, constraints="center") + C(Site)'), ("w_e3", kal, None, F),
                        ("w_yv", z[z.yz == 1], None, F), ("w_yy", z[z.yz == 0], None, F), ("w_yye3", kal[kal.yz == 0], None, F)]:
        coef(f"e17_{ad}", wfit(f, v, a), "U", f"E17 WearGait şiddet {ad}", K17, C17)
    coef("e17_w_etk", wfit("CV_yol ~ U * yz + h + C(Site)", z, None), "U:yz", "UPDRS-III × yazılım hızı", K17, C17)
    z["lcv"] = np.log(z.CV_yol)
    lg = wfit("lcv ~ U + h + C(Site)", z, None)
    kaydet("e17_w_log", 100 * (np.exp(lg.params["U"]) - 1), "WearGait log %", K17, C17)
    kaydet("e17_w_log_p", lg.pvalues["U"], "WearGait log p", K17, C17)
    r = stats.spearmanr(z.CV_yol, z.UPDRS3)
    kaydet("e17_w_rho", r[0], "WearGait Spearman", K17, C17); kaydet("e17_w_rho_p", r[1], "WearGait Spearman p", K17, C17)
    kaydet("e17_w_e3min", z.CV_yol[en3].min(), "Etkili 3: en küçük CV", K17, C17); kaydet("e17_w_e3max", z.CV_yol[en3].max(), "Etkili 3: en büyük CV", K17, C17)
    kaydet("e17_w_e3yy", int((z.yz[en3] == 0).sum()), "Etkili 3'ten yazılım hızı olmayan", K17, C17)
    kaydet("wg_hamhiz_n", int(y.Hiz.isna().sum()), "Yazılım hızı olmayan", K17, C17)
    # akış
    g = pd.read_csv(A / "e13c_kisi_cv.csv").merge(y[["ID", "PD", "UPDRS3", "Hiz"]], on="ID")
    c = pd.read_csv(A / "e16_kisi_cv.csv").merge(y[["ID", "PD"]], on="ID")
    s1, s2 = c[c.gorev == "SelfPace"], c[c.gorev != "SelfPace"]
    gc = g[g.CV_ana.notna()]
    for i, v in enumerate([y, y[y.Hiz.notna()], z, z[z.yz == 1], g, gc, gc[gc.Hiz.notna()], gc[(gc.PD == 1) & gc.UPDRS3.notna()],
                           s1.dropna(subset=["CV_alg", "CV_vid"]), s2, s2.dropna(subset=["CV_alg", "CV_vid"])]):
        for kk, d_ in [("t", len(v)), ("p", int((v.PD == 1).sum())), ("k", int((v.PD == 0).sum()))]:
            kaydet(f"e17_ak{i}_{kk}", d_, f"WearGait akış satır {i}", K17, "ek_tablolar_e17.py")
    kaydet("e17_mt_top", int(s2.CV_tum.isna().sum()), "matTURN <10 toplam", K17, "e16_kisi_cv.csv")
    kaydet("e17_mt_alg", int((s2.CV_tum.notna() & s2.CV_alg.isna()).sum()), "matTURN algoritma sonrası <10", K17, "e16_kisi_cv.csv")
    kaydet("e17_mt_vid", int((s2.CV_alg.notna() & s2.CV_vid.isna()).sum()), "matTURN yalnız video sonrası <10", K17, "e16_kisi_cv.csv")
    kaydet("e17_mt_50", len(s2.dropna(subset=["CV_alg", "CV_vid50"])), "matTURN %50 kuralı kalan", K17, "e16_kisi_cv.csv")
    for gg, v in [("p", y[y.PD == 1]), ("k", y[y.PD == 0])]:
        for ad, sut in [("yas", "Yas"), ("hiz", "h"), ("mot", "UPDRS3"), ("hy", "HY"), ("cv", "CV_yol")]:
            kaydet(f"e17_kw_{gg}_{ad}", v[sut].mean(), f"WearGait {gg} {sut} ort", K17, C17); kaydet(f"e17_kw_{gg}_{ad}_sd", v[sut].std(), f"WearGait {gg} {sut} SS", K17, C17)
        kaydet(f"e17_kw_{gg}_kad", int(v.Kadin.sum()), "kadın", K17, C17); kaydet(f"e17_kw_{gg}_kady", 100 * v.Kadin.mean(), "kadın %", K17, C17)
        kaydet(f"e17_kw_{gg}_nm", v.n_yol.median(), "aralık medyanı", K17, C17)
    kaydet("e17_kg_p_nm", pdg.n_aralik.median(), "aralık medyanı PD", K17, C17); kaydet("e17_kg_k_nm", ko.n_aralik.median(), "aralık medyanı kontrol", K17, C17)


e17()


def e18():
    """E18: kişi × kural CV tablosu, kayıt düzeyi dönüş sayımları ve kişi tablolarından (tablo_e18_*.csv kullanılmaz)."""
    K18, C18 = "e18_ikinci_tur.py", "tablo_e18_*.csv"
    z = pd.read_csv(A / "e18_kisi_cv_sifirlamasiz.csv").pivot(index="ID", columns="ad", values="CV")
    q = t[["ID", "Study", "PD", "Age", "Speed_01", "UPDRS", "UPDRSM", "HoehnYahr", "CV_ana", "CV_cop", "CV_donus_ayikli"]].copy()
    q["U"], q["UM"] = q.UPDRS / 10, q.UPDRSM / 10
    say = {}
    for ad in z.columns:
        q["y"] = q.ID.map(z[ad])
        v = q[q.y.notna()]
        coef(f"e18_{ad}_M1", fit("y ~ PD + Speed_01 + C(Study)", v), "PD", f"Sıfırlamasız M1 {ad}", K18, C18)
        coef(f"e18_{ad}_sid", fit("y ~ U + Speed_01 + C(Study)", v[(v.PD == 1) & v.U.notna()]), "U", f"Sıfırlamasız şiddet {ad}", K18, C18)
    es = [c for c in z.columns if not c.startswith("Y")]
    yo = [c for c in z.columns if c.startswith("Y")]
    for g, L in [("esik", es), ("yon", yo)]:
        for m in ["M1", "sid"]:
            kaydet(f"e18_{g}_{m}_say", sum(V[f"e18_{c}_{m}_alt"]["deger"] > 0 for c in L), f"GA'sı sıfırı dışlayan ({g}, {m}; {len(L)} kural)", K18, C18)
    coef("e18_mad_M1", fit("CV_donus_ayikli ~ PD + Speed_01 + C(Study)", q), "PD", "3-MAD M1", K18, C18)
    h = q[(q.PD == 1) & q.U.notna()]
    coef("e18_mad_sid", fit("CV_donus_ayikli ~ U + Speed_01 + C(Study)", h), "U", "3-MAD şiddet", K18, C18)
    p = q[q.PD == 1].copy()
    p["d"] = ((p.Speed_01 < 1.0) | (p.Speed_01 > 1.3)) * 1
    coef("e18_dis_k", fit("CV_ana ~ d + C(Study)", p), "d", "Dış−iç CV, kohort", K18, C18)
    coef("e18_dis_ky", fit("CV_ana ~ d + Age + C(Study)", p), "d", "Dış−iç CV, kohort+yaş", K18, C18)
    coef("e18_dis_kh", fit("CV_ana ~ d + Speed_01 + C(Study)", p), "d", "Dış−iç CV, kohort+hız", K18, C18)
    kaydet("e18_u_dis", int(p[p.d == 1].UPDRS.notna().sum()), "Dışarıda UPDRS'li", K18, C18); kaydet("e18_u_ic", int(p[p.d == 0].UPDRS.notna().sum()), "İçeride UPDRS'li", K18, C18)
    ps = []
    for ad, f, v, trm in [("mot", "CV_ana ~ UM + Speed_01 + C(Study)", h, "UM"), ("cop", "CV_cop ~ U + Speed_01 + C(Study)", h, "U"), ("hy", "CV_ana ~ HoehnYahr + Speed_01 + C(Study)", p, "HoehnYahr")]:
        m = fit(f, v); coef(f"e18_{ad}", m, trm, f"İkincil şiddet {ad}", K18, C18); ps.append(m.pvalues[trm])
    for ad, x in zip(["mot", "cop", "hy"], multipletests(ps, method="holm")[1]):
        kaydet(f"e18_holm_{ad}", x, f"Üçlü Holm {ad}", K18, C18)
    for v0 in [0.8, 1.2]:
        q["hh"] = q.Speed_01 - v0
        coef(f"e18_h{v0}", fit("CV_ana ~ PD + hh + PD:hh + C(Study)", q), "PD", f"{v0} m/s'de PD farkı", K18, C18)
    kaydet("e18_p1", int((p.Speed_01 < 1).sum()), "PD <1,0", K18, C18); kaydet("e18_k1", int((q[q.PD == 0].Speed_01 < 1).sum()), "Kontrol <1,0", K18, C18)
    kaydet("e18_p08", int((p.Speed_01 < .8).sum()), "PD <0,8", K18, C18)
    b = d2.beklenen
    kaydet("e18_ham1", 100 * ((d2.n_donus - b).abs() <= 1).mean(), "±1 (yuvarlanmamış) %", K18, C18)
    kaydet("e18_asagi1", 100 * ((d2.n_donus - np.floor(b)).abs() <= 1).mean(), "±1 (aşağı) %", K18, C18)
    v1 = pd.read_csv(A / "e2_donus_ozet_z2.5.csv")
    kaydet("e18_v1_bul", v1.n_donus.mean(), "İlk COP kuralı bulunan ort", "e2_donus_tespiti.py", "e2_donus_ozet_z2.5.csv")
    kaydet("e18_v1_bek", v1.beklenen.mean(), "İlk COP kuralı beklenen ort", "e2_donus_tespiti.py", "e2_donus_ozet_z2.5.csv")
    # WearGait: ölçülmüş hız
    w = pd.read_csv(A / "e18_weargait_donus.csv")
    for g, ad in [("SelfPace", "sp"), ("SelfPace_matTURN", "mt")]:
        x = w[w.gorev == g]; k = f"e18_w{ad}_"
        TP, FP, FN, TN = x[["TP", "FP", "FN", "TN"]].sum(); n = TP + FP + FN + TN
        po = (TP + TN) / n; pe = ((TP + FN) / n) * ((TP + FP) / n) + ((FP + TN) / n) * ((FN + TN) / n)
        y = x[["CV_alg", "CV_vid", "CV_tum"]].dropna().to_numpy(); d = y[:, 0] - y[:, 1]
        r = np.random.default_rng(4011); I = [r.integers(0, len(y), len(y)) for _ in range(2000)]
        il = np.percentile([icc21(y[i][:, :2]) for i in I], [2.5, 97.5]); bl = np.percentile([d[i].mean() for i in I], [2.5, 97.5])
        for a_, x_ in dict(kayit=len(x), yok=int((~x.yazilim.astype(bool)).sum()), duy=TP / (TP + FN), ozg=TN / (TN + FP), kappa=(po - pe) / (1 - pe), bul=x.n_bul.mean(), vid=x.n_vid.mean(),
                           rho=stats.spearmanr(x.n_bul, x.n_vid)[0], n=len(y), icc=icc21(y[:, :2]), icc_lo=il[0], icc_hi=il[1], bias=d.mean(), bias_lo=bl[0], bias_hi=bl[1],
                           loa_lo=d.mean() - 1.96 * d.std(ddof=1), loa_hi=d.mean() + 1.96 * d.std(ddof=1), vmin=x.n_vid.min(), vmax=x.n_vid.max()).items():
            kaydet(k + a_, x_, f"WearGait ölçülmüş hız {g} {a_}", K18, C18)
    r_ = pd.read_csv(A / "e13b_donus_kayit.csv").query("esik == 1.25")
    for g, v in r_.groupby("gorev"):
        kaydet(f"e13b_{g}_rho", stats.spearmanr(v.n_bulunan, v.n_video)[0], f"Dönüş sayısı Spearman {g} (E13b)", "e13_analiz.py", "e13b_donus_kayit.csv")
    # tek tek çıkarma
    y = pd.read_csv(A / "e13_ek_yol_cv.csv").merge(pd.read_csv(A / "e14_kisi_hiz.csv"), on="ID", how="left")
    y["h"], y["U"] = y.Hiz.where(y.Hiz.notna(), y.Hiz_ham), y.UPDRS3 / 10
    s_ = y[(y.PD == 1)]
    s_ = s_[s_.UPDRS3.notna()].reset_index(drop=True)
    F = "CV_yol ~ U + h + C(Site)"
    ms = [fit(F, s_.drop(index=i)) for i in s_.index]
    c_ = [m.params["U"] for m in ms]; sf = [i for i, m in enumerate(ms) if m.conf_int().loc["U", 0] <= 0]
    kaydet("e18_loo_min", min(c_), "Tek çıkarma en küçük", K18, C18); kaydet("e18_loo_max", max(c_), "Tek çıkarma en büyük", K18, C18)
    kaydet("e18_loo_n", len(sf), "Tek çıkarmada GA'sı sıfırı içeren", K18, C18); kaydet("e18_loo_N", len(ms), "Tek çıkarma sayısı", K18, C18)
    coef("e18_iki", fit(F, s_.drop(index=sf)), "U", "Bu iki hasta olmadan", K18, C18)
    dd = y[(y.PD == 1) & ((y.h < 1) | (y.h > 1.3))]
    kaydet("wg_sec_puanli", int(dd.UPDRS3.notna().sum()), "Pencere dışında MDS-UPDRS III'ü tam olan PD", K18, C18)
    kaydet("sure_med", t.kayit_s.median(), "Kayıt süresi medyan (ilk 5 s sonrası)", K18, CK); kaydet("sure_min", t.kayit_s.min(), "en kısa", K18, CK); kaydet("sure_max", t.kayit_s.max(), "en uzun", K18, CK)


e18()

if __name__ == "__main__":
    out = pd.DataFrame([{"anahtar": k, **v} for k, v in V.items()])
    out.to_csv(Path(__file__).with_name("yeniden_hesaplanan.csv"), index=False)
    pd.set_option("display.width", 250, "display.max_rows", 1000, "display.max_colwidth", 70)
    print(out[["anahtar", "deger", "analiz"]].to_string(index=False))

