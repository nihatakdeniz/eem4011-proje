"""E15 — GaitPDB rastgele pencere kontrolü (plan: E15_E16_DONUS_PLANI.md, commit df1bdb0).
Algoritmanın dönüş pencereleri ile aynı sayıda/genişlikte rastgele pencereler; tek/çift ICC(2,1) dağılımı."""
import pickle
import numpy as np
import pandas as pd
from ortak import cv
from e2b_donus_tespiti_v2 import donus_disi

R, B = 2000, 1000
rng = np.random.default_rng(4011)
ol = pickle.load(open("adim_olaylari.pkl", "rb"))
don = pickle.load(open("e2_donus_v2.pkl", "rb")).set_index("ID")
ids = pd.read_csv("kisi_cv_tum_e2.csv").ID.tolist()


def icc_v(Y):
    """ICC(2,1); Y [..., n, 2]."""
    n, k = Y.shape[-2:]
    gm = Y.mean(axis=(-2, -1), keepdims=True)
    rm = Y.mean(-1, keepdims=True)
    cm = Y.mean(-2, keepdims=True)
    msr = k * ((rm - gm) ** 2).sum(axis=(-2, -1)) / (n - 1)
    msc = n * ((cm - gm) ** 2).sum(axis=(-2, -1)) / (k - 1)
    mse = ((Y - rm - cm + gm) ** 2).sum(axis=(-2, -1)) / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n)


def tekcift(x):
    return [cv(x[0::2]), cv(x[1::2])]


def yari(x):
    h = len(x) // 2
    return [cv(x[:h]), cv(x[h:])]


def dayanikli_z(x, taban=0.02, p=15):
    s = pd.Series(x)
    med = s.rolling(p, center=True, min_periods=5).median()
    mad = (s - med).abs().rolling(p, center=True, min_periods=5).median() * 1.4826
    return np.abs(((s - med) / mad.clip(lower=taban)).to_numpy())


n = len(ids)
TC_tum, TC_alg, YR_tum, YR_alg, TC_kirp = (np.zeros((n, 2)) for _ in range(5))
TC_r, YR_r, TC_blok = np.zeros((R, n, 2)), np.zeros((R, n, 2)), np.zeros((R, n, 2))
sil_alg, sil_r, CV_r = np.zeros(n), np.zeros((R, n)), np.zeros((R, n))
ortusme_izni = 0
bilgi = []
for i, k in enumerate(ids):
    s = ol[k]["sol_tek_destek"]
    p = don.loc[k, "pencereler"]
    kalan = donus_disi(s, p)
    TC_tum[i], YR_tum[i] = tekcift(s[:, 1]), yari(s[:, 1])
    TC_alg[i], YR_alg[i] = tekcift(kalan[:, 1]), yari(kalan[:, 1])
    sil_alg[i] = len(s) - len(kalan)
    # S3 aykırı kırpma: aynı sayıda en büyük dayanıklı z
    z = dayanikli_z(s[:, 1])
    z = np.nan_to_num(z, nan=-1)
    tut = np.ones(len(s), bool)
    if sil_alg[i]:
        tut[np.argsort(-z)[:int(sil_alg[i])]] = False
    TC_kirp[i] = tekcift(s[tut, 1])
    # algoritma pencerelerinin sildiği aralık sayıları (S2)
    bas, son = s[:, 0], s[:, 0] + s[:, 1]
    blok = [int(((bas < b) & (son > a)).sum()) for a, b, _ in p]
    w = np.array([b - a for a, b, _ in p])
    T0, T1 = bas[0], son[-1]
    bilgi.append({"ID": k, "K": len(p), "genislik_top_s": w.sum(), "kayit_s": T1 - T0, "sil_alg": sil_alg[i]})
    for r in range(R):
        # rastgele pencereler, örtüşmesiz (en çok 1000 deneme)
        if len(p):
            for _ in range(1000):
                a0 = T0 + rng.random(len(w)) * np.maximum(T1 - T0 - w, 0)
                o = np.argsort(a0)
                if np.all(a0[o][1:] >= (a0 + w)[o][:-1]):
                    break
            else:
                ortusme_izni += 1
            pr = [(a, a + ww, 0) for a, ww in zip(a0, w)]
        else:
            pr = []
        kr = donus_disi(s, pr)
        TC_r[r, i], YR_r[r, i] = tekcift(kr[:, 1]), yari(kr[:, 1])
        sil_r[r, i] = len(s) - len(kr)
        CV_r[r, i] = cv(kr[:, 1])
        # S2: aralık sayısı eşleştirmeli ardışık bloklar, örtüşmesiz
        tb = np.ones(len(s), bool)
        if blok and sum(blok):
            L = np.array(blok)
            for _ in range(1000):
                b0 = rng.integers(0, np.maximum(len(s) - L, 0) + 1)
                o = np.argsort(b0)
                if np.all(b0[o][1:] >= (b0 + L)[o][:-1]):
                    break
            for bb, ll in zip(b0, L):
                tb[bb:bb + ll] = False
        TC_blok[r, i] = tekcift(s[tb, 1])

