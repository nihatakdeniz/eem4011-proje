"""Sayı denetimi — adım 3: envanterdeki her sayıyı beklenen analizle eşleştirir.
Girdi: sayi_envanteri.csv (envanter.py), yeniden_hesaplanan.csv (yeniden_hesapla.py).
Her satır için beklenen anahtar ELLE yazılmıştır (sayı değerine bakarak otomatik eşleştirme yapılmaz),
böylece bir sayının doğru analizden ve doğru örneklemden gelip gelmediği de sınanır.
Kodlar:  anahtar       → yeniden hesaplanan değerle karşılaştır (mutlak değer; aralıklardaki '-' yok sayılır)
         <anahtar      → metin '<x' biçiminde; değer x'ten küçük olmalı
         S:açıklama    → yöntem sabiti (koddaki değerle ayrıca sabitler tablosunda sınanır)
         L:kaynak      → literatür / veri seti tanımı / tarama (bu çalışmanın analizinden gelmez)
         B             → sonuç olmayan sayı (denklem no, GA düzeyi, adres, sürüm, 'her 10 puan' gibi birim)
"""
import re
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent
env = pd.read_csv(D / "sayi_envanteri.csv", encoding="utf-8-sig")
yh = pd.read_csv(D / "yeniden_hesaplanan.csv").set_index("anahtar")

