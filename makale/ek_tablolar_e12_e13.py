"""E12/E13 kayıtlı çıktılarından ek dosya tablolarını (overleaf/ek_e12_e13.tex) ve ana metin makrolarını
(overleaf/sonuclar_e13.tex) üretir. Sayılar elle yazılmaz.
Çalıştırma (15_Makale klasöründe): python ek_tablolar_e12_e13.py
"""
import os
import pandas as pd
import statsmodels.formula.api as smf

A = os.path.join("..", "10_Analiz_Genisletilmis")
O = "overleaf"


def f(x, d=2):
    t = f"{x:.{d}f}"
    if float(t) == 0:
        t = t.lstrip("-")
    return t.replace("-", "$-$")


def p_(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def ci(a, b, d=2):
    return f"{f(a, d)} to {f(b, d)}"


AD = {"Y0_20N": "20~N threshold (main)", "Y1_egim": "Slope-based", "Y2_taban": "Baseline-return", "Y3_tepe10": "10\\% of step peak"}

# ---- Tablo S3: E12 (GaitPDB)
e12 = pd.read_csv(os.path.join(A, "tablo_e12_olay_yontemleri.csv"))
# Ortalama tek destek kişi düzeyinden tam duyarlıkla (tablo 4 ondalık tutuyor: 0.4915011 -> 0.4915 -> 0.491 çift yuvarlama)
_k = pd.read_csv(os.path.join(A, "e12_kisi_cv_yontem.csv")).dropna(subset=["CV"])
_k = _k[_k.ID.isin(pd.read_csv(os.path.join(A, "kisi_cv_tum_e2.csv")).ID)]
e12["Ort. tek destek (s)"] = e12["Yöntem"].map(_k.groupby("yontem").ort_s.mean())
s3 = []
for _, r in e12.iterrows():
    s3.append(f"{AD[r['Yöntem']]} & {f(r['Ort. tek destek (s)'], 3)} & {f(r['M1'])} ({ci(r['M1 alt'], r['M1 üst'])}) & "
              f"{f(r['Şiddet'])} ({ci(r['Ş alt'], r['Ş üst'])}) & {f(r['ICC(2,1) Y0 ile'])} \\\\")

# ---- Tablo S4: E13a
e13a = pd.read_csv(os.path.join(A, "tablo_e13a_olay_dogrulugu.csv"))
s4 = []
for _, r in e13a.iterrows():
    s4.append(f"{AD[r['Yöntem']]} & {int(r['n aralık'])} & {f(r['Sapma (ms)'], 1)} & {f(r['SD (ms)'], 1)} & {f(r['OMH (ms)'], 1)} & "
              f"{f(r['BA alt'], 0)} to {f(r['BA üst'], 0)} & {f(r['Kişi içi SD medyanı'], 1)} \\\\")

# ---- Tablo S5: E13b
e13b = pd.read_csv(os.path.join(A, "tablo_e13b_donus_dogrulama.csv"))
GOR = {"SelfPace": "Straight passes, off-mat turns", "SelfPace_matTURN": "On-mat turns"}
s5 = []
for _, r in e13b[e13b["Eşik"] == 1.25].iterrows():
    s5.append(f"{GOR[r['Görev']]} & {int(r['Kayıt'])} & {f(r['Duyarlılık'])} & {f(r['Özgüllük'])} & {f(r['PKD'])} & "
              f"{f(r['Kappa (havuz)'])} & {r['Bulunan/video dönüş'].replace('/', ' / ')} & {f(r['Spearman sayı'])} \\\\")
kap_sp = e13b[e13b["Görev"] == "SelfPace"]["Kappa (havuz)"]

# ---- Tablo S6: E13c + yürüme yolu CV
e13c = pd.read_csv(os.path.join(A, "tablo_e13c_dis_tekrar.csv"))
yol = pd.read_csv(os.path.join(A, "e13_ek_yol_cv.csv"))
yol["U3_10"] = yol.UPDRS3 / 10


def yol_model(formul, terim, sadece_pd, hiz_olanlar=False):
    v = yol[yol.PD == 1] if sadece_pd else yol
    gerek = ["CV_yol"] + (["Hiz"] if ("Hiz" in formul or hiz_olanlar) else []) + (["U3_10"] if "U3_10" in formul else [])
    v = v.dropna(subset=gerek)
    m = smf.ols(formul, data=v).fit(cov_type="HC3", use_t=True)
    a, b = m.conf_int().loc[terim]
    return {"tahmin": m.params[terim], "alt": a, "ust": b, "p": m.pvalues[terim], "n": int(m.nobs)}


def c_(olcu, model):
    r = e13c[(e13c["Ölçü"] == olcu) & (e13c.Model == model)].iloc[0]
    return {"tahmin": r.tahmin, "alt": r.alt, "ust": r.ust, "p": r.p, "n": int(r.n)}


# E14: ham yürüme yolundan hesaplanan hız (Hiz_tam = PKMAS, yoksa hesaplanan)
import numpy as np
hzt = pd.read_csv(os.path.join(A, "e14_kisi_hiz_tam.csv"))[["ID", "Hiz_ham", "Hiz_tam"]]
yol = yol.merge(hzt, on="ID", how="left")
_o = yol.dropna(subset=["Hiz", "Hiz_ham"])
hiz_r = np.corrcoef(_o.Hiz, _o.Hiz_ham)[0, 1]
hiz_fark = (_o.Hiz_ham - _o.Hiz).mean()
hiz_n = len(_o)
e14 = pd.read_csv(os.path.join(A, "tablo_e14_hiz_tamamlama.csv"))


def e14_(olcu, model):
    r = e14[(e14["Ölçü"] == olcu) & (e14["Hız"] == "Hiz_tam") & (e14.Model == model)].iloc[0]
    return {"tahmin": r.tahmin, "alt": r.alt, "ust": r.ust, "p": r.p, "n": int(r.n)}


satirlar = [
    ("Insole, all intervals", "PD $-$ control, site-adjusted", c_("CV_ana", "M0")),
    ("", "PD $-$ control, speed-adjusted", c_("CV_ana", "M1")),
    ("", "Severity, speed-adjusted", c_("CV_ana", "Şiddet")),
    ("Insole, video-straight only", "PD $-$ control, speed-adjusted", c_("CV_video", "M1")),
    ("", "Severity, speed-adjusted", c_("CV_video", "Şiddet")),
    ("Walkway (reference)", "PD $-$ control, site-adjusted", yol_model("CV_yol ~ PD + C(Site)", "PD", False)),
    ("", "\\quad same, participants with speed", yol_model("CV_yol ~ PD + C(Site)", "PD", False, True)),
    ("", "PD $-$ control, speed-adjusted", yol_model("CV_yol ~ PD + Hiz + C(Site)", "PD", False)),
    ("", "Severity, site-adjusted", yol_model("CV_yol ~ U3_10 + C(Site)", "U3_10", True)),
    ("", "\\quad same, participants with speed", yol_model("CV_yol ~ U3_10 + C(Site)", "U3_10", True, True)),
    ("", "Severity, speed-adjusted", yol_model("CV_yol ~ U3_10 + Hiz + C(Site)", "U3_10", True)),
    ("Walkway, speed for all$^{a}$", "PD $-$ control, speed-adjusted", e14_("CV_yol", "PD–kontrol")),
    ("", "Severity, speed-adjusted", e14_("CV_yol", "Şiddet")),
    ("", "Severity, speed- and age-adjusted", e14_("CV_yol", "Şiddet + yaş")),
    ("Insole, speed for all$^{a}$", "Severity, speed-adjusted", e14_("CV_ana", "Şiddet")),
]
s6 = [f"{a} & {b} & {r['n']} & {f(r['tahmin'])} & {ci(r['alt'], r['ust'])} & {p_(r['p'])} \\\\" for a, b, r in satirlar]

kc = pd.read_csv(os.path.join(A, "e13c_kisi_cv.csv"))
ozet = yol.describe()
tex = r"""
\section*{Post hoc analyses}
These analyses were not in the original analysis plan. Except where stated in Section~S5, each was specified in a time-stamped plan before it was run.

\subsection*{S1. Alternative event-detection methods (GaitPDB)}
Toe-off and heel strike were re-detected with three threshold-free or adaptive rules: the steepest force slope within $\pm$0.15~s of the 20~N event, the point where force returned to baseline (walking outward while force decreased, at most 0.20~s), and 10\% of each step's peak force. Models M1 and the severity model were refitted (Table~\ref{tab:e12}).

\begin{table}[!htbp]
\centering
\caption{GaitPDB estimates by event-detection method (CV in percentage points; 95\% CI). Severity per 10 UPDRS points. ICC(2,1) of participant CV with the main method.}
\label{tab:e12}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lcccc@{}}
\toprule
Method & Mean single support (s) & PD $-$ control, speed-adjusted & Severity slope & ICC \\
\midrule
""" + "\n".join(s3) + r"""
\bottomrule
\end{tabular}
\end{table}

\subsection*{S2. Reference-based validation in an independent dataset (WearGait-PD)}
WearGait-PD \cite{anderson2026} contains """ + f"{int((yol.PD == 1).sum())} PD and {int((yol.PD == 0).sum())}" + r""" control participants who walked with pressure insoles (100~Hz) over an instrumented walkway, with video-annotated walking, turning and standing. We used the self-paced task (four passes, turns off the walkway) and the task with on-walkway turns. The same force zeroing, filter, event methods, minimum-duration rule and turn-detection algorithm (peak threshold 1.25) were applied to the insole total force and centre of pressure, with five differences: gaps of up to five samples (0.05~s) were interpolated and the signal was split at longer gaps; intervals labelled as standing were excluded instead of the first 5~s; the centre of pressure was scaled by its median and interquartile range within each foot; the corridor length was 7.92~m (off-walkway turns) or 4.88~m (on-walkway turns); and intervals longer than 2~s were dropped. The walkway reference had no minimum-duration rule, and walkway CV required at least six intervals. Insole and walkway clocks were aligned per recording by cross-correlating contact sequences; accuracy was assessed on single-support duration, which does not depend on a constant offset. Severity was the MDS-UPDRS part III total; speed came from the walkway system and was available for """ + f"{int(yol.Hiz.notna().sum())}" + r""" participants. For the remaining participants, speed was computed from the raw walkway contacts (centre of each foot contact, 1.27~cm cells; distance over time within each pass); in the """ + f"{hiz_n}" + r""" participants with both values it agreed with the walkway software ($r = """ + f"{hiz_r:.3f}" + r"""$; mean difference """ + f(hiz_fark, 3) + r"""~m/s), so a measured speed was available for all participants and is used in the models marked in Table~\ref{tab:e13c}. Turn detection in Tables~\ref{tab:e13b} and \ref{tab:e16} was run before this calculation: there the turn-spacing rule used the median speed of the diagnostic group for participants without software speed; Section~S5 repeats it with measured speed.

\begin{table}[!htbp]
\centering
\caption{Single-support duration error against the walkway (insole $-$ walkway, ms). LoA, Bland--Altman limits of agreement; within-SD, median within-participant SD of the error.}
\label{tab:e13a}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lcccccc@{}}
\toprule
Method & Intervals & Bias & SD & Mean abs.\ error & LoA & Within-SD \\
\midrule
""" + "\n".join(s4) + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{table}[!htbp]
\centering
\caption{Turn detection against video annotation (interval level, standing excluded; an interval counted as a turn if more than half of it was annotated as turning). PPV, positive predictive value; $\rho$, Spearman correlation between detected and annotated turns per recording. Agreement was similar for peak thresholds 1.0--2.25 (pooled $\kappa$ """ + f"{f(kap_sp.min())}--{f(kap_sp.max())}" + r""" for straight passes).}
\label{tab:e13b}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lccccccc@{}}
\toprule
Task & Recordings & Sensitivity & Specificity & PPV & $\kappa$ & Detected / annotated & $\rho$ \\
\midrule
""" + "\n".join(s5) + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{table}[!htbp]
\centering
\caption{Main models repeated in WearGait-PD (self-paced task). Insole CV (mean """ + f"{f(kc.CV_ana.mean(), 1)}" + r"""\%) was inflated mainly by steps outside the walkway (gait initiation and termination); walkway CV (mean """ + f"{f(ozet.loc['mean', 'CV_yol'], 1)}" + r"""\%, median """ + f"{yol.n_yol.median():.0f}" + r""" intervals per participant) is shown as a reference. Severity per 10 MDS-UPDRS III points within PD. The walkway analysis was exploratory. $^{a}$Walkway-software speed, or speed computed from raw walkway contacts where missing.}
\label{tab:e13c}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}llcccc@{}}
\toprule
Measure & Model & $n$ & Estimate & 95\% CI & $p$ \\
\midrule
""" + "\n".join(s6) + r"""
\bottomrule
\end{tabular}
\end{table}
"""

