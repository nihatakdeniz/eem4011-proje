"""E16 ek: Bland–Altman uyum sınırlarının güven aralıkları, orantılı yanlılık ve
farkın büyüklükle değişimi (heteroskedastisite). Hakem kontrol listesi (20 Aralık).
Girdi: e16_kisi_cv.csv (e16_video_cv.py çıktısı). Yeni veri işlemez.
"""
import numpy as np, pandas as pd
from scipy import stats

B, TOHUM = 2000, 4011
k = pd.read_csv("e16_kisi_cv.csv")
k = k[k.n_taban >= 10] if "n_taban" in k else k
sat = []
for gorev in ["SelfPace", "SelfPace_matTURN"]:
    for ref in ["CV_vid", "CV_vid50"]:
        d = k[(k.gorev == gorev)].dropna(subset=["CV_alg", ref])
        x, y = d.CV_alg.to_numpy(), d[ref].to_numpy()
        f, m = x - y, (x + y) / 2
        n, s, b = len(f), f.std(ddof=1), f.mean()
        alt, ust = b - 1.96 * s, b + 1.96 * s
        # Bland & Altman (1999) yaklaşık SE
        se = np.sqrt(s**2 / n + 1.96**2 * s**2 / (2 * (n - 1)))
        tq = stats.t.ppf(0.975, n - 1)
        rb = np.random.default_rng(TOHUM)
        bs = []
        for _ in range(B):
            ix = rb.integers(0, n, n)
            ff = f[ix]; ss = ff.std(ddof=1)
            bs.append((ff.mean() - 1.96 * ss, ff.mean() + 1.96 * ss))
        bs = np.array(bs)
        lr = stats.linregress(m, f)
        tq2 = stats.t.ppf(0.975, n - 2)
        rh, ph = stats.spearmanr(m, np.abs(f))
        sat.append({"Görev": gorev, "Referans": ref, "n": n, "Yanlılık": b, "SD fark": s,
                    "UyS alt": alt, "UyS alt GA BA99": f"{alt - tq*se:.2f} – {alt + tq*se:.2f}",
                    "UyS alt GA boot": f"{np.percentile(bs[:,0],2.5):.2f} – {np.percentile(bs[:,0],97.5):.2f}",
                    "UyS üst": ust, "UyS üst GA BA99": f"{ust - tq*se:.2f} – {ust + tq*se:.2f}",
                    "UyS üst GA boot": f"{np.percentile(bs[:,1],2.5):.2f} – {np.percentile(bs[:,1],97.5):.2f}",
                    "Orantılı eğim": lr.slope, "Eğim GA": f"{lr.slope - tq2*lr.stderr:.3f} – {lr.slope + tq2*lr.stderr:.3f}",
                    "Eğim p": lr.pvalue,
                    "UyS alt GA a": alt - tq*se, "UyS alt GA u": alt + tq*se, "UyS üst GA a": ust - tq*se, "UyS üst GA u": ust + tq*se,
                    "Eğim GA a": lr.slope - tq2*lr.stderr, "Eğim GA u": lr.slope + tq2*lr.stderr, "Spearman |fark|~ort": rh, "Spearman p": ph})
t = pd.DataFrame(sat)
t.to_csv("tablo_e16b_ek_uyum.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 30)
with open("e16b_cikti.txt", "w", encoding="utf-8", newline="\n") as fh:
    fh.write(t.round(4).T.to_string() + "\n")
print(t.round(4).T.to_string())

# Oran ölçeğinde uyum (|fark| büyüklükle arttığı için; Bland & Altman 1999, log dönüşümü)
oran = []
for gorev in ["SelfPace", "SelfPace_matTURN"]:
    d = k[(k.gorev == gorev)].dropna(subset=["CV_alg", "CV_vid"])
    lf = np.log(d.CV_alg.to_numpy()) - np.log(d.CV_vid.to_numpy())
    b, s = lf.mean(), lf.std(ddof=1)
    oran.append({"Görev": gorev, "n": len(lf), "Oran yanlılık": np.exp(b),
                 "Oran UyS alt": np.exp(b - 1.96 * s), "Oran UyS üst": np.exp(b + 1.96 * s),
                 "Spearman |logfark|~ort": stats.spearmanr((d.CV_alg + d.CV_vid) / 2, np.abs(lf))[0]})
o = pd.DataFrame(oran)
o.to_csv("tablo_e16b_oran.csv", index=False)
with open("e16b_cikti.txt", "a", encoding="utf-8", newline="\n") as fh:
    fh.write("\nOran ölçeği (CV_alg / CV_vid):\n" + o.round(4).to_string() + "\n")
print(o.round(4).to_string())

# CV karşılaştırmasından çıkan kayıtlar (SelfPace): neden ve dönüş ayıklama miktarı
d = pd.read_csv("e16_kisi_cv.csv").query("gorev == 'SelfPace'")  # filtresiz
az = d[d.CV_tum.isna()]                                  # toplamda <10 taban aralığı
alg_az = d[d.CV_tum.notna() & d.CV_alg.isna()]          # algoritma ayıklamasından sonra <10
vid_az = d[d.CV_tum.notna() & d.CV_alg.notna() & d.CV_vid.isna()]
kal = d[d.CV_alg.notna() & d.CV_vid.notna()]
cik = pd.DataFrame([{
    "Kayıt": len(d), "Kalan": len(kal), "Toplam <10": len(az), "Algoritma sonrası <10": len(alg_az), "Video sonrası <10": len(vid_az),
    "Çıkan: alg silinen medyan": alg_az.n_alg_sil.median(), "Çıkan: video silinen medyan": alg_az.n_vid_sil.median(),
    "Çıkan: alg silinen oran medyan %": 100 * (alg_az.n_alg_sil / alg_az.n_taban).median(),
    "Kalan: alg silinen oran medyan %": 100 * (kal.n_alg_sil / kal.n_taban).median()}])
cik.to_csv("tablo_e16b_cikan.csv", index=False)
with open("e16b_cikti.txt", "a", encoding="utf-8", newline="\n") as fh:
    fh.write("\nCV karşılaştırmasından çıkan kayıtlar (SelfPace):\n" + cik.round(2).T.to_string() + "\n")
print(cik.round(2).T.to_string())