S = "S"
B = "B"
EK = "ek_e12_e13.tex:ek_e12_e13.tex:"
HARITA = {
    # ---------------- main.tex
    "main.tex:30": [B], "main.tex:36": [B],
    "main.tex:45": ["N", "nPD", "nCO"],
    "main.tex:47": ["M0_ana", "M1_ana", B, "M1_ana_alt", "M1_ana_ust", "M1_ana_p", B, "sid_ana", B,
                    "sid_ana_alt", "sid_ana_ust", "sid_ana_p", "dis_n", S, S, "dis_yas", "ic_yas", "dis_updrs", "dis_updrs_p"],
    "main.tex:66": [S, S, "L:Lopes 2025 (n=15)", "L:Lopes 2025 (r=-0,94)", "L:sistematik tarama (09_Gap_Dogrulama)", "L:Lord 2011 (n=50)"], "main.tex:80": ["L:Lord 2011 (n=50)"],
    "main.tex:73": [B], "main.tex:77": ["L:tablo", "L:tablo"], "main.tex:78": ["L:tablo"] * 3, "main.tex:79": ["L:Patoz 2023", "L:Patoz 2023", S, S],
    "main.tex:81": ["L:Lopes 2025"], "main.tex:82": ["L:tablo", "L:tablo"], "main.tex:84": ["nPD", "nCO"],
    "main.tex:96": [B, B, B, S, S, S, "N", "nPD", "yas_PD_ort", "yas_PD_sd", "kadin_PD", "n_PD_Ga", "n_PD_Ju", "n_PD_Si", "nCO",
                    "yas_CO_ort", "yas_CO_sd", "kadin_CO", "n_CO_Ga", "n_CO_Ju", "n_CO_Si", "nUPDRS"],
    "main.tex:99": [S] * 5, "main.tex:101": [B], "main.tex:106": [S] * 2, "main.tex:111": [B], "main.tex:117": [S, S],
    "main.tex:119": [B] * 2, "main.tex:120": [B] * 3, "main.tex:122": [B], "main.tex:124": [B] * 4, "main.tex:127": [B] * 2,
    "main.tex:130": [S, B, B, S, S, S, S, S, S],
    "main.tex:138": ["hy_min", "hy_max"],
    "main.tex:147": ["nPD", "nCO"],
    "main.tex:149": ["yas_PD_ort", "yas_PD_sd", "yas_CO_ort", "yas_CO_sd", "yas_p"],
    "main.tex:150": ["boy_PD_ort", "boy_PD_sd", "boy_CO_ort", "boy_CO_sd", "boy_p"],
    "main.tex:151": ["kilo_PD_ort", "kilo_PD_sd", "kilo_CO_ort", "kilo_CO_sd", "kilo_p"],
    "main.tex:152": ["hiz_PD_ort", "hiz_PD_sd", "hiz_CO_ort", "hiz_CO_sd", "<hiz_p"],
    "main.tex:153": ["kadin_PD", "kadin_PD_yuzde", "kadin_CO", "kadin_CO_yuzde"],
    "main.tex:154": ["n_PD_Ga", "n_PD_Ju", "n_PD_Si", "n_CO_Ga", "n_CO_Ju", "n_CO_Si"],
    "main.tex:155": ["updrs_n", "updrs_ort", "updrs_sd"],
    "main.tex:156": ["updrsm_n", "updrsm_ort", "updrsm_sd"],
    "main.tex:157": ["hy_ort", "hy_sd"],
    "main.tex:158": ["aralik_PD_ort", "aralik_PD_sd", "aralik_CO_ort", "aralik_CO_sd", "aralik_p"],
    "main.tex:159": ["CVana_PD_ort", "CVana_CO_ort"],
    "main.tex:160": ["CVcop_PD_ort", "CVcop_CO_ort"],
    "main.tex:166": ["boy_eksik_PD", "kilo_eksik_PD", "kilo_eksik_CO"],
    "main.tex:170": ["donus_spearman", "donus_pm1", "donus_oran", "donus_atilan", B, "icc_ana", B, "icc_ana_alt", "icc_ana_ust",
                     "icc_cop", "icc_cop_alt", "icc_cop_ust", "e15_r_med", B, B, "e15_r_lo", "e15_r_hi", "e15_r_p", "e15_kirp"],
    "main.tex:173": ["es_nPD", "es_nCO", "es_hiz_PD", "es_hiz_CO", "es_hiz_p", "es_ana", "es_ana_p", "es_ana_d", "es_cop", "es_cop_p",
                     "es_cop_d", "patoz_fark", "L:Patoz 2023 (p<0,001)"],
    "main.tex:176": ["N", "M0_ana", B, "M0_ana_alt", "M0_ana_ust", "M1_ana", "M1_ana_alt", "M1_ana_ust", "M1_ana_p",
                     "M0_cop", "M0_cop_alt", "M0_cop_ust", "M1_cop", "M1_cop_alt", "M1_cop_ust", "M1_cop_p", "oran_ana", "oran_cop",
                     "spline_ana", "spline_cop", "log_ana", "log_cop", "M1_ana_yas", "dl_M1", B, "dl_M1_alt", "dl_M1_ust", B, "dl_M1_I2",
                     "e17_bir_M1", "e17_agr_M1", "e17_sag_M1", "e17_sag_M1_alt", "e17_sag_M1_ust", B],
    "main.tex:186": [B, B], "main.tex:200": [S, S], "main.tex:246": [B, "sid_ana", "CVana_PD_sd", "L:Lopes 2025 (n=15)"],
    "main.tex:180": [B, "N"],
    "main.tex:189": ["M0_ana", "M0_ana_alt", "M0_ana_ust", "<M0_ana_p", "M0_cop", "M0_cop_alt", "M0_cop_ust", "<M0_cop_p"],
    "main.tex:190": ["M1_ana", "M1_ana_alt", "M1_ana_ust", "M1_ana_p", "M1_cop", "M1_cop_alt", "M1_cop_ust", "M1_cop_p"],
    "main.tex:191": ["ow_ana", "ow_ana_alt", "ow_ana_ust", "ow_ana_p", "ow_cop", "ow_cop_alt", "ow_cop_ust", "ow_cop_p"],
    "main.tex:193": ["dolayli_ana", "dolayli_ana_alt", "dolayli_ana_ust", "dolayli_cop", "dolayli_cop_alt", "dolayli_cop_ust"],
    "main.tex:194": ["oran_ana", "oran_cop"],
    "main.tex:192": ["es_nPD", "es_nCO", "es_ana", "es_ana_p", "es_cop", "es_cop_p"],
    "main.tex:204": [S, S, "dis_n", "nPD", "dis_yavas", "dis_hizli", "dis_yas", "ic_yas", "<dis_yas_p", "dis_updrs", B, "dis_updrs_alt",
                     "dis_updrs_ust", "dis_updrs_p", "dis_updrs_ham", "dis_updrs_ham_p", "dis_ana", "dis_ana_p", "dis_cop", "dis_cop_p",
                     "dis_hy_p", "etk_min", "etk_max"],
    "main.tex:209": [S, S],
    "main.tex:214": [B, "sid_ana", B, "sid_ana_alt", "sid_ana_ust", "sid_ana_p", "sid_boot_alt", "sid_boot_ust", "sid_ana_n", "sid_hizsiz",
                     "sid_yas", "sid_yas_p", "e17_yc_sid", "e17_yc_sid_p", "sid_spline", "sid_spline_p", "sid_log", B, "sid_log_p", "sid_etkili", "sid_etkili_p",
                     "sid_spearman", "sid_spearman_p", B, "dl_sid_I2", "dl_sid", B, "dl_sid_alt", "dl_sid_ust", "sid_cop", "sid_cop_alt",
                     "sid_cop_ust", "sid_cop_p", "e17_mot", "e17_mot_alt", "e17_mot_ust", "holm_motor", B, "holm_hy",
                     "e17_bir_sid", "e17_sag_sid", "e17_agr_sid", "e17_don_sid", "e17_don_sid_alt", "e17_don_sid_ust", B, S, "mde"],
    "main.tex:219": [B],
    "main.tex:224": ["esik_m1_min", "esik_m1_max", "esik_sid_min", "esik_sid_max", S, S, S],
    "main.tex:229": [B, B, S],
    "main.tex:234": ["e12_M1_sig", B, "e12_sid_sig", B, "wg_nPD", "wg_nCO", S, "e13a_Y0_20N_sapma", "e13a_Y0_20N_omh",
                     "e13b_SelfPace_duy", "e13b_SelfPace_ozg", "e13b_SelfPace_kappa",
                     "e13b_SelfPace_bulunan", "e13b_SelfPace_video", "e16_sp_kacan", "e16_sp_fazla",
                     "e16_sp_alg_bias", "e16_sp_alg_bias_lo", "e16_sp_alg_bias_hi", "e16_sp_alg_loa_lo", "e16_sp_alg_loa_hi",
                     "e16_sp_alg_icc", "e16_sp_alg_icc_lo", "e16_sp_alg_icc_hi", "wg_insole_cv", "wg_yol_cv", "wg_hiz_n", "wg_hamhiz_n", "wg_hiz_r", "t_sid", B, B,
                     "t_sid_alt", "t_sid_ust", "t_sid_p", "t_sid_n", "e17_w_e3", "e17_w_e3_alt", "e17_w_e3_ust", "e17_w_yv", "e17_w_yv_n", "e17_w_yy", "e17_w_yy_n",
                     "e17_w_etk_p", B, "t_M1", "t_M1_alt", "t_M1_ust", "wg_sec_n", S, S,
                     "wg_sec", "wg_sec_p"],
    "main.tex:238": ["L:Lopes 2025 (n=15)"],
    "main.tex:249": [S, "e13a_Y1_egim_sapma", "e13a_Y2_taban_sapma"],
    "main.tex:252": [S, S, "wg_yol_n_med", B, "kuralsiz_M1", "kuralsiz_M1_p", "kuralsiz_sid", "kuralsiz_sid_p"],
    "main.tex:261": ["N"], "main.tex:280": [B],
    # ---------------- ek_e12_e13.tex
    EK + "6": [S] * 4, EK + "10": [B] * 3,
    EK + "17": [S, "e12_Y0_20N_ort", "e12_Y0_20N_M1", "e12_Y0_20N_M1_alt", "e12_Y0_20N_M1_ust", "e12_Y0_20N_sid", "e12_Y0_20N_sid_alt",
                "e12_Y0_20N_sid_ust", "e12_Y0_20N_icc"],
    EK + "26": ["wg_nPD", "wg_nCO", S, S, "wg_hiz_n", S, "wg_hiz_n", "wg_hiz_r", "wg_hiz_fark"],
    EK + "47": [S, S, "e13b_kappa_min", "e13b_kappa_max"],
    EK + "62": ["wg_insole_cv", "wg_yol_cv", "wg_yol_n_med", B],
    EK + "67": [B],
}
for i, y in zip([18, 19], ["Y1_egim", "Y2_taban"]):
    HARITA[EK + str(i)] = [f"e12_{y}_{k}" for k in ["ort", "M1", "M1_alt", "M1_ust", "sid", "sid_alt", "sid_ust", "icc"]]
