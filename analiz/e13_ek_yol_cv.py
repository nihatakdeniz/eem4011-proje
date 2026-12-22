"""E13 ek (planda YOK; keşif amaçlı): Yürüme yolu (referans) tek destek CV'si.
Amaç: tabanlık CV'sinin (ortalama ~%20) ne kadarının ölçüm gürültüsü, ne kadarının kısa görevden kaynaklandığını ayırmak.
Aynı modeller (M1, şiddet) yürüme yolu CV'siyle tekrarlanır. Ayrıca tabanlık–yol CV'leri aynı aralıklar üzerinde karşılaştırılır.
Çalıştırma: python e13_ek_yol_cv.py > e13_ek_cikti.txt
"""
import os
import glob
import re
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import sys
sys.argv = [sys.argv[0]]
from ortak import cv, FS

# e13_analiz fonksiyonlarını analiz kısmını çalıştırmadan al
kaynak = open("e13_analiz.py", encoding="utf-8").read().split("# ---------------------------------------------------------------- ana akış")[0]
ns = {"__name__": "e13"}
exec(kaynak, ns)
k, _ = ns["klinik"]()
oh = pd.read_csv("e13a_olay_hatalari.csv")
KOK = os.path.join("..", "WearGaitPD_veri", "cikti")

satir = []
for yol in sorted(glob.glob(os.path.join(KOK, "*_SelfPace.npz"))):
    kim = re.sub(r"\s*\(control\)", "", os.path.basename(yol).split("_")[0]).strip()
    s = ns["kayit_isle"](yol)
    ref = ns["yol_tek_destek"](s)
    sure = (ref[:, 1] - ref[:, 0]) / FS if len(ref) else np.array([])
    e = oh[(oh.ID == kim) & (oh.gorev == "SelfPace") & (oh.yontem == "Y0_20N")]
    tabanlik_ayni = (e.yol_sure_s + e.sure_hata_ms / 1000).to_numpy()
    satir.append({"ID": kim, "n_yol": len(sure), "CV_yol": cv(sure) if len(sure) >= 6 else np.nan,
                  "n_eslesen": len(e), "CV_yol_eslesen": cv(e.yol_sure_s.to_numpy()) if len(e) >= 6 else np.nan,
                  "CV_tabanlik_eslesen": cv(tabanlik_ayni) if len(e) >= 6 else np.nan})
d = pd.DataFrame(satir).merge(k, on="ID")
d.to_csv("e13_ek_yol_cv.csv", index=False)
print("Yürüme yolu sol tek destek aralığı / kişi (SelfPace): medyan", d.n_yol.median(), "; çeyrekler", d.n_yol.quantile([.25, .75]).tolist())
print(d[["CV_yol", "CV_yol_eslesen", "CV_tabanlik_eslesen"]].describe().round(2).to_string())
print("Aynı adımlarda tabanlık CV − yol CV: medyan", round((d.CV_tabanlik_eslesen - d.CV_yol_eslesen).median(), 2),
      "; Spearman", round(d[["CV_tabanlik_eslesen", "CV_yol_eslesen"]].corr("spearman").iloc[0, 1], 3))
d["U3_10"] = d.UPDRS3 / 10
for f, t, alt in [("CV_yol ~ PD + C(Site)", "PD", 0), ("CV_yol ~ PD + Hiz + C(Site)", "PD", 0),
                  ("CV_yol ~ PD + Hiz + Yas + C(Site)", "PD", 0),
                  ("CV_yol ~ U3_10 + Hiz + C(Site)", "U3_10", 1), ("CV_yol ~ U3_10 + C(Site)", "U3_10", 1)]:
    v = d if not alt else d[d.PD == 1]
    v = v.dropna(subset=[c for c in ["CV_yol", "Hiz", "Yas", "U3_10"] if c in f])
    m = smf.ols(f, data=v).fit(cov_type="HC3", use_t=True)
    a, u = m.conf_int().loc[t]
    print(f"{f:40s} {t}: {m.params[t]:.3f} [{a:.3f}; {u:.3f}] p={m.pvalues[t]:.3g} n={int(m.nobs)}")
print("Grup ortalaması CV_yol:", d.groupby("PD").CV_yol.mean().round(2).to_dict())

print("\nAynı alt örneklemde (hızı olanlar) hız ayarsız — kayıp mı, ayar mı?")
for f, t, alt in [("CV_yol ~ PD + C(Site)", "PD", 0), ("CV_yol ~ U3_10 + C(Site)", "U3_10", 1)]:
    v = (d if not alt else d[d.PD == 1]).dropna(subset=["CV_yol", "Hiz"] + (["U3_10"] if alt else []))
    m = smf.ols(f, data=v).fit(cov_type="HC3", use_t=True)
    a, u = m.conf_int().loc[t]
    print(f"{f:40s} {t}: {m.params[t]:.3f} [{a:.3f}; {u:.3f}] p={m.pvalues[t]:.3g} n={int(m.nobs)}")
v = d[d.PD == 1].dropna(subset=["UPDRS3", "Hiz"])
print("PD'de hız–UPDRS3 Spearman:", round(v[["Hiz", "UPDRS3"]].corr("spearman").iloc[0, 1], 3), "n", len(v))
print("Hızı olan/olmayan PD UPDRS3 ort.:", d[d.PD == 1].groupby(d.Hiz.notna()).UPDRS3.mean().round(1).to_dict())
