"""E18 — ikinci değerlendirme turu kontrolleri (plan: E18_IKINCI_DEGERLENDIRME_PLANI.md).
Çalıştırma: python e18_ikinci_tur.py > e18_cikti.txt
"""
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from scipy.signal import filtfilt
from statsmodels.stats.multitest import multipletests
import ortak
from ortak import ATLA, kayit_oku, temas, tek_destek_araliklari, cv, A, B as BB

SONUC = []


def model(veri, formul, terim):
    m = smf.ols(formul, data=veri).fit(cov_type="HC3", use_t=True)
    a, u = m.conf_int().loc[terim]
    return m.params[terim], a, u, m.pvalues[terim], int(m.nobs)


def yaz(bolum, ad, r):
    SONUC.append({"Bölüm": bolum, "Analiz": ad, "tahmin": r[0], "alt": r[1], "ust": r[2], "p": r[3], "n": r[4]})
    print(f"  {ad:58s} {r[0]:6.2f} [{r[1]:6.2f}; {r[2]:6.2f}] p={r[3]:.3g} n={r[4]}")


# ==================================================== A: sıfırlama yok
_k = open("e12_olay_yontemleri.py", encoding="utf-8").read().split("tablo = pd.read_csv")[0]
E12 = {}
exec(_k, E12)
MUTLAK, GORELI = [10, 15, 20, 30, 40, 50, 75, 100], [0.025, 0.05, 0.10]
t = pd.read_csv("kisi_cv_tum_e2.csv")
t["PD"] = (t.Grup == "PD").astype(int)
t["U10"], t["UM10"] = t.UPDRS / 10, t.UPDRSM / 10
KISI = "e18_kisi_cv_sifirlamasiz.csv"
if not os.path.exists(KISI):
    sat = []
    for _, s in t.iterrows():
        d = kayit_oku(s.ID)
        bas = d[:, 0] >= ATLA
        z, f = d[bas, 0], filtfilt(BB, A, d[:, 18])[bas]
        es = [(f"{e}N", e) for e in MUTLAK]
        if pd.notna(s.Weight):
            es += [(f"%{100 * o:g}VA", s.Weight * 9.81 * o) for o in GORELI]
        for ad, e in es:
            _, b, k = temas(f, esik=e)
            x = tek_destek_araliklari(z, b, k)[:, 1]
            sat.append({"ID": s.ID, "tur": "esik", "ad": ad, "n_aralik": len(x), "CV": cv(x)})
        _, b, k = temas(f)
        ol = E12["olaylar"](f, b, k)
        for y in E12["YONTEMLER"]:
            x, _ = E12["tek_destek"](z, *ol[y])
            sat.append({"ID": s.ID, "tur": "yontem", "ad": y, "n_aralik": len(x), "CV": cv(x)})
    pd.DataFrame(sat).to_csv(KISI, index=False)
kc = pd.read_csv(KISI)
print("A — 20 N altı sıfırlama YOK (GaitPDB)")
for tur in ["esik", "yontem"]:
    say = {"M1": 0, "S": 0}
    adlar = kc[kc.tur == tur].ad.drop_duplicates().tolist()
    for ad in adlar:
        v = t.drop(columns=["n_aralik"]).merge(kc[(kc.tur == tur) & (kc.ad == ad)][["ID", "n_aralik", "CV"]], on="ID").dropna(subset=["CV"])
        r = model(v, "CV ~ PD + Speed_01 + C(Study)", "PD")
        yaz(f"A {tur}", f"{ad} M1", r)
        say["M1"] += r[1] > 0
        r = model(v[(v.PD == 1) & v.UPDRS.notna()], "CV ~ U10 + Speed_01 + C(Study)", "U10")
        yaz(f"A {tur}", f"{ad} siddet", r)
        say["S"] += r[1] > 0
        print(f"     medyan aralık {v.n_aralik.median():.0f}, en az {v.n_aralik.min()}, CV PD {v[v.PD == 1].CV.mean():.2f} K {v[v.PD == 0].CV.mean():.2f}")
    print(f"  → {tur}: M1 GA>0: {say['M1']}/{len(adlar)}; şiddet GA>0: {say['S']}/{len(adlar)}")

# ==================================================== C: eksik sayılar
print("\nC1 — Pencere dışı − içi PD CV farkı")
pdg = t[t.PD == 1].copy()
pdg["dis"] = (~pdg.Patoz_araliginda.astype(bool)).astype(int)
for ad, f in [("ayarsiz", "dis"), ("kohort", "dis + C(Study)"), ("kohort+yas", "dis + Age + C(Study)"), ("kohort+hiz", "dis + Speed_01 + C(Study)")]:
    for o in ["CV_ana", "CV_cop"]:
        yaz("C1", f"{o} dis-ic {ad}", model(pdg, f"{o} ~ {f}", "dis"))
yaz("C1", "UPDRS dis-ic kohort+yas", model(pdg.dropna(subset=["UPDRS"]), "UPDRS ~ dis + Age + C(Study)", "dis"))
print("  UPDRS'i olan dış/iç:", int(pdg[pdg.dis == 1].UPDRS.notna().sum()), int(pdg[pdg.dis == 0].UPDRS.notna().sum()))

