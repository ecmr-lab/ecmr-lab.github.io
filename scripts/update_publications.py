"""새 논문을 찾아 data/publications.yml 맨 위에 추가합니다 (GitHub가 매주 자동 실행).
- Crossref: ORCID로 조회 (키 필요 없음)
- OpenAlex: 저장소 Secrets에 OPENALEX_API_KEY가 있을 때만 함께 조회
"""
import datetime, json, os, re, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
import yaml
from pubs import convert, dump, clean

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data/publications.yml"
ORCID = yaml.safe_load((ROOT / "data/profile.yml").read_text(encoding="utf-8"))["orcid"]
SINCE = datetime.date.today().year - 1
SKIP = re.compile(r"^(erratum|corrigendum|correction|author correction|retraction)", re.I)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lab-homepage-updater"})
    for wait in (15, 45, 90, None):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as err:
            if wait is None or err.code not in (429, 500, 502, 503, 504):
                raise
            time.sleep(wait)  # 조회가 몰릴 때 잠시 쉬었다가 다시 시도

def norm(t):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", t).lower())

def main():
    text = FILE.read_text(encoding="utf-8")
    have = yaml.safe_load(text) or []
    dois = {e["doi"] for e in have if e.get("doi")}
    titles = {norm(e["title"]) for e in have}
    q = urllib.parse.urlencode({"filter": f"orcid:{ORCID},from-pub-date:{SINCE}", "rows": 200})
    found = {i["DOI"].lower(): i for i in get("https://api.crossref.org/works?" + q)["message"]["items"]}

    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        q = urllib.parse.urlencode({"filter": f"author.orcid:{ORCID},from_publication_date:{SINCE}-01-01",
                                    "select": "doi", "per-page": 100, "api_key": key})
        try:
            extra = [r["doi"].replace("https://doi.org/", "").lower() for r in get("https://api.openalex.org/works?" + q)["results"] if r.get("doi")]
        except Exception as err:  # 키가 담긴 주소는 출력하지 않음
            print("OpenAlex 조회 실패:", type(err).__name__); extra = []
        for d in extra:
            if d not in found and d not in dois:
                try:
                    found[d] = get("https://api.crossref.org/works/" + urllib.parse.quote(d, safe="/"))["message"]
                except Exception as err:
                    print("서지정보 없음:", d, type(err).__name__)

    new = []
    for d, i in found.items():
        if i.get("type") not in ("journal-article", "book-chapter") or not i.get("title"):
            continue
        if d in dois or d.startswith("10.1149/ma") or SKIP.match(clean(i["title"][0])) or norm(clean(i["title"][0])) in titles:
            continue
        e = convert(i)
        if "I. S. Cho" in e["authors"]:
            new.append(e)
    if not new:
        print("새 논문이 없습니다."); return
    new.sort(key=lambda e: e["year"], reverse=True)
    at = re.search(r"^- ", text, re.M)
    pos = at.start() if at else len(text)
    FILE.write_text(text[:pos] + dump(new) + "\n" + text[pos:], encoding="utf-8")
    for e in new:
        print(f"- {e['title']} ({e['journal']}, {e['year']}) https://doi.org/{e['doi']}")

if __name__ == "__main__":
    main()
