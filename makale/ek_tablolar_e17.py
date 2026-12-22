"""E17 çıktılarından ek dosyanın S4 bölümünü (overleaf/ek_e17.tex) ve ana metin makrolarını (overleaf/sonuclar_e17.tex) üretir.
Sayılar elle yazılmaz. Çalıştırma (15_Makale klasöründe): python ek_tablolar_e17.py"""
import os
import pandas as pd

A, O = os.path.join("..", "10_Analiz_Genisletilmis"), "overleaf"
s = pd.read_csv(os.path.join(A, "tablo_e17_modeller.csv"))
d = pd.read_csv(os.path.join(A, "tablo_e17_diger.csv")).set_index("anahtar").deger


def f(x, n=2):
    t = f"{x:.{n}f}"
    return (t.lstrip("-") if float(t) == 0 else t).replace("-", "$-$")


def p_(p):
    return "$<$0.001" if p < 0.001 else f"{p:.3f}"


def r_(bolum, ad, model):
    r = s[(s.bolum == bolum) & (s.ad == ad) & (s.model == model)]
    assert len(r) == 1, (bolum, ad, model, len(r))
    return r.iloc[0]


def hc(r, n=2):
    return f"{int(r.n)} & {f(r.tahmin, n)} ({f(r.alt, n)} to {f(r.ust, n)}) & {p_(r.p)}"


def ci(r):
    return f"{f(r.alt)} to {f(r.ust)}"


GP = [("Ana", "ana", "Main analysis (left single support)"),
      ("A", "sag", "Right single support"), ("A", "iki_birlesik", "Both legs, intervals pooled$^{a}$"), ("A", "iki_ort", "Both legs, mean of the two CVs"),
      ("B", "agirlik", "Weighted by number of intervals"), ("B", "n_esdegisken", "Number of intervals as covariate"),
      ("B", "en_az75", "At least 75 intervals"), ("B", "ilk60", "First 60 intervals of each participant"),
      ("C", "yas_cinsiyet", "Adjusted for age and sex"), ("E", "kural_degismeyen", "Unaffected by the 0.10~s rule"),
      ("F", "stride", "Stride-time CV instead of single support")]
g = "\n".join(f"{ad} & {hc(r_(b, k, 'M1'))} & {hc(r_(b, k, 'Siddet'))} \\\\" for b, k, ad in GP)
WG = [("B", "wg_ana", "All patients, speed for all"), ("B", "wg_agirlik", "Weighted by number of intervals"), ("B", "wg_en_az10", "At least 10 walkway intervals"),
      ("G2", "wg_hiz_spline", "Spline for speed"), ("G2", "wg_etkili3_disi", "Three most influential patients removed"),
      ("G", "yazilim_var", "Patients with software speed"), ("G", "yazilim_yok", "Patients without software speed"),
      ("G2", "wg_etkili3_disi_yazilim_yok", "\\quad same, three influential patients removed")]
w = "\n".join(f"{ad} & {hc(r_(b, k, 'Siddet'))} \\\\" for b, k, ad in WG)

# --- WearGait akışı
y = pd.read_csv(os.path.join(A, "e13_ek_yol_cv.csv"))
kc = pd.read_csv(os.path.join(A, "e13c_kisi_cv.csv")).merge(y[["ID", "PD", "UPDRS3", "Hiz"]], on="ID")
e = pd.read_csv(os.path.join(A, "e16_kisi_cv.csv")).merge(y[["ID", "PD"]], on="ID")


def n_(v):
    return f"{len(v)} & {int((v.PD == 1).sum())} & {int((v.PD == 0).sum())}"