print("\nC3 — Planlanan üçlü Holm (motor UPDRS, H&Y, dönüş ayıklamalı CV)")
s90 = pdg.dropna(subset=["UPDRS"])
m1 = model(s90, "CV_ana ~ UM10 + Speed_01 + C(Study)", "UM10")
m2 = model(pdg, "CV_ana ~ HoehnYahr + Speed_01 + C(Study)", "HoehnYahr")
m3 = model(s90, "CV_cop ~ U10 + Speed_01 + C(Study)", "U10")
h = multipletests([m1[3], m2[3], m3[3]], method="holm")[1]
for ad, r, q in zip(["motor", "HY", "cop"], [m1, m2, m3], h):
    yaz("C3", f"{ad} (Holm p={q:.4f})", r)
    SONUC[-1]["holm3"] = q

print("\nC5 — İlk dönüş ayıklama ölçüsü (3-MAD)")
yaz("C5", "CV_donus_ayikli M0", model(t, "CV_donus_ayikli ~ PD + C(Study)", "PD"))
yaz("C5", "CV_donus_ayikli M1", model(t, "CV_donus_ayikli ~ PD + Speed_01 + C(Study)", "PD"))
yaz("C5", "CV_donus_ayikli siddet", model(s90, "CV_donus_ayikli ~ U10 + Speed_01 + C(Study)", "U10"))

print("\nC6 — PD × hız etkileşimi")
yaz("C6", "PD x hiz", model(t, "CV_ana ~ PD * Speed_01 + C(Study)", "PD:Speed_01"))
for v0 in [0.8, 1.0, 1.2]:
    g = t.assign(h=t.Speed_01 - v0)
    yaz("C6", f"PD farki {v0} m/s", model(g, "CV_ana ~ PD * h + C(Study)", "PD"))
for v0 in [1.0, 0.8]:
    print(f"  < {v0} m/s: PD {int((pdg.Speed_01 < v0).sum())}, kontrol {int(((t.PD == 0) & (t.Speed_01 < v0)).sum())}")

print("\nC4 — Dönüş sayısı uyumu")
o = pd.read_csv("e2_donus_ozet_v2.csv")
for ad, b in [("yuvarlanmamış", o.beklenen), ("aşağı yuvarlanmış", np.floor(o.beklenen)), ("en yakına yuvarlanmış", o.beklenen.round())]:
    pay = 100 * ((o.n_donus - b).abs() <= 1)
    print(f"  beklenen {ad}: ±1 içinde %{pay.mean():.1f}; kohort: {pay.groupby(o.Study).mean().round(1).to_dict()}")
    SONUC.append({"Bölüm": "C4", "Analiz": f"±1 içinde %, {ad}", "tahmin": pay.mean(), "n": len(o)})

# ==================================================== B: WearGait, ölçülmüş hız
print("\nB — WearGait-PD dönüş doğrulaması, herkes için ölçülmüş hız (Hiz_tam)")
import glob, re
_k = open("e13_analiz.py", encoding="utf-8").read().split("# ---------------------------------------------------------------- ana akış")[0]
E = {}
exec(_k, E)
E["e2b"].ESIK = 1.25
hz = pd.read_csv("e14_kisi_hiz_tam.csv").set_index("ID")
k, _ = E["klinik"]()
eski = pd.read_csv("e16_kisi_cv.csv")
sat = []
for yol in sorted(glob.glob(os.path.join(E["KOK"], "cikti", "*.npz"))):
    ad = os.path.basename(yol).replace(".npz", "")
    kim = re.sub(r"\s*\(control\)", "", ad.split("_")[0]).strip()
    gorev = ad.split("_", 1)[1]
    s = E["kayit_isle"](yol)
    d = s["duruslar"]
    d = d[d.etiket != "Standing"].reset_index(drop=True)
    ar = E["araliklar"](s, "Y0_20N")
    if not (len(d) > 10 and len(ar)):
        continue
    ht = hz.Hiz_tam.get(kim, np.nan)
    hy = k.loc[k.ID == kim, "Hiz"]
    yazilim = bool(len(hy) and pd.notna(hy.iloc[0]))
    if pd.isna(ht):
        sat.append({"ID": kim, "gorev": gorev, "hizsiz": 1})
        continue
    p = [(a, b) for a, b, _ in E["e2b"].donusler(d, ht, E["KORIDOR"][gorev])]
    ep = E["etiket_payi"]
    ayakta = np.array([ep(s, a, b, "Standing") > .5 for a, b, _, _ in ar])
    v0 = np.array([ep(s, a, b, "Turn") > 0 for a, b, _, _ in ar])
    v5 = np.array([ep(s, a, b, "Turn") > .5 for a, b, _, _ in ar])
    alg = np.zeros(len(ar), bool)
    for a, b in p:
        alg |= (ar[:, 2] < b) & (ar[:, 2] + ar[:, 3] > a)
    m = ~ayakta
    c10 = lambda x: cv(x) if len(x) >= 10 else np.nan
    et = s["etiket"]
    sat.append({"ID": kim, "gorev": gorev, "hizsiz": 0, "yazilim": yazilim, "TP": (alg & v5 & m).sum(), "FP": (alg & ~v5 & m).sum(),
                "FN": (~alg & v5 & m).sum(), "TN": (~alg & ~v5 & m).sum(), "n_bul": len(p),
                "n_vid": int(np.sum((et[1:] == "Turn") & (et[:-1] != "Turn"))),
                "CV_tum": c10(ar[m, 3]), "CV_vid": c10(ar[m & ~v0, 3]), "CV_alg": c10(ar[m & ~alg, 3])})