HARITA[EK + "20"] = [S] + [f"e12_Y3_tepe10_{k}" for k in ["ort", "M1", "M1_alt", "M1_ust", "sid", "sid_alt", "sid_ust", "icc"]]
for i, y in zip([37, 38, 39, 40], ["Y0_20N", "Y1_egim", "Y2_taban", "Y3_tepe10"]):
    HARITA[EK + str(i)] = ([S] if i in (37, 40) else []) + [f"e13a_{y}_{k}" for k in ["n", "sapma", "sd", "omh", "ba_alt", "ba_ust", "ici"]]
for i, g in zip([54, 55], ["SelfPace", "SelfPace_matTURN"]):
    HARITA[EK + str(i)] = [f"e13b_{g}_{k}" for k in ["kayit", "duy", "ozg", "pkd", "kappa", "bulunan", "video"]]
for i, m in zip(range(69, 84), ["c_ana_M0", "c_ana_M1", "c_ana_sid", "c_vid_M1", "c_vid_sid", "y_M0", "y_M0_hizli", "y_M1", "y_sid0",
                                "y_sid0_hizli", "y_sid1", "t_M1", "t_sid", "t_sid_yas", "t_ana_sid"]):
    HARITA[EK + str(i)] = [f"{m}_n", m, f"{m}_alt", f"{m}_ust", f"{m}_p"]

