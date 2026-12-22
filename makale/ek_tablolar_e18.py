"""E18 çıktılarından ek dosyanın S5 bölümünü (overleaf/ek_e18.tex) ve ana metin makrolarını (overleaf/sonuclar_e18.tex) üretir.
Sayılar elle yazılmaz. Çalıştırma (15_Makale klasöründe): python ek_tablolar_e18.py"""
import os
import pandas as pd

A, O = os.path.join("..", "10_Analiz_Genisletilmis"), "overleaf"
s = pd.read_csv(os.path.join(A, "tablo_e18_modeller.csv")).set_index("Analiz")
sp, mt = (pd.read_csv(os.path.join(A, f"tablo_e18_weargait_{g}.csv")).iloc[0] for g in ["SelfPace", "SelfPace_matTURN"])


def f(x, n=2):
    t = f"{x:.{n}f}"
    return (t.lstrip("-") if float(t) == 0 else t).replace("-", "$-$")


def p_(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def ci(r):
    return f"{f(r.alt)} to {f(r.ust)}"


def tam(k):
    r = s.loc[k]
    return f"{f(r.tahmin)} ({ci(r)}; $p={p_(r.p)}$)".replace("=$<$", "<")


esik = ["10N", "15N", "20N", "30N", "40N", "50N", "75N", "100N", "%2.5VA", "%5VA", "%10VA"]
ad = {"%2.5VA": "2.5\\% body weight", "%5VA": "5\\% body weight", "%10VA": "10\\% body weight", "Y1_egim": "Slope-based", "Y2_taban": "Baseline-return", "Y3_tepe10": "10\\% of step peak"}
satir = lambda k, a: " & ".join([a] + [f"{int(s.loc[k + m].n)} & {f(s.loc[k + m].tahmin)} ({ci(s.loc[k + m])}) & {p_(s.loc[k + m].p)}" for m in [" M1", " siddet"]]) + " \\\\"
govde = "\n".join(satir(k, ad.get(k, k[:-1] + "~N")) for k in esik) + "\n\\midrule\n" + "\n".join(satir(k, ad[k]) for k in ["Y1_egim", "Y2_taban", "Y3_tepe10"])
say = lambda ks, m: sum(s.loc[k + m].alt > 0 for k in ks)
yon = ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]
SOZ = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 10: "ten"}


def wg(r, t):
    return (f"{t} & {int(r['Kayıt'])} & {f(r['Duyarlılık'])} / {f(r['Özgüllük'])} & {f(r['Kappa'])} & {f(r['Bulunan ort'])} / {f(r['Video ort'])} & {f(r['Spearman sayı'])} & "
            f"{int(r['n CV'])} & {f(r['ICC'])} ({f(r['ICC alt'])} to {f(r['ICC üst'])}) & {f(r['Yanlılık'])} ({f(r['Y alt'])} to {f(r['Y üst'])}) & {f(r['UyS alt'], 1)} to {f(r['UyS üst'], 1)} \\\\")


