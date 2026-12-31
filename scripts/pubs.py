"""Crossref 서지정보를 publications.yml 형식으로 바꾸는 공용 함수"""
import html, re

def clean(s):
    s = html.unescape(html.unescape(s or ""))
    s = re.sub(r"<mml:math.*?</mml:math>", lambda m: re.sub(r"<[^>]+>|\s", "", m[0]), s, flags=re.S)
    s = re.sub(r"<(?!/?(sub|sup|i)>)[^>]+>", "", s)
    s = re.sub(r"\s+", " ", s).replace("\u2010", "-").strip()
    s = re.sub(r"\s+(<(?:sub|sup)>)", r"\1", s)
    s = re.sub(r"(</su[bp]>)\s+([:/,.)])", r"\1\2", s)
    s = re.sub(r"(</sub>) (?=[A-Z][a-z]?<sub>)", r"\1", s)
    return s

JOURNALS = {"Energy Environ. Sci.": "Energy & Environmental Science", "J. Mater. Chem. C": "Journal of Materials Chemistry C",
            "Phys. Chem. Chem. Phys.": "Physical Chemistry Chemical Physics"}

def is_pi(a):
    return a.get("family", "").lower() == "cho" and re.sub(r"[^a-z]", "", a.get("given", "").lower()) in ("insun", "is")

def author(a):
    g, f = clean(a.get("given", "")), clean(a.get("family", "") or a.get("name", ""))
    # 출판사가 성과 이름을 뒤바꿔 등록한 경우를 바로잡음
    if (g + f).replace(" ", "").replace("-", "").lower() in ("choinsun", "insuncho") or is_pi(a):
        return "I. S. Cho"
    parts = [p for p in re.split(r"[\s.\-]+", g) if p]
    ini = " ".join(p[0].upper() + "." for p in parts)
    return (ini + " " + f).strip()

def convert(i):
    d = (i.get("published-print") or i.get("published-online") or i["issued"])["date-parts"][0][0]
    e = {"title": clean(i["title"][0]), "authors": ", ".join(author(a) for a in i.get("author", [])),
         "corresponding": False,
         "journal": (lambda j: JOURNALS.get(j, j))(clean((i.get("container-title") or [""])[0])),
         "volume": i.get("volume", ""), "pages": (i.get("page") or i.get("article-number") or "").replace("-", "–"),
         "year": d, "doi": i["DOI"].lower()}
    return e

def dump(entries):
    import yaml
    out = []
    for e in entries:
        out.append(yaml.safe_dump([e], allow_unicode=True, sort_keys=False, width=10000))
    return "\n".join(out)