HARITA.update({EK + "89": [B, S, S, B, B, B, B, B, B, S, "e15_r_p", S, S, S],
               EK + "91": [B, B, S, S, B, S, S, "e16_sp_alg_icc", "e16b_sp_vid_loa_gen", "e16b_sp_vid_egim", B, "e16b_sp_vid_egim_lo",
                           "e16b_sp_vid_egim_hi", "e16b_sp_vid_egim_p", "e16b_sp_vid_rho", "<e16b_sp_vid_rho_p", "e16b_sp_log_rho",
                           "e16b_sp_oran_lo", "e16b_sp_oran_hi", B],
               EK + "93": ["e16_sp_bolum", "e16_sp_kayit", "e16_sp_kacan_n", "e16_sp_kacan", "e16_sp_pencere", "e16_sp_fazla_n",
                           "e16_sp_fazla", "e16_sp_alg_n", S,
                           "e16_sp_kayit", "e16_sp_cik_top", S, "e16_sp_cik_alg", S, "e16_sp_cik_vid", "e16_sp_cik_alg",
                           "e16_sp_cik_alg_med", "e16_sp_cik_alg_oran", "e16_sp_cik_vid_med", "e16_sp_kal_alg_oran"],
               EK + "97": [B, "N", "e15_delta", B, "e15_delta_lo", "e15_delta_hi"],
               EK + "102": [B, B], EK + "104": ["e15_yok"], EK + "105": ["e15_alg"], EK + "109": ["e15_kirp"], EK + "116": [B, B, S], EK + "121": [B, B],
               EK + "106": ["e15_r_med", "e15_r_lo", "e15_r_hi", "e15_r_yuz", "e15_r_p"],
               EK + "107": ["e15_yari_alg", "e15_y_med", "e15_y_lo", "e15_y_hi", "e15_y_yuz", "e15_y_p"],
               EK + "108": ["e15_b_med", "e15_b_lo", "e15_b_hi", "e15_b_yuz", "e15_b_p"],
               EK + "139": [B, B], EK + "144": [B, B, B]})
for g, bas in [("sp", 123), ("mt", 128)]:
    for i, ad in enumerate(["alg", "yok", "bir", "kes"]):
        HARITA[EK + str(bas + i)] = [f"e16_{g}_{ad}_{k}" for k in ["n", "icc", "icc_lo", "icc_hi", "bias", "bias_lo", "bias_hi", "loa_lo", "loa_hi", "mad"]]
    HARITA[EK + str(bas + 4)] = [f"e16_{g}_alg_n", f"e16_{g}_r_icc", f"e16_{g}_r_icc_lo", f"e16_{g}_r_icc_hi", f"e16_{g}_r_mad"]
for satir, g, rr in [(146, "sp", "vid"), (147, "sp", "vid50"), (148, "mt", "vid"), (149, "mt", "vid50")]:
    HARITA[EK + str(satir)] = ([B] if rr == "vid50" else []) + [f"e16b_{g}_{rr}_{k}" for k in
        ["n", "loa_lo", "loa_lo_lo", "loa_lo_hi", "loa_hi", "loa_hi_lo", "loa_hi_hi", "egim", "egim_lo", "egim_hi", "rho"]] + \
        ([f"e16b_{g}_oran_lo", f"e16b_{g}_oran_hi"] if rr == "vid" else [])

# ---------------- ek_e17.tex
E7 = "ek_e17.tex:ek_e17.tex:"


def gs(ad, bas=()):
    return list(bas) + [f"e17_{ad}_{m}{k}" for m in ["M1", "sid"] for k in ["_n", "", "_alt", "_ust", "_p"]]


def ws(ad, bas=()):
    return list(bas) + [f"e17_w_{ad}{k}" for k in ["_n", "", "_alt", "_ust", "_p"]]