# ---- E15 / E16 (post hoc dönüş sınamaları; plan E15_E16_DONUS_PLANI.md)
import re as _re
e15 = pd.read_csv(os.path.join(A, "tablo_e15_rastgele_pencere.csv"))
_c15 = open(os.path.join(A, "e15_cikti.txt"), encoding="utf-8").read()
_o15 = pd.read_csv(os.path.join(A, "e15_ozet.csv")).iloc[0]  # tam duyarlık (e15_ozet.py)
icc_yok, icc_alg15, icc_kirp = _o15.icc_yok, _o15.icc_alg, _o15.icc_kirp
_y15 = _re.search(r"ilk/ikinci yarı: silme yok ([\d.]+) \| algoritma ([\d.]+)", _c15)
e15b = e15.iloc[0]
_dci = [float(x) for x in e15b["ΔICC %95 GA"].split("–")]
s7 = [f"No intervals removed & {f(icc_yok)} & --- & --- \\\\",
      f"Algorithm turn windows & {f(icc_alg15)} & --- & --- \\\\"]
for _, r in e15.iterrows():
    ad = {"(birincil)": "Random windows, same number and widths (primary)", "(S1)": "Random windows, first/second half",
          "(S2)": "Random blocks, same number of intervals"}[r["Analiz"].split()[-1]]
    if r["Analiz"].endswith("(S1)"):
        ad += f" (algorithm {f(r['ICC algoritma'])})"
    s7.append(f"{ad} & {f(r['Rastgele medyan'])} ({f(r['Rastgele %2,5'])} to {f(r['Rastgele %97,5'])}) & {f(r['Yüzdelik sıra'], 1)} & {f(r['Tek yönlü p'], 4)} \\\\")
