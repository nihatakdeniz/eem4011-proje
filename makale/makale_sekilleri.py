"""Makale şekillerini (İngilizce) kayıtlı analiz çıktılarından çizer: 15_Makale/overleaf/figures/*.pdf
Veri indirmez; yalnız 10_Analiz_Genisletilmis/ içindeki türetilmiş tabloları okur.
Her şekilde kullanılan sayılar ekrana da yazılır; analiz çıktılarıyla karşılaştırılır (DOGRULA satırları).
Çalıştırma: python makale_sekilleri.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

KOK = Path(__file__).resolve().parent
ANALIZ = KOK.parent / "10_Analiz_Genisletilmis"
CIKTI = KOK / "overleaf" / "figures"
CIKTI.mkdir(exist_ok=True)

RENK = {"PD": "#eb6834", "Control": "#2a78d6"}
ISARET = {"PD": "o", "Control": "s"}
GRI, MUREKKEP, VURGU = "#52514e", "#0b0b0b", "#c0392b"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRI, "axes.labelcolor": MUREKKEP, "font.family": "DejaVu Sans",
                     "xtick.color": GRI, "ytick.color": GRI, "axes.spines.top": False, "axes.spines.right": False})

t = pd.read_csv(ANALIZ / "kisi_cv_tum_e2.csv")
t["G"] = np.where(t.Grup == "PD", "PD", "Control")
pdg = t[t.PD == 1].copy()


def dogrula(ad, bulunan, beklenen, tol=0.005):
    durum = "TAMAM" if abs(bulunan - beklenen) <= tol else "FARKLI!"
    print(f"DOGRULA {ad}: bulunan {bulunan:.4f}, beklenen {beklenen} -> {durum}")


def katsayi(veri, formul, terim):
    m = smf.ols(formul, data=veri).fit(cov_type="HC3", use_t=True)
    a, u = m.conf_int().loc[terim]
    return m.params[terim], a, u, m.pvalues[terim]


# ---------------- Şekil: hız eşleştirmesinin seçim yanlılığı ----------------
fig, eks = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw={"width_ratios": [1.6, 1]})
ax = eks[0]
ax.axvspan(1.0, 1.3, color="#f0efec", zorder=0)
ax.text(1.15, 0.4, "Matching window", ha="center", va="bottom", color=GRI, fontsize=8)
for g in ["Control", "PD"]:
    v = t[t.G == g]
    ax.scatter(v.Speed_01, v.CV_ana, s=22, marker=ISARET[g], color=RENK[g], edgecolor="white", linewidth=0.6,
               label=f"{g} (n = {len(v)})", zorder=2)
ax.set_xlabel("Walking speed (m/s)")
ax.set_ylabel("Single-support time CV (%)")
ax.set_ylim(0, 25.5)  # gösterge için veri üstünde boşluk
ax.legend(frameon=False, loc="upper left", ncol=2, borderaxespad=0.1, columnspacing=1, handletextpad=0.2)
ax.set_title("A. Speed and variability", loc="left", fontsize=9, color=MUREKKEP)
ax = eks[1]
ic, dis = pdg[pdg.Patoz_araliginda], pdg[~pdg.Patoz_araliginda]
for i, v in enumerate([ic, dis]):
    x = np.random.default_rng(i).normal(i, 0.06, len(v))
    ax.scatter(x, v.Age, s=16, color=RENK["PD"], alpha=0.8, edgecolor="white", linewidth=0.5)
    ax.plot([i - 0.22, i + 0.22], [v.Age.mean()] * 2, color=MUREKKEP, lw=2)
ax.set_xticks([0, 1], [f"Inside\n(n = {len(ic)})", f"Outside\n(n = {len(dis)})"])
ax.set_xlim(-0.5, 1.5)
ax.set_ylabel("Age (years)")
p_yas = stats.ttest_ind(dis.Age, ic.Age, equal_var=False).pvalue
ax.set_title("B. Age of patients by window", loc="left", fontsize=9, color=MUREKKEP)
plt.tight_layout()
plt.savefig(CIKTI / "fig_selection.pdf")
plt.close()
dogrula("disarida n", len(dis), 38, 0)
dogrula("yas disarida", dis.Age.mean(), 70.32, 0.01)
dogrula("yas aralikta", ic.Age.mean(), 63.19, 0.01)
dogrula("yas Welch p", p_yas, 0.000169, 0.00001)
print(f"  yavas disarida: {(dis.Speed_01 < 1.0).sum()}, hizli disarida: {(dis.Speed_01 > 1.3).sum()}, max CV_ana {t.CV_ana.max():.2f}")

# ---------------- Şekil: CV ile UPDRS (kısmi regresyon) ----------------
v = pdg.dropna(subset=["UPDRS"]).copy()
fig, eks = plt.subplots(1, 2, figsize=(7.2, 3.1), sharex=True)
for ax, (y, ad, bek) in zip(eks, [("CV_ana", "A. All intervals (primary)", 0.982),
                                   ("CV_cop", "B. Turns removed (exploratory)", 0.691)]):
    ry = smf.ols(f"{y} ~ Speed_01 + C(Study)", data=v).fit().resid
    rx = smf.ols("UPDRS10 ~ Speed_01 + C(Study)", data=v).fit().resid
    m = smf.ols("ry ~ rx", data=pd.DataFrame({"ry": ry, "rx": rx})).fit()
    xs = np.linspace(rx.min(), rx.max(), 100)
    # bant: raporlanan tam model (HC3, t), hız ve kohort ortalamada tutularak
    tam = smf.ols(f"{y} ~ UPDRS10 + Speed_01 + C(Study)", data=v).fit(cov_type="HC3", use_t=True)
    X0 = np.tile(tam.model.exog.mean(axis=0), (len(xs), 1))
    X0[:, tam.model.exog_names.index("UPDRS10")] += xs
    ort = X0 @ tam.params.values - v[y].mean()
    se = np.sqrt(np.einsum("ij,jk,ik->i", X0, tam.cov_params().values, X0))
    yari = stats.t.ppf(0.975, tam.df_resid) * se
    b, a, u, p = katsayi(v, f"{y} ~ UPDRS10 + Speed_01 + C(Study)", "UPDRS10")
    dogrula(f"{y} siddet egimi", b, bek, 0.0005)
    dogrula(f"{y} kismi egim = tam model", m.params.rx, b, 1e-9)
    ax.fill_between(xs * 10, ort - yari, ort + yari, color=RENK["PD"], alpha=0.15, lw=0)
    ax.plot(xs * 10, ort, color=RENK["PD"], lw=1.8)
    ax.scatter(rx * 10, ry, s=18, color=RENK["PD"], edgecolor="white", linewidth=0.5)
    ax.axhline(0, color=GRI, lw=0.7, ls=":")
    ax.set_xlabel("Adjusted UPDRS total (points)")
    ax.set_title(ad, loc="left", fontsize=9, color=MUREKKEP)
    ax.set_ylim(ry.min() - 0.6, ry.max() + 0.30 * (ry.max() - ry.min()))  # yazı noktaların üstünde kalsın
    ax.text(0.02, 0.99, f"{b:.2f} [{a:.2f}, {u:.2f}] per 10 points\np = {p:.3f}, n = {len(v)}",
            transform=ax.transAxes, va="top", fontsize=8, color=GRI, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
eks[0].set_ylabel("Adjusted CV (percentage points)")
plt.tight_layout()
plt.savefig(CIKTI / "fig_severity.pdf")
plt.close()

# ---------------- Şekil: olay eşiği duyarlılığı ----------------
e = pd.read_csv(ANALIZ / "tablo_e11_esik_duyarliligi.csv")
e["ad"] = e["Eşik"].str.replace("%", "").str.replace("VA", "% BW").str.replace("N", " N")
fig, eks = plt.subplots(1, 3, figsize=(7.2, 2.9), sharex=True)
for ax, (k, ad) in zip(eks, [("M0", "A. PD − control, cohort-adj."), ("M1", "B. PD − control, speed-adj."),
                             ("Şiddet", "C. Per 10 UPDRS points (PD)")]):
    alt, ust = (f"{k} alt", f"{k} üst") if k != "Şiddet" else ("Ş alt", "Ş üst")
    for i, r in e.iterrows():
        renk = VURGU if r["Eşik"] == "20N" else (GRI if r["Eşik"].endswith("N") else RENK["Control"])
        ax.plot([i, i], [r[alt], r[ust]], color=renk, lw=1.4)
        ax.plot(i, r[k], "o", color=renk, ms=4)
    ax.axhline(0, color=MUREKKEP, lw=0.7, ls="--")
    ax.axvline(7.5, color="#cccccc", lw=0.7)
    ax.set_xticks(range(len(e)), e.ad, rotation=60, fontsize=7)
    ax.set_title(ad, loc="left", fontsize=8.5, color=MUREKKEP)
eks[0].set_ylabel("Estimate (CV percentage points)")
fig.supxlabel("Event threshold (newtons | % of body weight)", fontsize=8.5)
plt.tight_layout()
plt.savefig(CIKTI / "fig_threshold.pdf")
plt.close()
print(f"  M1 GA'si 0'i disarida birakan esik: {(e['M1 alt'] > 0).sum()}/{len(e)}; siddet: {(e['Ş alt'] > 0).sum()}/{len(e)}")
print(f"  M1 araligi {e.M1.min():.2f}-{e.M1.max():.2f}; siddet araligi {e['Şiddet'].min():.2f}-{e['Şiddet'].max():.2f}")

# ---------------- Şekil: dönüş tespitinin doğrulaması ----------------
d = pd.read_csv(ANALIZ / "e2_donus_ozet_v2.csv")
d["G"] = np.where(d.Grup == "PD", "PD", "Control")
d["bek"] = np.floor(d.beklenen)
fig, eks = plt.subplots(1, 2, figsize=(7.2, 2.9))
ax = eks[0]
jit = np.random.default_rng(1).normal(0, 0.08, (len(d), 2))
for g in ["Control", "PD"]:
    s = d.G == g
    ax.scatter(d.bek[s] + jit[s, 0], d.n_donus[s] + jit[s, 1], s=16, marker=ISARET[g], color=RENK[g],
               edgecolor="white", linewidth=0.5, label=f"{g} (n = {s.sum()})")
ax.plot([0, 10], [0, 10], color=GRI, lw=0.8, ls="--")
ax.set_xlabel("Expected turns (rounded down)")
ax.set_ylabel("Detected turns")
ax.legend(frameon=False, loc="upper left")
ax.set_title("A. Turn count", loc="left", fontsize=9, color=MUREKKEP)
ax = eks[1]
ax.hist(d.oran_arasi.dropna(), bins=np.arange(0.5, 2.05, 0.05), color=GRI, edgecolor="white")
ax.axvline(1, color=MUREKKEP, lw=0.8, ls="--")
ax.set_xlabel("Time between turns / (corridor / speed)")
ax.set_ylabel("Participants")
ax.set_title("B. Spacing between turns", loc="left", fontsize=9, color=MUREKKEP)
plt.tight_layout()
plt.savefig(CIKTI / "fig_turns.pdf")
plt.close()
ic1 = (abs(d.n_donus - d.bek) <= 1).mean() * 100
rho = stats.spearmanr(d.beklenen, d.n_donus).statistic  # analizdeki tanım: yuvarlanmamış beklenen
dogrula("donus +-1 icinde %", ic1, 92, 0.5)
dogrula("donus Spearman r", rho, 0.75, 0.005)
dogrula("aralik medyani", d.oran_arasi.median(), 1.06, 0.005)
print("Kaydedildi:", ", ".join(sorted(p.name for p in CIKTI.glob("*.pdf"))))
