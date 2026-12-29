"""수집 담당: 공식 RSS -> 상세 페이지 -> HWPX 첨부 본문.

공공누리 제1유형(출처표시, 상업적 이용과 변경 가능) 표시가 문서 안에서 확인된 자료만 쓴다.
"""
import html
import io
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

from .common import KST
from .legal_desk import APPROVED, LICENSE

FEEDS = [
    {"org": "재정경제부", "site": APPROVED["재정경제부"]["site"],
     "rss": "https://www.mofe.go.kr/com/detailRssTagService.do?bbsId=MOSFBBS_000000000028"},
]
DAYS, MAX_DOCS, MAX_BYTES = 10, 12, 20_000_000
TIME_BUDGET = 480  # 초. 넘기면 남은 문서는 다음 실행에서 받는다.
SKIP = re.compile(r"개최|참석|협약|경연|간담회|공모|시상|선정$|선정 결과|MVP|채용|인사발령")
CONTACT = re.compile(r"0\d{1,2}-\d{3,4}-\d{4}|[\w.+-]+@[\w-]+\.[\w.]+")
MARK = re.compile(r"opentype0?1\b", re.I)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "saengae-economy/1.0 (educational news reader)"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.read(MAX_BYTES)
        except OSError:
            if attempt == 7:
                raise
            time.sleep(2)


def parse_feed(data, feed, now):
    items = []
    for node in ET.fromstring(data).iter("item"):
        title = html.unescape((node.findtext("title") or "").strip())
        link = re.sub(r"^http:", "https:", (node.findtext("link") or "").strip())
        date = (node.findtext("pubDate") or "")[:10]
        if not (title and link.startswith(feed["site"] + "/") and re.fullmatch(r"\d{4}-\d\d-\d\d", date)):
            continue
        if date >= (now - timedelta(days=DAYS)).strftime("%Y-%m-%d") and not SKIP.search(title):
            items.append({"org": feed["org"], "title": title, "url": link, "date": date})
    return items


def read_hwpx(data):
    """(본문, 제1유형 표시가 있는지). 담당자 이름과 연락처가 나오는 끝부분은 버린다."""
    with zipfile.ZipFile(io.BytesIO(data)) as doc:
        names = sorted(n for n in doc.namelist() if re.fullmatch(r"Contents/section\d+\.xml", n))
        if sum(doc.getinfo(n).file_size for n in names) > 5 * MAX_BYTES:
            raise ValueError("문서가 너무 큽니다")
        xml = "".join(doc.read(n).decode("utf-8") for n in names)
    marked = bool(MARK.search(xml))
    lines = []
    for paragraph in xml.split("</hp:p>"):
        runs = re.findall(r"<hp:t(?:\s[^>]*)?>(.*?)</hp:t>", paragraph, re.S)
        line = html.unescape(re.sub(r"<[^>]+>", " ", "".join(runs))).strip()
        if re.sub(r"\s", "", line) in ("담당부서", "담당자"):
            break
        if line:
            lines.append(line)
    return CONTACT.sub("", "\n".join(lines)), marked


def load(item, site, deadline):
    """("ok", 자료) / ("rejected", None): 다시 볼 필요 없음 / ("later", None): 다음 실행에서 다시 시도"""
    if time.monotonic() > deadline:
        return "later", None
    try:
        page = fetch(item["url"]).decode("utf-8", "replace")
        links = re.findall(r'href="(/com/cmm/fms/FileDown\.do[^"]+)"', page)
        for link in dict.fromkeys(links):
            data = fetch(site + re.sub(r";jsessionid=[^?]*", "", html.unescape(link)))
            if not data.startswith(b"PK"):
                continue
            try:
                text, marked = read_hwpx(data)
            except (zipfile.BadZipFile, ValueError, UnicodeDecodeError):
                continue
            if len(text) < 200:
                continue
            if not marked:
                print(f"[수집] 제외(공공누리 표시 없음): {item['title']}")
                return "rejected", None
            return "ok", {**item, "text": text, "license": LICENSE}
        print(f"[수집] 제외(읽을 수 있는 본문 없음): {item['title']}")
        return "rejected", None
    except OSError as error:
        print(f"[수집] 다음에 다시(접속 실패 {type(error).__name__}): {item['title']}")
        return "later", None


def collect(skip=(), allowed=tuple(APPROVED), now=None):
    """(찾은 자료, {제외한 주소: 날짜})"""
    now = now or datetime.now(KST)
    deadline = time.monotonic() + TIME_BUDGET
    feeds = [f for f in FEEDS if f["org"] in allowed]
    found, rejected, failures = [], {}, 0
    for feed in feeds:
        try:
            items = parse_feed(fetch(feed["rss"]), feed, now)
        except (OSError, ET.ParseError) as error:
            failures += 1
            print(f"[수집] {feed['org']} RSS 실패: {type(error).__name__}")
            continue
        items = [i for i in items if i["url"] not in skip][:MAX_DOCS]
        # 기관 서버에 부담을 주지 않도록 한 번에 두 건씩만 받는다.
        with ThreadPoolExecutor(2) as pool:
            for item, (state, doc) in zip(items, pool.map(lambda i: load(i, feed["site"], deadline), items)):
                if state == "ok":
                    found.append(doc)
                elif state == "rejected":
                    rejected[item["url"]] = item["date"]
    if failures == len(feeds):
        raise RuntimeError("모든 기관의 RSS에 접속하지 못했습니다.")
    return found, rejected