s7.append(f"Trimming the same number of most outlying intervals & {f(icc_kirp)} & --- & --- \\\\")
e16 = pd.read_csv(os.path.join(A, "tablo_e16_cv_uyumu.csv"))
e16k = pd.read_csv(os.path.join(A, "tablo_e16_karar.csv"))
e16o = pd.read_csv(os.path.join(A, "tablo_e16_kacan_fazla.csv")).set_index("Görev")
AD16 = {"algoritma": "Algorithm", "ayıklama yok": "No removal", "alg ∪ video (kaçanlar düzeltilmiş)": "Algorithm $\\cup$ video",
        "alg ∩ video (fazlalar düzeltilmiş)": "Algorithm $\\cap$ video"}
s8 = []
for gorev, gad in [("SelfPace", "Off walkway"), ("SelfPace_matTURN", "On walkway")]:
    v = e16[(e16["Görev"] == gorev) & (e16["Referans"] == "CV_vid")]
    for i, (_, r) in enumerate(v.iterrows()):
        s8.append(f"{gad if i == 0 else ''} & {AD16[r['Karşılaştırma'].split(' vs ')[0]]} & {r['n']} & {f(r['ICC'])} ({ci(r['ICC alt'], r['ICC üst'])}) & "
                  f"{f(r['Yanlılık'])} ({ci(r['Yanlılık alt'], r['Yanlılık üst'])}) & {ci(r['UyS alt'], r['UyS üst'], 1)} & {f(r['OMF'])} \\\\")
    k_ = e16k[(e16k["Görev"] == gorev) & (e16k["Referans"] == "CV_vid")].iloc[0]
    s8.append(f" & Random windows$^{{a}}$ & {k_['n']} & {f(k_['Rastgele ICC medyan'])} ({ci(k_['Rastgele ICC %2,5'], k_['Rastgele ICC %97,5'])}) & --- & --- & "
              f"{f(k_['Rastgele OMF medyan'])} \\\\")