icc_tum, icc_alg, icc_kirp = icc_v(TC_tum), icc_v(TC_alg), icc_v(TC_kirp)
icc_r, icc_blok = icc_v(TC_r), icc_v(TC_blok)
yicc_tum, yicc_alg, yicc_r = icc_v(YR_tum), icc_v(YR_alg), icc_v(YR_r)


def konum(a, dag):
    return {"yuzdelik": 100 * np.mean(dag < a), "p_tek": (1 + np.sum(dag >= a)) / (len(dag) + 1),
            "med": np.median(dag), "q025": np.percentile(dag, 2.5), "q975": np.percentile(dag, 97.5)}


# Belirsizlik: katılımcı bootstrap'ı (tohum 4012)
rb = np.random.default_rng(4012)
d_icc, yuz = [], []
for _ in range(B):
    ix = rb.integers(0, n, n)
    a = icc_v(TC_alg[ix])
    dr = icc_v(TC_r[:, ix])
    d_icc.append(a - np.median(dr))
    yuz.append(100 * np.mean(dr < a))
d_icc, yuz = np.array(d_icc), np.array(yuz)

sat = []
for ad, a, dag, ek in [("Tek/çift — rastgele pencere (birincil)", icc_alg, icc_r, True),
                       ("İlk/ikinci yarı — rastgele pencere (S1)", yicc_alg, yicc_r, False),
                       ("Tek/çift — aralık sayısı eşleştirmeli blok (S2)", icc_alg, icc_blok, False)]:
    kk = konum(a, dag)
    sat.append({"Analiz": ad, "ICC algoritma": a, "Rastgele medyan": kk["med"], "Rastgele %2,5": kk["q025"],
                "Rastgele %97,5": kk["q975"], "Yüzdelik sıra": kk["yuzdelik"], "Tek yönlü p": kk["p_tek"],
                "ΔICC": a - kk["med"],
                "ΔICC %95 GA": f"{np.percentile(d_icc, 2.5):.3f} – {np.percentile(d_icc, 97.5):.3f}" if ek else "",
                "Yüzdelik %95 GA": f"{np.percentile(yuz, 2.5):.1f} – {np.percentile(yuz, 97.5):.1f}" if ek else ""})
t = pd.DataFrame(sat)
pd.set_option("display.width", 250, "display.max_columns", 20)
print(f"Kişi {n}, tekrar {R}, bootstrap {B}; örtüşmeye izin verilen çekim: {ortusme_izni}")
print(f"ICC tek/çift: silme yok {icc_tum:.3f} | algoritma {icc_alg:.3f} | aykırı kırpma (S3) {icc_kirp:.3f}")
print(f"ICC ilk/ikinci yarı: silme yok {yicc_tum:.3f} | algoritma {yicc_alg:.3f}")
print(t.round(4).to_string(index=False))
print(f"\nS4 silinen aralık (kişi başı): algoritma medyan {np.median(sil_alg):.1f} (ort {sil_alg.mean():.2f}); "
      f"rastgele medyan {np.median(sil_r):.1f} (ort {sil_r.mean():.2f})")
cv_tum = np.array([cv(ol[k]['sol_tek_destek'][:, 1]) for k in ids])
cv_alg = np.array([cv(donus_disi(ol[k]['sol_tek_destek'], don.loc[k, 'pencereler'])[:, 1]) for k in ids])
print(f"S4 medyan CV düşüşü (tüm − kalan, kişi başı): algoritma {np.median(cv_tum - cv_alg):.2f} puan; "
      f"rastgele {np.median(cv_tum[None, :] - CV_r):.2f} puan")
t.to_csv("tablo_e15_rastgele_pencere.csv", index=False)
pd.DataFrame({"tekrar": range(R), "icc_rastgele": icc_r, "icc_blok": icc_blok, "icc_yari_rastgele": yicc_r,
              "sil_ort": sil_r.mean(1)}).to_csv("e15_rastgele_icc.csv", index=False)
pd.DataFrame(bilgi).to_csv("e15_kisi_pencere.csv", index=False)