HARITA.update({E7 + "5": ["e17_solsag", S, S, "e17_kural_PD", "nPD", "e17_kural_CO", "nCO", "e17_kural_p"],
               E7 + "7": [B, "e17_mot", B, "e17_mot_alt", "e17_mot_ust", "e17_mot_p", "e17_mdis", "e17_mdis_alt", "e17_mdis_ust", "e17_mdis_p",
                          "e17_txh", "e17_txh_alt", "e17_txh_ust", "e17_txh_p", "e17_txh_ort", "e17_txh_ort_alt", "e17_txh_ort_ust",
                          "e17_uxh", "e17_uxh_alt", "e17_uxh_ust", "e17_uxh_p"],
               E7 + "11": [B, B], E7 + "17": [B, B], E7 + "39": [B, B], E7 + "94": [B, B],
               E7 + "35": ["e17_w_yv_n", "e17_w_yy_n", "e17_w_etk_p", "e17_w_e3min", "e17_w_e3max", "e17_w_e3", "e17_w_log", B, "e17_w_log_p",
                           "e17_w_rho", "e17_w_rho_p"],
               E7 + "83": ["e17_ak9_t", "e17_mt_top", S, "e17_mt_alg", S, "e17_mt_vid", S, "e17_mt_50"],
               E7 + "95": ["nPD", "nCO", "wg_nPD", "wg_nCO"],
               E7 + "97": ["yas_PD_ort", "yas_PD_sd", "yas_CO_ort", "yas_CO_sd", "e17_kw_p_yas", "e17_kw_p_yas_sd", "e17_kw_k_yas", "e17_kw_k_yas_sd"],
               E7 + "98": ["kadin_PD", "kadin_PD_yuzde", "kadin_CO", "kadin_CO_yuzde", "e17_kw_p_kad", "e17_kw_p_kady", "e17_kw_k_kad", "e17_kw_k_kady"],
               E7 + "99": ["hiz_PD_ort", "hiz_PD_sd", "hiz_CO_ort", "hiz_CO_sd", "e17_kw_p_hiz", "e17_kw_p_hiz_sd", "e17_kw_k_hiz", "e17_kw_k_hiz_sd"],
               E7 + "100": ["updrsm_ort", "updrsm_sd", "e17_kw_p_mot", "e17_kw_p_mot_sd"],
               E7 + "101": ["hy_ort", "hy_sd", "e17_kw_p_hy", "e17_kw_p_hy_sd"],
               E7 + "102": ["CVana_PD_ort", "CVana_PD_sd", "CVana_CO_ort", "CVana_CO_sd", "e17_kw_p_cv", "e17_kw_p_cv_sd", "e17_kw_k_cv", "e17_kw_k_cv_sd"],
               E7 + "103": ["e17_kg_p_nm", "e17_kg_k_nm", "e17_kw_p_nm", "e17_kw_k_nm"], E7 + "104": ["L:veri seti tanımı", S, S]})
for i, a in enumerate(["ana", "sag", "bir", "ort", "agr", "nes", "n75", "ilk", "yc", "kur", "don"]):
    HARITA[E7 + str(20 + i)] = gs(a, [S] if a in ("n75", "ilk", "kur") else [])
for i, a in enumerate(["ana", "agr", "n10", "spl", "e3", "yv", "yy", "yye3"]):
    HARITA[E7 + str(46 + i)] = ws(a, [S] if a == "n10" else [])
for i in range(11):
    HARITA[E7 + str(67 + i)] = [f"e17_ak{i}_{k}" for k in "tpk"] + ([S] if i in (5, 8, 10) else [])

# ---------------- 22 Aralık ikinci tur: Tablo 1'e satır eklendi (main.tex 80'den sonrası +1) ve E18
HARITA = {(f"main.tex:{int(k.split(':')[1]) + 1}" if k.startswith("main.tex:") and int(k.split(":")[1]) >= 80 else k): v for k, v in HARITA.items()}


def duz(yer, eski, yeni):
    """HARITA[yer] içinde ardışık 'eski' anahtarlarını 'yeni' ile değiştirir (tam bir kez bulunmalı)."""
    L, e = HARITA[yer], list(eski)
    ix = [i for i in range(len(L) - len(e) + 1) if L[i:i + len(e)] == e]
    assert len(ix) == 1, (yer, eski, ix)
    HARITA[yer] = L[:ix[0]] + list(yeni) + L[ix[0] + len(e):]


HARITA["main.tex:66"] = [S, S, "L:Lopes 2025 (n=15)", "L:Lopes 2025 (r=-0,94)", "L:sistematik tarama (09_Gap_Dogrulama)", "L:Peterson 2020 (29/67)", "L:Peterson 2020 (29/67)"]
HARITA["main.tex:80"] = ["L:Peterson 2020 Tablo 1"] * 5
duz("main.tex:97", [B, B, B, S, S, S, "N"], [B, B, B, S, "sure_med", "sure_min", "sure_max", S, S, "N"])
duz("main.tex:174", ["patoz_fark", "L:Patoz 2023 (p<0,001)"], ["patoz_fark", "L:Patoz 2023 (p<0,001)", "L:Patoz 2023 (39 kontrol)"])
duz("main.tex:177", ["e17_agr_M1", "e17_sag_M1", "e17_sag_M1_alt", "e17_sag_M1_ust", B], ["e17_sag_M1", "e17_sag_M1_alt", "e17_sag_M1_ust", S, S, B, "e17_txh_p"])
duz("main.tex:205", ["dis_ana", "dis_ana_p"], ["dis_ana", "dis_ana_p", "e18_dis_k", "e18_dis_k_p"])
duz("main.tex:215", ["sid_cop_p", "e17_mot", "e17_mot_alt", "e17_mot_ust", "holm_motor", B, "holm_hy"],
    ["sid_cop_p", "e18_holm_cop", "e17_mot", "e17_mot_alt", "e17_mot_ust", "e18_holm_mot", B, "e18_hy", "e18_hy_alt", "e18_hy_ust", "e18_holm_hy"])