ka = e16k[(e16k["Görev"] == "SelfPace") & (e16k["Referans"] == "CV_vid")].iloc[0]
ra = e16[(e16["Görev"] == "SelfPace") & (e16["Referans"] == "CV_vid") & e16["Karşılaştırma"].str.startswith("algoritma")].iloc[0]
rn = e16[(e16["Görev"] == "SelfPace") & (e16["Referans"] == "CV_vid") & e16["Karşılaştırma"].str.startswith("ayıklama")].iloc[0]
o_sp = e16o.loc["SelfPace"]
e16b = pd.read_csv(os.path.join(A, "tablo_e16b_ek_uyum.csv"))
e16r = pd.read_csv(os.path.join(A, "tablo_e16b_oran.csv")).set_index("Görev")
b_sp = e16b[(e16b["Görev"] == "SelfPace") & (e16b["Referans"] == "CV_vid")].iloc[0]
r_sp = e16r.loc["SelfPace"]
c_sp = pd.read_csv(os.path.join(A, "tablo_e16b_cikan.csv")).iloc[0]
s9 = []
for gorev, gad in [("SelfPace", "Off walkway"), ("SelfPace_matTURN", "On walkway")]:
    for ref, rad in [("CV_vid", "Any overlap"), ("CV_vid50", "$\\geq$50\\% overlap")]:
        r = e16b[(e16b["Görev"] == gorev) & (e16b["Referans"] == ref)].iloc[0]
        lo_ci = ci(r["UyS alt GA a"], r["UyS alt GA u"], 1)
        hi_ci = ci(r["UyS üst GA a"], r["UyS üst GA u"], 1)
        sl_ci = ci(r["Eğim GA a"], r["Eğim GA u"])
        oran = (f"{f(e16r.loc[gorev, 'Oran UyS alt'])} to {f(e16r.loc[gorev, 'Oran UyS üst'])}" if ref == "CV_vid" else "---")
        s9.append(f"{gad} & {rad} & {r['n']} & {f(r['UyS alt'], 1)} ({lo_ci}) & {f(r['UyS üst'], 1)} ({hi_ci}) & "
                  f"{f(r['Orantılı eğim'])} ({sl_ci}) & {f(r['Spearman |fark|~ort'])} & {oran} \\\\")
