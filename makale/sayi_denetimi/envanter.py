"""Sayı denetimi — adım 1: makale (main.tex) ve ek dosyadaki (supplement.tex + ek_e12_e13.tex) bütün sayıların envanteri.
Makrolar (sonuclar.tex, sonuclar_e13.tex) açılır, yorumlar atılır; her sayı bölüm/satır/bağlamıyla listelenir.
Çıktı: sayi_envanteri.csv
"""
import re
import csv
from pathlib import Path

OL = Path(__file__).resolve().parents[1] / "overleaf"


def makrolar():
    m = {}
    for f in ["sonuclar.tex", "sonuclar_e13.tex", "sonuclar_e17.tex", "sonuclar_e18.tex"]:
        for ad, deger in re.findall(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}\s*$", (OL / f).read_text(encoding="utf-8"), re.M):
            m[ad] = deger
    return m


M = makrolar()


def ac(metin):
    for ad in sorted(M, key=len, reverse=True):
        metin = re.sub(r"\\%s(\{\})?(?![A-Za-z])" % ad, lambda _: M[ad], metin)
    return metin


def satirlar(dosya):
    out = []
    for i, s in enumerate((OL / dosya).read_text(encoding="utf-8").splitlines(), 1):
        s = re.sub(r"(?<!\\)%.*", "", s)
        if s.strip().startswith("\\input{ek_e12_e13}"):
            out += [(f"ek_e12_e13.tex:{j}", t) for j, t in satirlar("ek_e12_e13.tex")]
            continue
        if s.strip().startswith("\\input{ek_e17}"):
            out += [(f"ek_e17.tex:{j}", t) for j, t in satirlar("ek_e17.tex")]
            continue
        if s.strip().startswith("\\input{ek_e18}"):
            out += [(f"ek_e18.tex:{j}", t) for j, t in satirlar("ek_e18.tex")]
            continue
        out.append((f"{dosya}:{i}", s))
    return [(y, t) if isinstance(y, str) else y for y, t in out] if False else out


SAYI = re.compile(r"(?<![A-Za-z\\{])[-−]?\d+(?:[.,]\d+)?")
ATLA = re.compile(r"\\(cite|ref|label|url|includegraphics|usepackage|documentclass|cref|eqref)(\[[^\]]*\])?\{[^}]*\}")


def envanter(dosya, belge):
    bolum, kayit, icerde = "", [], dosya == "supplement.tex"
    basla = False
    for yer, t in satirlar(dosya):
        if "\\begin{document}" in t:
            basla = True
        if not basla:
            continue
        b = re.search(r"\\(section|subsection|paragraph|caption)\*?\{([^}]*)", t)
        if b and b.group(1) != "caption":
            bolum = ac(b.group(2))[:60]
        if re.search(r"\\(bibliography|bibliographystyle)", t):
            continue
        t2 = ac(ATLA.sub(" ", t))
        t2 = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t2)  # komut adları
        for mt in SAYI.finditer(t2):
            bas = max(0, mt.start() - 45)
            kayit.append({"belge": belge, "yer": yer, "bolum": bolum, "sayi": mt.group(),
                          "baglam": re.sub(r"\s+", " ", t2[bas:mt.end() + 35]).strip()})
    return kayit


if __name__ == "__main__":
    k = envanter("main.tex", "makale") + envanter("supplement.tex", "ek")
    with open(Path(__file__).with_name("sayi_envanteri.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(k[0]))
        w.writeheader()
        w.writerows(k)
    from collections import Counter
    print(len(k), "sayı;", Counter(r["belge"] for r in k))
    print(Counter(r["bolum"] for r in k).most_common(40))