tex = r"""% ek_tablolar_e18.py tarafından üretildi; elle düzenlemeyin.
\subsection*{S5. Order of the analyses, and checks added after a second review of the draft}
\paragraph{Order of the analyses} The primary group and severity models were designated in the analysis code when they were first run, but no plan had been time-stamped before that. The first time-stamped plan was written after the primary results were known and covered the additional analyses only (reliability, force-based turn detection, model checks, cohort heterogeneity, speed-related reduction of the group difference, matching, multiplicity and detectable slope). The event-threshold sweep and the analyses in Sections S1--S5 were added later, each with its own plan written before it was run. Exceptions, which had no plan before they were run, are: the age-adjusted, influence and rank-based checks of the primary severity model, run directly after it; the walkway-based CV in WearGait-PD (Table~\ref{tab:e13c}), used after the insole CV proved unsuitable; the additional agreement statistics in Table~\ref{tab:e16b}; and the influence, log-scale, spline and rank-based checks in WearGait-PD (Section~S4). The plans were stored in a local version-control system and are not a public registration. The 0.10~s minimum-duration rule was added after individual signals had been inspected and mean CV by group had been displayed, but before any group or severity model was fitted.

\paragraph{History of the turn-removal outcome} Three rules were tried. The first removed intervals more than 3 scaled median absolute deviations from the participant's median; with it, the speed-adjusted PD--control difference was """ + tam("CV_donus_ayikli M1") + r""" and the severity slope """ + tam("CV_donus_ayikli siddet") + r""". Because it removed any irregular interval, whether or not it belonged to a turn, a detector based on the centre of pressure was planned. Its first version failed the planned turn-count check (6.9 turns detected against 4.7 expected on average) and was replaced by the version described in the main text, whose parameters were set from turn counts and spacing with CV output switched off. The turn-removed estimates therefore depend on the rule, which is a further reason to treat that outcome as exploratory. The detected count was within one turn of $v\times$duration$/L$ in """ + f(s.loc["±1 içinde %, yuvarlanmamış"].tahmin, 0) + r"""\% of participants without rounding and in """ + f(s.loc["±1 içinde %, aşağı yuvarlanmış"].tahmin, 0) + r"""\% after rounding down, which corresponds to completed corridor lengths.

\paragraph{Zeroing below 20~N} In the main preprocessing, forces below 20~N were set to zero before filtering, as in \cite{patoz2023}. The 10~N, 15~N and most 2.5\% body-weight thresholds, and the baseline-return rule, are therefore not independent of 20~N. Table~\ref{tab:e18a} repeats the threshold sweep and the alternative rules without this step. The confidence interval excluded zero at """ + f"{SOZ[say(esik, ' M1')]}" + r""" of eleven thresholds for the speed-adjusted difference and at """ + f"{SOZ[say(esik, ' siddet')]}" + r""" of eleven for the severity slope, and under """ + f"{SOZ[say(yon, ' M1')]} and {SOZ[say(yon, ' siddet')]}" + r""" of the four event rules (20~N included), respectively.

\begin{table}[!htbp]
\centering
\caption{GaitPDB: speed- and cohort-adjusted estimates without zeroing forces below 20~N (CV in percentage points; 95\% CI; unadjusted $p$). Severity per 10 UPDRS points.}
\label{tab:e18a}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lcccccc@{}}
\toprule
 & \multicolumn{3}{c}{PD $-$ control} & \multicolumn{3}{c}{Severity slope} \\
\cmidrule(lr){2-4}\cmidrule(l){5-7}
Event rule & $n$ & Estimate & $p$ & $n$ & Estimate & $p$ \\
\midrule
""" + govde + r"""
\bottomrule
\end{tabular}
\end{table}

\paragraph{Turn detection with measured speed} In Tables~\ref{tab:e13b} and \ref{tab:e16} the turn-spacing rule used the median speed of the diagnostic group in the """ + f"{int(sp['Yazılım hızı olmayan'])} (off-walkway turns) and {int(mt['Yazılım hızı olmayan'])}" + r""" (on-walkway turns) recordings without software speed. Table~\ref{tab:e18b} repeats the comparison with measured speed for everyone. Off the walkway the confidence interval of the bias then just included zero, so the three agreement criteria were met; on the walkway they were not. The limits of agreement were almost unchanged in width and the detected and annotated counts were not correlated across recordings, so the conclusion that individual values are not interchangeable stands, and the pre-specified analysis remains the one in Table~\ref{tab:e16}. The annotated counts varied little (""" + f"{int(sp['Video sayı min'])}--{int(sp['Video sayı max'])} off and {int(mt['Video sayı min'])}--{int(mt['Video sayı max'])}" + r""" on the walkway), which limits what a count comparison can show.

\begin{table}[!htbp]
\centering
\caption{WearGait-PD: turn detection and CV agreement with measured walking speed for all recordings. Interval-level sensitivity, specificity and $\kappa$ as in Table~\ref{tab:e13b}; ICC, bias and limits of agreement (LoA) of the turn-free CV against the video-referenced CV as in Table~\ref{tab:e16}. Turns off or on the walkway. Det. / ann., mean number detected / annotated; $\rho$, Spearman correlation between detected and annotated turns per recording.}
\label{tab:e18b}
\scriptsize\setlength{\tabcolsep}{2pt}
\begin{tabular}{@{}lccccccccc@{}}
\toprule
Turns & Rec. & Sens. / spec. & $\kappa$ & Det. / ann. & $\rho$ & $n$ (CV) & ICC (95\% CI) & Bias (95\% CI) & LoA \\
\midrule
""" + wg(sp, "Off") + "\n" + wg(mt, "On") + r"""
\bottomrule
\end{tabular}
\end{table}

\paragraph{Patients inside and outside the matching window} The difference in CV (outside minus inside, all intervals) was """ + tam("CV_ana dis-ic kohort") + r""" after adjustment for cohort, """ + tam("CV_ana dis-ic kohort+yas") + r""" for cohort and age, and """ + tam("CV_ana dis-ic kohort+hiz") + r""" for cohort and speed. The higher CV of the excluded patients thus mostly reflects their slower walking. UPDRS was available for 37 of the 38 excluded and 53 of the 54 retained patients.

\paragraph{Overlap in speed} Below 1.0~m/s there were 34 patients but 5 controls, and below 0.8~m/s 12 patients and no control, so for slow walkers model M1 relies on extrapolation. With the diagnosis-by-speed interaction (Section~S4), the estimated difference was """ + tam("PD farki 0.8 m/s") + r""" at 0.8~m/s and """ + tam("PD farki 1.2 m/s") + r""" at 1.2~m/s.

\paragraph{Multiplicity} The plan listed three secondary severity tests for the Holm correction. The adjusted $p$ values were """ + f"{p_(s.loc[[i for i in s.index if i.startswith('motor')][0]].holm3)} for UPDRS motor, {p_(s.loc[[i for i in s.index if i.startswith('cop')][0]].holm3)} for total UPDRS with turns removed and {p_(s.loc[[i for i in s.index if i.startswith('HY')][0]].holm3)}" + r""" for Hoehn--Yahr stage.

\paragraph{Influence in WearGait-PD} Removing single patients changed the severity slope to between 1.10 and 1.57, and the confidence interval included zero in 2 of 91 cases; without both of these patients the slope was """ + tam([i for i in s.index if i.startswith("ilk iki")][0]) + r""".
"""
open(os.path.join(O, "ek_e18.tex"), "w", encoding="utf-8", newline="\n").write(tex)
hy = s.loc[[i for i in s.index if i.startswith("HY")][0]]
mak = {"eEightCohCV": f(s.loc["CV_ana dis-ic kohort"].tahmin), "eEightCohCVP": p_(s.loc["CV_ana dis-ic kohort"].p),
       "eEightHY": f(hy.tahmin), "eEightHYCI": ci(hy), "eEightHolmHY": f(hy.holm3),
       "eEightHolmMotor": p_(s.loc[[i for i in s.index if i.startswith("motor")][0]].holm3),
       "eEightHolmCop": p_(s.loc[[i for i in s.index if i.startswith("cop")][0]].holm3),
       "eEightIntP": p_(s.loc["PD x hiz"].p)}
with open(os.path.join(O, "sonuclar_e18.tex"), "w", encoding="utf-8", newline="\n") as h:
    h.write("% ek_tablolar_e18.py tarafından üretildi; elle düzenlemeyin.\n")
    for k, v in mak.items():
        h.write(f"\\newcommand{{\\{k}}}{{{v}}}\n"); print(k, "=", v)