sp, mt = e[e.gorev == "SelfPace"], e[e.gorev == "SelfPace_matTURN"]
cvv = kc[kc.CV_ana.notna()]
mt_top, mt_alg = int(mt.CV_tum.isna().sum()), int((mt.CV_tum.notna() & mt.CV_alg.isna()).sum())
mt_vid = int((mt.CV_tum.notna() & mt.CV_alg.notna() & mt.CV_vid.isna()).sum())
u = y[(y.PD == 1) & y.UPDRS3.notna()]
akis = "\n".join([
    f"Clinical data and self-paced walkway recording & {n_(y)} & --- \\\\",
    f"\\quad with walkway-software speed & {n_(y[y.Hiz.notna()])} & Speed not reported by the software \\\\",
    f"\\quad patients with complete MDS-UPDRS III & {n_(u)} & At least one item missing \\\\",
    f"\\quad\\quad and walkway-software speed & {n_(u[u.Hiz.notna()])} & Speed not reported by the software \\\\",
    f"Insole signal, self-paced task & {n_(kc)} & No foot contact detected in the insole signal \\\\",
    f"Insole CV, self-paced task & {n_(cvv)} & Fewer than 10 intervals \\\\",
    f"\\quad with walkway-software speed & {n_(cvv[cvv.Hiz.notna()])} & Speed not reported by the software \\\\",
    f"\\quad patients with complete MDS-UPDRS III & {n_(cvv[(cvv.PD == 1) & cvv.UPDRS3.notna()])} & At least one item missing \\\\",
    f"CV agreement, turns off the walkway & {n_(sp[sp.CV_alg.notna() & sp.CV_vid.notna()])} & Fewer than 10 intervals after turn removal \\\\",
    f"Insole signal, task with on-walkway turns & {n_(mt)} & No recording or no foot contact detected \\\\",
    f"CV agreement, turns on the walkway & {n_(mt[mt.CV_alg.notna() & mt.CV_vid.notna()])} & Fewer than 10 intervals after turn removal \\\\"])


def os_(k, n=1):
    return f"{f(d[k + '_ort'], n)} $\\pm$ {f(d[k + '_sd'], n)}"


def dort(k, n=1):
    return " & ".join(os_(f"{ds}_{gr}_{k}", n) for ds, gr in [("gp", "PD"), ("gp", "CO"), ("wg", "PD"), ("wg", "CO")])


def kad(ds, gr):
    return f"{int(d[f'{ds}_{gr}_kadin_n'])} ({f(100 * d[f'{ds}_{gr}_kadin_ort'], 0)})"


kars = "\n".join([
    f"Age (years) & {dort('yas')} \\\\",
    f"Women, $n$ (\\%) & {kad('gp', 'PD')} & {kad('gp', 'CO')} & {kad('wg', 'PD')} & {kad('wg', 'CO')} \\\\",
    f"Walking speed (m/s) & {dort('hiz', 2)} \\\\",
    f"Motor score & {os_('gp_PD_sid')} & --- & {os_('wg_PD_sid')} & --- \\\\",
    f"Hoehn--Yahr stage & {os_('gp_PD_hy', 2)} & --- & {os_('wg_PD_hy', 2)} & --- \\\\",
    f"Single-support CV (\\%) & {dort('cv')} \\\\",
    f"Intervals per participant, median & {f(d['gp_PD_n_med'], 0)} & {f(d['gp_CO_n_med'], 1)} & {f(d['wg_PD_n_med'], 0)} & {f(d['wg_CO_n_med'], 0)} \\\\"])

mot, dis, xh, xhp, uxh = r_("D", "motor", "Siddet"), r_("D", "motor_disi", "Siddet"), r_("C", "tani_x_hiz", "M1"), r_("C", "tani_x_hiz_ortalamada_PD", "M1"), r_("C", "updrs_x_hiz", "Siddet")
et, lg = r_("G", "etkilesim", "Siddet"), r_("G2", "wg_log", "Siddet")
import math
lgy = 100 * (math.exp(lg.tahmin) - 1)
st0 = r_("F", "stride", "M0")