HARITA["main.tex:225"] = HARITA["main.tex:225"] + [S]
duz("main.tex:235", ["e12_M1_sig", B, "e12_sid_sig", B, "wg_nPD", "wg_nCO", S, "e13a_Y0_20N_sapma", "e13a_Y0_20N_omh"],
    ["e12_M1_sig", "e12_sid_sig", "e12_Y3_tepe10_icc", "e12_Y2_taban_icc", "wg_nPD", "wg_nCO", S, "e13a_Y0_20N_sapma", "e13a_Y0_20N_ici", "e13a_Y3_tepe10_ici", S])
duz("main.tex:235", ["e16_sp_kacan", "e16_sp_fazla"], [])
duz("main.tex:235", ["wg_insole_cv", "wg_yol_cv", "wg_hiz_n"], ["wg_insole_cv", "wg_yol_cv", "wg_hiz_n"])
duz("main.tex:235", ["wg_sec_n", S, S], [S, S, "wg_sec_n", "wg_sec_puanli"])
HARITA["main.tex:244"] = ["L:Peterson 2020 (38/38)"] * 2
HARITA[EK + "26"] = ["wg_nPD", "wg_nCO", S, S, S, S, S, S, S, "wg_hiz_n", S, "wg_hiz_n", "wg_hiz_r", "wg_hiz_fark"]
HARITA["main.tex:247"] = [B, "sid_ana", "CVana_PD_sd", "L:Sidoroff 2021 (12 PD)", "L:Lopes 2025 (n=15)"]
HARITA[EK + "54"] = HARITA[EK + "54"] + ["e13b_SelfPace_rho"]
HARITA[EK + "55"] = HARITA[EK + "55"] + ["e13b_SelfPace_matTURN_rho"]
E8 = "ek_e18.tex:ek_e18.tex:"
uc = lambda k: [k, k + "_alt", k + "_ust", k + "_p"]
HARITA.update({E8 + "3": [S], E8 + "5": [S] + uc("e18_mad_M1") + uc("e18_mad_sid") + ["e18_v1_bul", "e18_v1_bek", "e18_ham1", "e18_asagi1"],
               E8 + "7": [S] * 7, E8 + "11": [S, B, B], E8 + "17": [B, B],
               E8 + "39": ["e18_wsp_yok", "e18_wmt_yok", "e18_wsp_vmin", "e18_wsp_vmax", "e18_wmt_vmin", "e18_wmt_vmax"], E8 + "48": [B, B],
               E8 + "56": uc("e18_dis_k") + uc("e18_dis_ky") + uc("e18_dis_kh") + ["e18_u_dis", "dis_n", "e18_u_ic", "es_nPD"],
               E8 + "58": [S, "e18_p1", "e18_k1", S, "e18_p08"] + uc("e18_h0.8") + [S] + uc("e18_h1.2") + [S],
               E8 + "60": ["e18_holm_mot", "e18_holm_cop", "e18_holm_hy"], E8 + "62": ["e18_loo_min", "e18_loo_max", "e18_loo_n", "e18_loo_N"] + uc("e18_iki")})
for i, ad in enumerate(["10N", "15N", "20N", "30N", "40N", "50N", "75N", "100N", "%2.5VA", "%5VA", "%10VA", None, "Y1_egim", "Y2_taban", "Y3_tepe10"]):
    if ad:
        HARITA[E8 + str(20 + i)] = ([] if ad in ("Y1_egim", "Y2_taban") else [S]) + [f"e18_{ad}_{m}{k}" for m in ["M1", "sid"] for k in ["_n", "", "_alt", "_ust", "_p"]]
        HARITA[E8 + str(20 + i)] = [("<" + a if a.endswith("_p") and float(yh.loc[a, "deger"]) < 0.001 else a) for a in HARITA[E8 + str(20 + i)]]
for i, g in enumerate(["sp", "mt"]):
    HARITA[E8 + str(50 + i)] = [f"e18_w{g}_{k}" for k in ["kayit", "duy", "ozg", "kappa", "bul", "vid", "rho", "n", "icc", "icc_lo", "icc_hi", "bias", "bias_lo", "bias_hi", "loa_lo", "loa_hi"]]

