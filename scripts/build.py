"""data/*.yml 내용으로 홈페이지(_site)와 CV(웹/PDF/Word)를 만듭니다."""
import math, re, shutil, subprocess, sys
from itertools import groupby
from pathlib import Path
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

def load(name):
    try:
        return yaml.safe_load((ROOT / f"data/{name}.yml").read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        sys.exit(f"\n[오류] data/{name}.yml 의 형식이 잘못되었습니다. 아래 줄 번호 근처의 들여쓰기나 따옴표를 확인하세요.\n{e}")

EL = set("H Li Be B C N O F Na Mg Al Si P S Cl K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Rb Sr Y Zr Nb Mo Ag Cd In Sn Sb Te I Cs Ba La Ce W Pt Au Pb Bi".split())
def formula(m):
    t = m[0]
    if not re.search(r"\d", t) or not all(x in EL for x in re.findall(r"[A-Z][a-z]?", t)):
        return t
    return re.sub(r"\d+", lambda d: f"<sub>{d[0]}</sub>", t)

def title(s):
    """제목: 첨자 태그만 허용하고, 태그가 없는 화학식 숫자는 아래첨자로"""
    s = re.sub(r"&lt;(/?(?:sub|sup|i))&gt;", r"<\1>", str(escape(s)))
    if "<sub>" not in s:
        s = re.sub(r"(?<![\w)(−.])(?:[A-Z][a-z]?\d*){2,}(?![\w+(−]|-x)", formula, s)
    return Markup(s)

def authors(e):
    s = str(escape(e["authors"]))
    return Markup(s.replace("I. S. Cho", "<b>I. S. Cho</b>" + ("*" if e.get("corresponding") else "")))

def spectrum():
    """5,778 K 흑체 복사 곡선 (300–2000 nm)을 SVG 좌표로"""
    f = lambda nm: 1 / ((nm / 500) ** 5 * (math.exp(14387770 / (nm * 5778)) - 1))
    top = max(f(n) for n in range(300, 2000, 5))
    x = lambda nm: (nm - 300) / 1700 * 1000
    pts = " ".join(f"{x(n):.1f},{250 - 225 * f(n) / top:.1f}" for n in range(300, 2001, 10))
    return {"path": f"M0,250 L{pts} L1000,250 Z", "x": x}

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT / "static")
    d = {n: load(n) for n in ("profile", "members", "research", "news", "openings", "teaching", "publications")}
    pubs = sorted(d["publications"], key=lambda e: -int(e["year"]))  # 같은 해 안에서는 파일 순서 유지
    by_year = [(y, list(g)) for y, g in groupby(pubs, key=lambda e: int(e["year"]))]
    start = int(d["profile"]["cv_publications_from"])
    cv_years = [(y, [e for e in g if e.get("cv", True)]) for y, g in by_year if y >= start]

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)
    env.filters.update(title=title, authors=authors)
    chrome = next((c for c in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if c), None)
    pandoc = shutil.which("pandoc")
    ctx = dict(d, p=d["profile"], pubs=pubs, by_year=by_year, cv_years=cv_years, spec=spectrum(),
               has_pdf=bool(chrome), has_docx=bool(pandoc))
    for page in ("index", "research", "people", "publications", "facilities", "cv", "404"):
        (OUT / f"{page}.html").write_text(env.get_template(f"{page}.html").render(page=page, **ctx), encoding="utf-8")

    name = "In_Sun_Cho_CV"
    if pandoc:
        body = env.get_template("cv_body.html").render(**ctx)
        subprocess.run([pandoc, "-f", "html", "-t", "docx", "--metadata", "lang=en", "-o", str(OUT / f"{name}.docx")],
                       input=body.encode(), check=True)
    if chrome:
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", f"--print-to-pdf={OUT / (name + '.pdf')}", (OUT / "cv.html").as_uri()],
                       check=True, stderr=subprocess.DEVNULL, timeout=120)
    print(f"완료: 논문 {len(pubs)}편, PDF {'O' if chrome else 'X'}, Word {'O' if pandoc else 'X'}")

if __name__ == "__main__":
    main()
