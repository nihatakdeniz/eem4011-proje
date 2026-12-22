"""E15 deterministik ICC'lerini (silme yok, algoritma, aykırı kırpma) tam duyarlıkla e15_ozet.csv'ye yazar.
e15_rastgele_pencere.py ile aynı tanımlar (rastgelelik yok)."""
import pickle
import numpy as np
import pandas as pd
src = open("e15_rastgele_pencere.py", encoding="utf-8").read()
ns = {}
exec(src.split("n = len(ids)")[0].replace("R, B = 2000, 1000", "R, B = 0, 0"), ns)
ol, don, ids, icc_v, tekcift, dayanikli_z, cv = (ns[k] for k in ["ol", "don", "ids", "icc_v", "tekcift", "dayanikli_z", "cv"])
from e2b_donus_tespiti_v2 import donus_disi
T, A_, K = [], [], []
for k in ids:
    s = ol[k]["sol_tek_destek"]
    kal = donus_disi(s, don.loc[k, "pencereler"])
    T.append(tekcift(s[:, 1])); A_.append(tekcift(kal[:, 1]))
    z = np.nan_to_num(dayanikli_z(s[:, 1]), nan=-1)
    tut = np.ones(len(s), bool)
    m = len(s) - len(kal)
    if m:
        tut[np.argsort(-z)[:m]] = False
    K.append(tekcift(s[tut, 1]))
o = pd.DataFrame([{"icc_yok": icc_v(np.array(T)), "icc_alg": icc_v(np.array(A_)), "icc_kirp": icc_v(np.array(K))}])
print(o.to_string(index=False, float_format="%.6f"))
o.to_csv("e15_ozet.csv", index=False)
