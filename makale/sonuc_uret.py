"""Makaledeki sayıları analiz çıktılarından üretir ve sonuclar.tex dosyasına LaTeX makroları olarak yazar.

Overleaf betik çalıştırmaz: bu betik yerelde çalıştırılır, çıkan sonuclar.tex Overleaf'e yüklenir.
Metinde sayı elle yazılmaz; \\nPD gibi makrolar kullanılır.
Çalıştırma (bu klasörde): python sonuc_uret.py
pandas + statsmodels kullanır (ana modeller kişi tablosundan).
"""
import csv
import re
import statistics
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ANALIZ = Path(__file__).resolve().parents[2] / "10_Analiz_Genisletilmis"


def oku(ad):
    with open(ANALIZ / ad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sayilar(metin):
    return [float(x) for x in re.findall(r"-?\d+\.\d+(?:e-?\d+)?", metin)]


def f(x, n=2):
    # Raporla aynı yuvarlama: yarım yukarı (1.075 -> 1.08)
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def p(x):
    return "<0.001" if x < 0.001 else f"{x:.3f}"


m = {}

# --- Örneklem (kişi tablosu) ---
kisi = oku("kisi_cv_tum.csv")
pd_ = [r for r in kisi if r["Grup"] == "PD"]
ko = [r for r in kisi if r["Grup"] != "PD"]
m["nTotal"], m["nPD"], m["nCO"] = len(kisi), len(pd_), len(ko)
m["nUPDRS"] = sum(1 for r in pd_ if r["UPDRS"])
for ad, grup in (("PD", pd_), ("CO", ko)):
    yas = [float(r["Age"]) for r in grup if r["Age"]]
    hiz = [float(r["Speed_01"]) for r in grup]
    m[f"age{ad}"] = f"{statistics.mean(yas):.1f} $\\pm$ {statistics.stdev(yas):.1f}"
    m[f"speed{ad}"] = f"{statistics.mean(hiz):.3f} $\\pm$ {statistics.stdev(hiz):.3f}"
    m[f"female{ad}"] = sum(1 for r in grup if r["Gender"] in ("2", "2.0"))
    for k in ("Ga", "Ju", "Si"):
        m[f"n{ad}{k}"] = sum(1 for r in grup if r["Study"] == k)
m["nMatchedOut"] = sum(1 for r in pd_ if r["Patoz_araliginda"] == "False")

# --- Ana modeller: kişi tablosundan yeniden kurulur (19 Aralık sayı denetimi: tablo_e_cekirdek.csv 3 ondalıklı
# metin tuttuğu için çift yuvarlama oluyordu, ör. 0.2948 -> "0.295" -> 0.30). Tam duyarlıkla bir kez yuvarlanır.
import pandas as pd
import statsmodels.formula.api as smf
t = pd.read_csv(ANALIZ / "kisi_cv_tum_e2.csv")
t["PD"] = (t.Grup == "PD").astype(int)
t["UPDRS10"] = t.UPDRS / 10
pu = t[t.PD == 1].dropna(subset=["UPDRS"])
for olcu, on in (("CV_ana", "Main"), ("CV_cop", "Cop")):
    for ad, formul, veri, terim in ((f"diff{on}MZero", f"{olcu} ~ PD + C(Study)", t, "PD"),
                                    (f"diff{on}MOne", f"{olcu} ~ PD + Speed_01 + C(Study)", t, "PD"),
                                    (f"slope{on}", f"{olcu} ~ UPDRS10 + Speed_01 + C(Study)", pu, "UPDRS10")):
        mm = smf.ols(formul, data=veri).fit(cov_type="HC3", use_t=True)
        a, b = mm.conf_int().loc[terim]
        m[ad] = f(float(mm.params[terim])); m[ad + "CI"] = f"{f(float(a))}--{f(float(b))}"
        if not ad.endswith("MZero"):
            m[ad + "P"] = p(float(mm.pvalues[terim]))

# --- Güvenilirlik ---
for r in oku("tablo_e1_guvenilirlik.csv"):
    if r["Bölme"].startswith("Tek") and r["Grup"] == "Tümü":
        m["iccMain"] = f(float(r["ICC(2,1)"]))

with open(Path(__file__).with_name("sonuclar.tex"), "w", encoding="utf-8") as cikti:
    cikti.write("% Otomatik üretildi: sonuc_uret.py — elle değiştirmeyin\n")
    for ad, deger in m.items():
        cikti.write(f"\\newcommand{{\\{ad}}}{{{deger}}}\n")
for ad, deger in m.items():
    print(f"{ad:16s} {deger}")