tex = r"""% ek_tablolar_e17.py tarafından üretildi; elle düzenlemeyin.
\subsection*{S4. Sensitivity analyses added after review of the draft}
These analyses were specified in a time-stamped plan after the main results were known; the right-leg estimates and the diagnosis-by-speed interaction had already been computed in the first analysis. They are post hoc, $p$ values are not adjusted for multiplicity, and none replaces the primary analysis.

\paragraph{GaitPDB} Table~\ref{tab:e17a} repeats models M1 and the severity model with other outcomes, weights, subsets and covariates. The more affected body side is not recorded in the database, so no analysis by side of onset was possible. Left and right CV correlated moderately (Spearman $\rho=""" + f(d["sol_sag_spearman"]) + r"""$). The severity slope was positive in every row, and its confidence interval excluded zero in every single-support analysis but not for stride-time CV. The speed-adjusted group difference was positive in every row, but its confidence interval included zero for the right leg, for the first 60 intervals and in participants unaffected by the 0.10~s rule. The rule changed the CV of """ + f"{int(d['kural_PD_degisen'])} of {int(d['kural_PD_n'])} patients and {int(d['kural_Kontrol_degisen'])} of {int(d['kural_Kontrol_n'])}" + r""" controls (Fisher exact $p=""" + f(d["kural_fisher_degisen"]) + r"""$).

Per 10 points, the speed- and cohort-adjusted slope was """ + f"{f(mot.tahmin)} (95\\% CI {ci(mot)}; $p={p_(mot.p)}$)" + r""" for UPDRS motor and """ + f"{f(dis.tahmin)} ({ci(dis)}; $p={p_(dis.p)}$)" + r""" for the non-motor part of the total score (total minus motor). Item-level scores are not included in the database, so items on gait could not be removed from the total. The diagnosis-by-speed interaction was """ + f"{f(xh.tahmin)}" + r""" percentage points per m/s (""" + f"{ci(xh)}; $p={p_(xh.p)}$" + r"""), which suggests a larger group difference at slower speeds but is imprecise; at the mean speed the difference was """ + f"{f(xhp.tahmin)} ({ci(xhp)})" + r""". The UPDRS-by-speed interaction was """ + f"{f(uxh.tahmin)} ({ci(uxh)}; $p={p_(uxh.p)}$)" + r""".

\begin{table}[!htbp]
\centering
\caption{GaitPDB: post hoc sensitivity analyses of the speed- and cohort-adjusted estimates (CV in percentage points; 95\% CI; unadjusted $p$). Severity per 10 UPDRS points. $^{a}$Specified in the first plan for additional analyses.}
\label{tab:e17a}
\footnotesize\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lcccccc@{}}
\toprule
 & \multicolumn{3}{c}{PD $-$ control} & \multicolumn{3}{c}{Severity slope} \\
\cmidrule(lr){2-4}\cmidrule(l){5-7}
Analysis & $n$ & Estimate & $p$ & $n$ & Estimate & $p$ \\
\midrule
""" + g + r"""
\bottomrule
\end{tabular}
\end{table}

\paragraph{WearGait-PD} The severity association was examined further (Table~\ref{tab:e17b}). It was absent in the """ + f"{int(r_('G', 'yazilim_var', 'Siddet').n)}" + r""" patients for whom the walkway software reported speed and present in the """ + f"{int(r_('G', 'yazilim_yok', 'Siddet').n)}" + r""" for whom speed was computed from raw contacts (interaction $p=""" + p_(et.p) + r"""$); because the two speed measures agreed closely where both existed, this contrast is unlikely to come from how speed was measured. After this result was seen, the checks already used in GaitPDB were added. Removing the three patients with the largest Cook's distance, all without software speed (CV """ + f"{f(d['wg_etkili3_cv_min'], 1)} to {f(d['wg_etkili3_cv_max'], 1)}\\%" + r"""), reduced the slope to """ + f"{f(r_('G2', 'wg_etkili3_disi', 'Siddet').tahmin)}" + r""". On the log scale CV was """ + f"{f(lgy, 0)}\\% higher per 10 points ($p={p_(lg.p)}$)" + r""", and the unadjusted rank correlation was $\rho=""" + f"{f(d['wg_spearman'])}$ ($p={p_(d['wg_spearman_p'])}$)" + r""". The independent dataset therefore gives partial support only. Table~\ref{tab:akis} gives the number of participants in each analysis and Table~\ref{tab:kars} compares the two datasets.

\begin{table}[!htbp]
\centering
\caption{WearGait-PD: sensitivity of the speed- and site-adjusted severity slope (walkway CV, percentage points per 10 MDS-UPDRS III points; 95\% CI; unadjusted $p$).}
\label{tab:e17b}
\small
\begin{tabular}{@{}lccc@{}}
\toprule
Analysis & $n$ & Estimate & $p$ \\
\midrule
""" + w + r"""
\bottomrule
\end{tabular}
\end{table}

\begin{table}[!htbp]
\centering
\caption{WearGait-PD: participants in each analysis and reason for exclusion from the row above it in the hierarchy.}
\label{tab:akis}
\footnotesize
\begin{tabular}{@{}lcccl@{}}
\toprule
Analysis & All & PD & Control & Reason for exclusion \\
\midrule
""" + akis + r"""
\bottomrule
\end{tabular}

\smallskip
\raggedright\footnotesize
Of the """ + f"{len(mt)}" + r""" recordings with on-walkway turns, """ + f"{mt_top}" + r""" had fewer than 10 intervals in total, """ + f"{mt_alg}" + r""" had fewer than 10 after algorithm removal and """ + f"{mt_vid}" + r""" only after video removal. With the 50\% overlap rule for video turns, """ + f"{int((mt.CV_alg.notna() & mt.CV_vid50.notna()).sum())}" + r""" recordings remained.
\end{table}

\begin{table}[!htbp]
\centering
\caption{Comparison of the two datasets (mean $\pm$ SD unless stated). Motor score: UPDRS motor in GaitPDB, MDS-UPDRS part III in WearGait-PD; the two scales are not interchangeable. CV: force insole in GaitPDB, walkway in WearGait-PD.}
\label{tab:kars}
\footnotesize
\begin{tabular}{@{}lcccc@{}}
\toprule
 & \multicolumn{2}{c}{GaitPDB} & \multicolumn{2}{c}{WearGait-PD} \\
\cmidrule(lr){2-3}\cmidrule(l){4-5}
 & PD ($n=""" + f"{int(d['gp_PD_n'])}$) & Control ($n={int(d['gp_CO_n'])}$) & PD ($n={int(d['wg_PD_n'])}$) & Control ($n={int(d['wg_CO_n'])}$)" + r""" \\
\midrule
""" + kars + r"""
Task & \multicolumn{2}{c}{About 2 min, 25--35~m corridor} & \multicolumn{2}{c}{Four walkway passes} \\
\bottomrule
\end{tabular}
\end{table}
"""
open(os.path.join(O, "ek_e17.tex"), "w", encoding="utf-8", newline="\n").write(tex)