tex += r"""
\subsection*{S3. Post hoc tests of turn removal}
Two analyses, specified in a time-stamped plan before they were run, tested whether the reliability gain from turn removal reflects correctly identified turns. Reliability here is split-half reliability within one recording: for each participant, the CV of the odd-numbered and of the even-numbered intervals was computed, and ICC(2,1) (two-way random effects, absolute agreement, single measures \cite{shrout1979}) was estimated between the two; it is not test--retest reliability. In GaitPDB, each participant's algorithm windows were replaced by the same number of windows of the same widths placed at random within the recording ($R=2000$ repetitions, seed 4011), and the odd--even ICC was recomputed each time (Table~\ref{tab:e15}). The reported 95\% range is the 2.5th to 97.5th percentile of this randomisation distribution, not a confidence interval. The pre-specified one-sided Monte Carlo $p$ is $(1+\#\{\text{random ICC}\geq\text{algorithm ICC}\})/(R+1)$; no random repetition reached the algorithm ICC, so $p=1/2001=0.0005$, the smallest value attainable with 2000 repetitions. One primary comparison was pre-specified (the first/second-half and block analyses are sensitivity analyses), so no multiplicity correction was applied. The confidence interval of the ICC difference comes from 1000 participant bootstrap resamples (seed 4012).

In WearGait-PD, the CV after removing algorithm-detected turns was compared with the CV after removing video-annotated turns, using the same overlap rule (Table~\ref{tab:e16}). ICC was ICC(2,1) as above, with a 95\% confidence interval from 2000 participant bootstrap resamples. Bland--Altman limits of agreement are the bias $\pm 1.96$ standard deviations of the differences; their 95\% confidence intervals use the approximate method of Bland and Altman \cite{bland1999} (Table~\ref{tab:e16b}). Agreement was pre-defined as acceptable if the lower ICC confidence limit was at least 0.75, the mean absolute difference was smaller than without turn removal, and the bias confidence interval included zero or the bias was below 0.5 percentage points. The limits of agreement were not among these criteria, but they show the size of individual differences: although ICC was """ + f"{f(ra['ICC'])}" + r""", the limits spanned """ + f"{f(ra['UyS üst'] - ra['UyS alt'], 1)}" + r""" percentage points (turns off the walkway), so individual values from the two methods are not interchangeable. The differences did not change with the mean (proportional-bias slope """ + f"{f(b_sp['Orantılı eğim'])}" + r""", 95\% CI """ + ci(b_sp["Eğim GA a"], b_sp["Eğim GA u"]) + r"""; $p=""" + f"{f(b_sp['Eğim p'])}" + r"""$), but their absolute size increased with it (Spearman $\rho=""" + f"{f(b_sp['Spearman |fark|~ort'])}" + r"""$, $p<0.001$). On the ratio scale, which removed this dependence ($\rho=""" + f"{r_sp['Spearman |logfark|~ort']:.2f}" + r"""$), the algorithm CV lay between """ + f"{f(r_sp['Oran UyS alt'])}" + r""" and """ + f"{f(r_sp['Oran UyS üst'])}" + r""" times the video-referenced CV (95\% limits).

Event-level classification is reported separately from CV agreement and is not a measure of it. A video turn was one run of consecutive samples labelled as turning; it counted as detected if any algorithm window overlapped it in time, with no added tolerance, and a window counted as extra if it overlapped no annotated turn. Matching was not one-to-one (one window could cover several annotated turns and the reverse), so the two rates are not complementary. Turns off the walkway: of """ + f"{int(o_sp['Video bölüm'])}" + r""" video-annotated turns in """ + f"{int(o_sp['Kayıt'])}" + r""" recordings, """ + f"{int(o_sp['Kaçan'])}" + r""" (""" + f"{f(100 * (1 - o_sp['Olay duyarlılığı']), 0)}" + r"""\%) overlapped no algorithm window (missed; denominator, annotated turns); of """ + f"{int(o_sp['Pencere'])}" + r""" algorithm windows, """ + f"{int(o_sp['Fazla pencere'])}" + r""" (""" + f"{f(100 * o_sp['Fazla oranı'], 0)}" + r"""\%) overlapped no annotated turn (extra; denominator, algorithm windows). CV agreement used the """ + f"{int(ra['n'])}" + r""" recordings in which at least 10 intervals remained after both removals. Of the """ + f"{int(c_sp['Kayıt'])}" + r""" recordings, """ + f"{int(c_sp['Toplam <10'])}" + r""" had fewer than 10 intervals in total and """ + f"{int(c_sp['Algoritma sonrası <10'])}" + r""" had fewer than 10 left after algorithm removal (""" + f"{int(c_sp['Video sonrası <10'])}" + r""" after video removal). In these """ + f"{int(c_sp['Algoritma sonrası <10'])}" + r""", the algorithm removed a median of """ + f"{f(c_sp['Çıkan: alg silinen medyan'], 0)}" + r""" intervals (""" + f"{f(c_sp['Çıkan: alg silinen oran medyan %'], 0)}" + r"""\%) against """ + f"{f(c_sp['Çıkan: video silinen medyan'], 0)}" + r""" for video, compared with """ + f"{f(c_sp['Kalan: alg silinen oran medyan %'], 0)}" + r"""\% in the retained recordings, so excluding them may overstate agreement.

\begin{table}[!htbp]
\centering
\caption{GaitPDB: odd--even ICC(2,1) of CV after removing algorithm windows versus random windows ($n=164$). Percentile, position of the algorithm ICC in the random distribution; $p$, pre-specified one-sided Monte Carlo $p$ (Section S3). Difference between the algorithm ICC and the random median: """ + f"{f(e15b['ΔICC'])} (95\\% CI {ci(*_dci)})" + r""".}
\label{tab:e15}
\small
\begin{tabularx}{\textwidth}{@{}Xccc@{}}
\toprule
Intervals removed & ICC (random: median, 2.5th--97.5th percentile) & Percentile & $p$ \\
\midrule
""" + "\n".join(s7) + r"""
\bottomrule
\end{tabularx}
\end{table}

\begin{table}[!htbp]
\centering
\caption{WearGait-PD: agreement of insole CV (percentage points) with the CV after removing video-annotated turns. Task: turns off or on the walkway. Compared CV after removing intervals overlapping algorithm windows; their union or intersection with video-annotated turns (misses or extra windows corrected); or $^{a}$random windows of the same number and widths (median and 2.5th--97.5th percentile of 500 repetitions). Bias and LoA (limits of agreement), compared CV minus reference; MAD, mean absolute difference.}
\label{tab:e16}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}llccccc@{}}
\toprule
Task & Compared CV & $n$ & ICC (95\% CI) & Bias (95\% CI) & LoA & MAD \\
\midrule
""" + "\n".join(s8) + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{table}[!htbp]
\centering
\caption{WearGait-PD: Bland--Altman details for algorithm turn removal versus video-referenced CV (percentage points). LoA, limits of agreement with 95\% CI \cite{bland1999}; slope, regression of the difference on the mean (proportional bias); $\rho$, Spearman correlation of the absolute difference with the mean; ratio LoA, 95\% limits of algorithm CV / video CV from log-transformed values.}
\label{tab:e16b}
\scriptsize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}llcccccc@{}}
\toprule
Task & Video rule & $n$ & Lower LoA (95\% CI) & Upper LoA (95\% CI) & Slope (95\% CI) & $\rho$ & Ratio LoA \\
\midrule
""" + "\n".join(s9) + r"""
\bottomrule
\end{tabular}
\end{table}
"""

open(os.path.join(O, "ek_e12_e13.tex"), "w", encoding="utf-8").write(tex)

# Ana metin makroları
r0 = e13a[e13a["Yöntem"] == "Y0_20N"].iloc[0]
b = e13b[(e13b["Görev"] == "SelfPace") & (e13b["Eşik"] == 1.25)].iloc[0]
w0, ws = satirlar[5][2], satirlar[7][2]
u0, us = satirlar[8][2], satirlar[10][2]
fd, fs, fsa = e14_("CV_yol", "PD–kontrol"), e14_("CV_yol", "Şiddet"), e14_("CV_yol", "Şiddet + yaş")
_p = yol[(yol.PD == 1)].dropna(subset=["Hiz_tam", "UPDRS3", "Yas"]).copy()
_p["disi"] = (~_p.Hiz_tam.between(1.0, 1.3)).astype(int)
_m = smf.ols("UPDRS3 ~ disi + Yas + C(Site)", data=_p).fit(cov_type="HC3", use_t=True)
sel = {"tahmin": _m.params["disi"], "p": _m.pvalues["disi"]}
sel_n = int(yol[(yol.PD == 1) & yol.Hiz_tam.notna() & ~yol.Hiz_tam.between(1.0, 1.3)].shape[0])
mak = {
    "wgPD": int((yol.PD == 1).sum()), "wgCO": int((yol.PD == 0).sum()), "wgSpeedN": int(yol.Hiz.notna().sum()),
    "wgBias": f(r0["Sapma (ms)"], 0), "wgMAE": f(r0["OMH (ms)"], 0),
    "wgYthreeWithin": f(e13a[e13a["Yöntem"] == "Y3_tepe10"]["Kişi içi SD medyanı"].iloc[0], 0),
    "wgYzeroWithin": f(r0["Kişi içi SD medyanı"], 0),
    "wgSens": f(b["Duyarlılık"]), "wgSpec": f(b["Özgüllük"]), "wgKappa": f(b["Kappa (havuz)"]),
    "wgTurns": b["Bulunan/video dönüş"].replace("/", " versus "),
    "wgInsoleCV": f(kc.CV_ana.mean(), 0), "wgWalkCV": f(ozet.loc["mean", "CV_yol"], 1),
    "wgDiff": f(w0["tahmin"]), "wgDiffCI": ci(w0["alt"], w0["ust"]), "wgDiffP": p_(w0["p"]),
    "wgDiffAdj": f(ws["tahmin"]), "wgDiffAdjCI": ci(ws["alt"], ws["ust"]), "wgDiffAdjN": ws["n"],
    "wgSlope": f(u0["tahmin"]), "wgSlopeCI": ci(u0["alt"], u0["ust"]), "wgSlopeP": p_(u0["p"]), "wgSlopeN": u0["n"],
    "wgSlopeAdj": f(us["tahmin"]), "wgSlopeAdjCI": ci(us["alt"], us["ust"]), "wgSlopeAdjN": us["n"],
    "wgHizR": f"{hiz_r:.2f}", "wgHizN": hiz_n,
    "wgFullDiff": f(fd["tahmin"]), "wgFullDiffCI": ci(fd["alt"], fd["ust"]),
    "wgFullSlope": f(fs["tahmin"]), "wgFullSlopeCI": ci(fs["alt"], fs["ust"]), "wgFullSlopeP": p_(fs["p"]), "wgFullSlopeN": fs["n"],
    "wgFullSlopeAgeP": p_(fsa["p"]),
    "wgSelN": sel_n, "wgSelUthree": f(sel["tahmin"], 1), "wgSelUthreeP": p_(sel["p"]),
    "eTwelveMOneMin": f(e12.M1.min()), "eTwelveMOneMax": f(e12.M1.max()),
    "eTwelveSlopeMin": f(e12["Şiddet"].min()), "eTwelveSlopeMax": f(e12["Şiddet"].max()),
    "eFifteenNone": f(icc_yok), "eFifteenAlg": f(icc_alg15), "eFifteenRandMed": f(e15b["Rastgele medyan"]),
    "eFifteenRandRange": ci(e15b["Rastgele %2,5"], e15b["Rastgele %97,5"]), "eFifteenP": f(e15b["Tek yönlü p"], 4),
    "eFifteenTrim": f(icc_kirp),
    "eSixteenICC": f(ra["ICC"]), "eSixteenICCCI": ci(ra["ICC alt"], ra["ICC üst"]),
    "eSixteenBias": f(ra["Yanlılık"]), "eSixteenBiasCI": ci(ra["Yanlılık alt"], ra["Yanlılık üst"]),
    "eSixteenLoA": ci(ra["UyS alt"], ra["UyS üst"], 1), "eSixteenMAD": f(ra["OMF"]), "eSixteenMADnone": f(rn["OMF"]),
    "eSixteenMiss": f(100 * (1 - o_sp["Olay duyarlılığı"]), 0), "eSixteenExtra": f(100 * o_sp["Fazla oranı"], 0),
    "eTwelveMOneSig": int((e12["M1 alt"] > 0).sum()), "eTwelveSlopeSig": int((e12["Ş alt"] > 0).sum()),
}
with open(os.path.join(O, "sonuclar_e13.tex"), "w", encoding="utf-8") as h:
    h.write("% ek_tablolar_e12_e13.py tarafından üretildi; elle düzenlemeyin.\n")
    for k_, v_ in mak.items():
        h.write(f"\\newcommand{{\\{k_}}}{{{v_}}}\n")
for k_, v_ in mak.items():
    print(k_, "=", v_)