w = pd.DataFrame(sat)
w.to_csv("e18_weargait_donus.csv", index=False)
_k = open("e16_video_cv.py", encoding="utf-8").read()
icc = E12["icc21"]
for g in ["SelfPace", "SelfPace_matTURN"]:
    x = w[(w.gorev == g) & (w.hizsiz == 0)]
    TP, FP, FN, TN = (x[c].sum() for c in ["TP", "FP", "FN", "TN"])
    N = TP + FP + FN + TN
    po, pe = (TP + TN) / N, ((TP + FP) * (TP + FN) + (FN + TN) * (FP + TN)) / N ** 2
    y = x.dropna(subset=["CV_tum", "CV_vid", "CV_alg"])
    f, r = (y.CV_alg - y.CV_vid).to_numpy(), y.CV_vid.to_numpy()
    a_, n = y.CV_alg.to_numpy(), len(y)
    rb = np.random.default_rng(4011)
    ix = [rb.integers(0, n, n) for _ in range(2000)]
    bs = np.array([(icc(a_[i], r[i]), f[i].mean(), (np.abs(f[i]) - np.abs(y.CV_tum.to_numpy()[i] - r[i])).mean()) for i in ix])
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    sonuc = {"Görev": g, "Kayıt": len(x), "Hızsız çıkan": int(((w.gorev == g) & (w.hizsiz == 1)).sum()),
             "Yazılım hızı olmayan": int((~x.yazilim.astype(bool)).sum()),
             "Duyarlılık": TP / (TP + FN), "Özgüllük": TN / (TN + FP), "Kappa": (po - pe) / (1 - pe),
             "Bulunan ort": x.n_bul.mean(), "Video ort": x.n_vid.mean(), "Spearman sayı": stats.spearmanr(x.n_bul, x.n_vid)[0],
             "Video sayı min": x.n_vid.min(), "Video sayı max": x.n_vid.max(),
             "n CV": n, "ICC": icc(a_, r), "ICC alt": lo[0], "ICC üst": hi[0], "Yanlılık": f.mean(), "Y alt": lo[1], "Y üst": hi[1],
             "UyS alt": f.mean() - 1.96 * f.std(ddof=1), "UyS üst": f.mean() + 1.96 * f.std(ddof=1), "dOMF alt": lo[2], "dOMF üst": hi[2]}
    sonuc["Ölçüt karşılandı"] = bool(lo[0] >= .75 and (lo[1] <= 0 <= hi[1] or abs(f.mean()) < .5) and hi[2] < 0)
    print(pd.Series(sonuc).to_string(), "\n")
    pd.DataFrame([sonuc]).to_csv(f"tablo_e18_weargait_{g}.csv", index=False)
# denetim: yazılım hızı olanlarda sonuç E16 ile aynı olmalı
ort = w[(w.hizsiz == 0) & (w.yazilim == True)].merge(eski, on=["ID", "gorev"], suffixes=("", "_e"))
print("Denetim: yazılım hızı olanlarda CV_alg farkı en çok", np.nanmax(np.abs(ort.CV_alg - ort.CV_alg_e)), "n", len(ort))

print("\nC2 — WearGait şiddet eğimi, tek tek çıkarma")
yv = pd.read_csv("e13_ek_yol_cv.csv").merge(hz.reset_index()[["ID", "Hiz_tam"]], on="ID", how="left")
yv["U10"] = yv.UPDRS3 / 10
yv = yv[yv.PD == 1].dropna(subset=["U10", "Hiz_tam"])
WS = "CV_yol ~ U10 + Hiz_tam + C(Site)"
yv["cook"] = smf.ols(WS, data=yv).fit().get_influence().cooks_distance[0]
yaz("C2", "hepsi", model(yv, WS, "U10"))
sira = yv.sort_values("cook", ascending=False).ID.tolist()
for i in sira[:3]:
    yaz("C2", f"{i} çıkınca", model(yv[yv.ID != i], WS, "U10"))
yaz("C2", f"ilk iki çıkınca ({sira[0]}, {sira[1]})", model(yv[~yv.ID.isin(sira[:2])], WS, "U10"))
hepsi = [model(yv[yv.ID != i], WS, "U10") for i in yv.ID]
print(f"  tek tek çıkarma aralığı {min(h[0] for h in hepsi):.2f}–{max(h[0] for h in hepsi):.2f}; GA'sı sıfırı içeren {sum(h[1] <= 0 for h in hepsi)}/{len(hepsi)}")
pd.DataFrame(SONUC).to_csv("tablo_e18_modeller.csv", index=False)