sag, iki, agr, e3 = r_("A", "sag", "M1"), r_("A", "iki_birlesik", "M1"), r_("B", "agirlik", "Siddet"), r_("G2", "wg_etkili3_disi", "Siddet")
ys, sts = r_("C", "yas_cinsiyet", "Siddet"), r_("F", "stride", "Siddet")
mak = {"wgSpeedRawN": int(y.Hiz.isna().sum()), "eSevRightDiff": f(sag.tahmin), "eSevRightDiffCI": ci(sag),
       "eSevBothDiff": f(iki.tahmin), "eSevBothSlope": f(r_("A", "iki_birlesik", "Siddet").tahmin), "eSevRightSlope": f(r_("A", "sag", "Siddet").tahmin),
       "eSevWeightDiff": f(r_("B", "agirlik", "M1").tahmin), "eSevWeightSlope": f(agr.tahmin),
       "eSevAgeSexSlope": f(ys.tahmin), "eSevAgeSexP": p_(ys.p),
       "eSevMotor": f(mot.tahmin), "eSevMotorCI": ci(mot),
       "eSevStrideSlope": f(sts.tahmin), "eSevStrideSlopeCI": ci(sts),
       "eSevWgInfl": f(e3.tahmin), "eSevWgInflCI": ci(e3),
       "eSevWgSoftN": int(r_("G", "yazilim_var", "Siddet").n), "eSevWgSoft": f(r_("G", "yazilim_var", "Siddet").tahmin),
       "eSevWgRawN": int(r_("G", "yazilim_yok", "Siddet").n), "eSevWgRaw": f(r_("G", "yazilim_yok", "Siddet").tahmin), "eSevWgIntP": p_(et.p)}
with open(os.path.join(O, "sonuclar_e17.tex"), "w", encoding="utf-8", newline="\n") as h:
    h.write("% ek_tablolar_e17.py tarafından üretildi; elle düzenlemeyin.\n")
    for k, v in mak.items():
        h.write(f"\\newcommand{{\\{k}}}{{{v}}}\n"); print(k, "=", v)