# supplement.tex: yalnız yöntem sabitleri ve biçim sayıları (sonuç yok); satır bazında sınıf
EK_SINIF = {29: B, 41: S, 58: B, 62: S, 63: S, 64: S, 65: S, 66: S, 67: S, 68: S, 69: S, 70: S, 71: S, 72: S, 73: S, 74: S, 75: S,
            76: "L:yazılım sürümü", 77: "L:donanım", 78: "L:defter çalışma süresi (12_Defter)", 85: B, 86: S, 87: S, 88: S, 89: B, 90: B,
            91: B, 92: B, 103: B, 104: S, 105: S, 108: S, 112: B, 113: B, 114: S, 115: S, 124: B}


def ondalik(s):
    s = s.split(",")[0]
    return len(s.split(".")[1]) if "." in s else 0


def karsilastir(metin, anahtar):
    if anahtar == B:
        return "", "sonuç değil", ""
    if anahtar.startswith("L:"):
        return "", "literatür/tanım", anahtar[2:]
    if anahtar == S:
        return "", "yöntem sabiti", "sabitler tablosunda koddan sınanır"
    kucuk = anahtar.startswith("<")
    k = anahtar.lstrip("<")
    if k not in yh.index:
        return "", "ANAHTAR YOK", k
    d = float(yh.loc[k, "deger"])
    x = abs(float(metin.replace(",", ".")))
    if kucuk:
        return f"{d:.3g}", "EŞLEŞTİ" if d < x else "UYUŞMUYOR", f"metin <{x}"
    n = ondalik(metin)
    r = round(abs(d), n)
    if np.isclose(r, x, atol=10 ** -(n + 6)):
        return f"{d:.5g}", "EŞLEŞTİ", ""
    # yuvarlama sınırı: tam yarımda farklı yuvarlanmış olabilir
    if abs(abs(d) - x) <= 0.5 * 10 ** -n + 1e-9:
        return f"{d:.5g}", "EŞLEŞTİ (yuvarlama sınırı)", f"tam değer {d:.6f}"
    return f"{d:.5g}", "UYUŞMUYOR", f"fark {abs(d) - x:+.4g}"


sat = []
for yer, g in env.groupby("yer", sort=False):
    if yer.startswith("supplement.tex:"):
        sinif = EK_SINIF.get(int(yer.split(":")[1]))
        anahtarlar = [sinif or "?"] * len(g)
    else:
        anahtarlar = HARITA.get(yer)
    if anahtarlar is None or len(anahtarlar) != len(g):
        for _, r in g.iterrows():
            sat.append({**r.to_dict(), "anahtar": "", "yeniden": "", "durum": "EŞLEME YOK" if anahtarlar is None else
                        f"EŞLEME SAYISI HATALI ({len(anahtarlar)}≠{len(g)})", "not": ""})
        continue
    for (_, r), a in zip(g.iterrows(), anahtarlar):
        y, durum, nt = karsilastir(str(r.sayi), a)
        k = a.lstrip("<")
        sat.append({**r.to_dict(), "anahtar": a, "analiz": yh.loc[k, "analiz"] if k in yh.index else "",
                    "kod": yh.loc[k, "kod"] if k in yh.index else "", "cikti": yh.loc[k, "cikti"] if k in yh.index else "",
                    "yeniden": y, "durum": durum, "not": nt})
out = pd.DataFrame(sat)

# ---------------- ek kontroller: sözle yazılan sayılar
ek = [("main.tex:224", "every threshold (M1 GA sıfırı dışladı)", "esik_m1_sig", 11),
      ("main.tex:224/252", "five of eleven thresholds (şiddet GA)", "esik_sid_sig", 5),
      ("main.tex:224", "eleven thresholds", "esik_sayi", 11),
      ("main.tex:225 / ek_e18:7", "ten of eleven (sıfırlamasız M1)", "e18_esik_M1_say", 10),
      ("main.tex:225 / ek_e18:7", "five of eleven (sıfırlamasız şiddet)", "e18_esik_sid_say", 5),
      ("ek_e18:7", "two of four rules (M1)", "e18_yon_M1_say", 2), ("ek_e18:7", "one of four rules (şiddet)", "e18_yon_sid_say", 1),
      ("main.tex:47/214/234", "three most influential", None, 3)]
for yer, ac, k, beklenen in ek:
    if k is None:
        continue
    d = float(yh.loc[k, "deger"])
    out = out.astype(object)
    out.loc[len(out)] = {"belge": "main", "yer": yer, "bolum": "söz", "sayi": beklenen, "baglam": ac, "anahtar": k,
                         "analiz": yh.loc[k, "analiz"], "kod": yh.loc[k, "kod"], "cikti": yh.loc[k, "cikti"], "yeniden": d,
                         "durum": "EŞLEŞTİ" if d == beklenen else "UYUŞMUYOR", "not": "sözle yazılmış"}

