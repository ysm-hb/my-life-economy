import io
import time
import unittest
import zipfile
from datetime import datetime
from unittest import mock

from newsroom import sources
from newsroom.common import KST

FEED = sources.FEEDS[0]
RSS = """<rss><channel><title>기관</title>
<item><title><![CDATA[생활물가 대책 발표]]></title><link><![CDATA[http://www.mofe.go.kr/a?x=1&y=2]]></link><pubDate>2026-12-29 09:00:00.0</pubDate></item>
<item><title><![CDATA[업무협약식 개최]]></title><link><![CDATA[http://www.mofe.go.kr/b]]></link><pubDate>2026-12-29 09:00:00.0</pubDate></item>
<item><title><![CDATA[오래된 발표]]></title><link><![CDATA[http://www.mofe.go.kr/c]]></link><pubDate>2026-11-01 09:00:00.0</pubDate></item>
<item><title><![CDATA[다른 곳 링크]]></title><link><![CDATA[http://www.mofe.go.kr.evil.com/d]]></link><pubDate>2026-12-29 09:00:00.0</pubDate></item>
</channel></rss>"""


def hwpx(mark=True):
    body = "".join(f"<hp:p><hp:run><hp:t>가계 부담을 줄이는 대책<hp:lineBreak/>{n}번째 문장 &lt;참고&gt; 044-111-2222 a@korea.kr</hp:t></hp:run></hp:p>" for n in range(20))
    if mark:
        body += "<hp:shapeComment>원본 그림의 이름: img_opentype01.jpg</hp:shapeComment>"
    body += "<hp:p><hp:t>담당 부서</hp:t></hp:p><hp:p><hp:t>홍길동 044-000-0000</hp:t></hp:p>"
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as doc:
        doc.writestr("Contents/section0.xml", body)
    return out.getvalue()


class Sources(unittest.TestCase):
    def test_feed(self):
        items = sources.parse_feed(RSS, FEED, datetime(2026, 12, 29, tzinfo=KST))
        self.assertEqual([i["url"] for i in items], ["https://www.mofe.go.kr/a?x=1&y=2"])

    def test_hwpx(self):
        text, marked = sources.read_hwpx(hwpx())
        self.assertTrue(marked)
        self.assertIn("대책 0번째 문장 <참고>", text)
        self.assertNotIn("홍길동", text)
        self.assertNotRegex(text, r"044|korea")
        self.assertFalse(sources.read_hwpx(hwpx(False))[1])

    def test_only_marked_documents_are_used(self):
        page = b'<a href="/com/cmm/fms/FileDown.do;jsessionid=A.b?atchFileId=X&amp;fileSn=1">'
        item = {"org": "o", "title": "t", "url": "https://www.mofe.go.kr/a", "date": "2026-12-29"}
        for mark in (True, False):
            with mock.patch.object(sources, "fetch", side_effect=[page, hwpx(mark)]) as fetch:
                state, doc = sources.load(item, FEED["site"], time.monotonic() + 9)
                self.assertEqual((state, bool(doc)), ("ok", True) if mark else ("rejected", False))
                self.assertEqual(fetch.call_args[0][0], "https://www.mofe.go.kr/com/cmm/fms/FileDown.do?atchFileId=X&fileSn=1")

    def test_all_feeds_down(self):
        with mock.patch.object(sources, "fetch", side_effect=OSError):
            with self.assertRaises(RuntimeError):
                sources.collect()
