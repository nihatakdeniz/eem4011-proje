"""E13 — WearGait-PD ZIP paketlerinden yalnız gerekli sütunları çıkarır (plan: E13_WEARGAIT_PLANI.md).

Kullanım: python e13_cikar.py <paket.zip> [<paket2.zip> ...]
Çıktı: ../WearGaitPD_veri/cikti/<Kimlik>_<Görev>.npz (git dışında). Klinik ve PKMAS tabloları ../WearGaitPD_veri/ham/ altına açılır.
"""
import os
import sys
import zipfile
import numpy as np
import pandas as pd

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "WearGaitPD_veri")
CIKTI = os.path.join(KOK, "cikti")
HAM = os.path.join(KOK, "ham")
SUTUN = ["Time", "GeneralEvent", "L Foot Contact", "R Foot Contact",
         "LTotalForce", "RTotalForce", "LCoP_X", "RCoP_X"]
GOREV = ("_SelfPace.csv", "_SelfPace_matTURN.csv")
os.makedirs(CIKTI, exist_ok=True)
os.makedirs(HAM, exist_ok=True)

for paket in sys.argv[1:]:
    zf = zipfile.ZipFile(paket)
    n_ok, n_atla = 0, 0
    for ad in zf.namelist():
        if ad.endswith(GOREV):
            hedef = os.path.join(CIKTI, ad.replace(".csv", ".npz"))
            if os.path.exists(hedef):
                n_atla += 1
                continue
            d = pd.read_csv(zf.open(ad), usecols=lambda c: c in SUTUN)
            eksik = [c for c in SUTUN if c not in d.columns]
            for c in eksik:
                d[c] = np.nan
            np.savez_compressed(
                hedef,
                t=d["Time"].astype(str).str.replace(" sec", "", regex=False).astype(float).to_numpy(),
                etiket=d["GeneralEvent"].astype(str).to_numpy().astype("U20"),
                yol_L=d["L Foot Contact"].to_numpy(float), yol_R=d["R Foot Contact"].to_numpy(float),
                F_L=d["LTotalForce"].to_numpy(float), F_R=d["RTotalForce"].to_numpy(float),
                cop_L=d["LCoP_X"].to_numpy(float), cop_R=d["RCoP_X"].to_numpy(float),
                eksik_sutun=np.array(eksik, dtype=str))
            n_ok += 1
        elif ad.endswith(".csv") and not os.path.exists(os.path.join(HAM, ad)):
            zf.extract(ad, HAM)
    print(f"{os.path.basename(paket)}: çıkarılan {n_ok}, zaten var {n_atla}", flush=True)

print("Toplam npz:", len([f for f in os.listdir(CIKTI) if f.endswith(".npz")]))