# ---------------- yöntem sabitleri: makaledeki değer ↔ koddaki değer
A = D.parents[1] / "10_Analiz_Genisletilmis"
kod = {f: (A / f).read_text(encoding="utf-8") for f in ["ortak.py", "e2b_donus_tespiti_v2.py", "e11_esik_duyarliligi.py",
                                                         "e12_olay_yontemleri.py", "e3_e9_saglamlik.py", "e13_analiz.py"]}
cikti_e2b = (A / "e2b_cikti_son.txt").read_text(encoding="utf-8")
SABIT = [("Örnekleme 100 Hz", "ortak.py", r"FS, ATLA, ESIK, EN_KISA = 100,"),
         ("İlk 5 s atılır", "ortak.py", r"= 100, 5,"),
         ("20 N eşik / sıfırlama", "ortak.py", r"= 100, 5, 20,"),
         ("En kısa temas/uçuş 0,10 s (10 örnek @100 Hz)", "ortak.py", r"= 100, 5, 20, 10"),
         ("Butterworth 4. derece 15 Hz", "ortak.py", r"butter\(4, 15 /"),
         ("Filtre sıfır faz (filtfilt)", "ortak.py", r"filtfilt\(B, A"),
         ("Dönüş: 15 adımlık kayan medyan", "e2b_donus_tespiti_v2.py", r"PENCERE, TAMPON, YAN_ESIK, YAN_EN_COK = 15, 1, 1.5, 4"),
         ("MAD tabanı 0,02 s / 0,05 COP", "e2b_donus_tespiti_v2.py", r'"durus_s": 0.02, "adim_s": 0.02, "lat_cop": 0.05'),
         ("Skor 3 adım kayan ortalama", "e2b_donus_tespiti_v2.py", r"rolling\(3, center=True"),
         ("En az aralık 0,6 L/v", "e2b_donus_tespiti_v2.py", r"0\.6 \* \(koridor / hiz\)"),
         ("Koridor 25/25/35 m", "e2b_donus_tespiti_v2.py", r'"Ga": 25.0, "Ju": 25.0, "Si": 35.0'),
         ("Tepe eşiği 1,25 (kayıtlı çıktıda)", "e2b_cikti_son.txt", r"Tepe eşiği = 1.25"),
         ("Bootstrap 2000, tohum 4011", "e3_e9_saglamlik.py", r"TOHUM, TEKRAR = 4011, 2000"),
         ("Eşikler 10–100 N", "e11_esik_duyarliligi.py", r"MUTLAK = \[10, 15, 20, 30, 40, 50, 75, 100\]"),
         ("Eşikler %2,5–10 VA", "e11_esik_duyarliligi.py", r"GORELI = \[0.025, 0.05, 0.10\]"),
         ("E12 eğim penceresi ±0,15 s", "e12_olay_yontemleri.py", r"int\(0\.15 \* FS\)"),
         ("E12 arama penceresi 0,20 s", "e12_olay_yontemleri.py", r"int\(0\.20 \* FS\)"),
         ("E12 tepe oranı %10", "e12_olay_yontemleri.py", r"ORAN = 0\.10"),
         ("WearGait koridor 26 ft / 16 ft", "e13_analiz.py", r"26 \* 0\.3048.*16 \* 0\.3048")]
sab = []
for ad, f, desen in SABIT:
    metin = cikti_e2b if f.endswith(".txt") else kod[f]
    sab.append({"sabit": ad, "dosya": f, "desen": desen, "durum": "EŞLEŞTİ" if re.search(desen, metin) else "BULUNAMADI"})
sab = pd.DataFrame(sab)

out.to_csv(D / "sayi_denetimi.csv", index=False, encoding="utf-8-sig")
sab.to_csv(D / "sabit_denetimi.csv", index=False, encoding="utf-8-sig")
print(out.durum.value_counts().to_string())
print("\nSABİTLER:\n" + sab[["sabit", "durum"]].to_string(index=False))
sorun = out[~out.durum.str.startswith("EŞLEŞTİ") & ~out.durum.isin(["sonuç değil", "literatür/tanım", "yöntem sabiti"])]
pd.set_option("display.width", 250, "display.max_colwidth", 80, "display.max_rows", 500)
print("\nSORUNLU:\n" + sorun[["yer", "sayi", "anahtar", "yeniden", "durum", "not"]].to_string(index=False))
print("\nYUVARLAMA SINIRI:\n" + out[out.durum.str.contains("sınırı|anlamlı")][["yer", "sayi", "anahtar", "yeniden", "durum", "not"]].to_string(index=False))
