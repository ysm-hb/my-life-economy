import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from newsroom import checks, common, fact_desk, legal_desk, news_desk, ops_desk, sources, web_desk

TEXT = "정부는 1월 1일부터 유류세 인하율을 7%로 조정한다. 대상은 휘발유와 경유이며 2개월간 적용한다."
ITEM = {"org": "재정경제부", "title": "유류세 조정", "url": "https://www.mofe.go.kr/1", "date": "2026-01-01", "license": legal_desk.LICENSE, "text": TEXT}
BRIEF = {"source_id": "s1", "category": "물가", "what_happened": "정부가 유류세 인하율을 7%로 조정해 적용한다고 밝혔다.",
         "background": "유류세 인하는 한시적으로 적용된다.", "why_it_matters": "기름값은 교통비에 영향을 준다.", "facts": ["인하율은 7%다", "2개월간 적용한다"]}


def story():
    stage = {"level": "mid", "impact": "기름값이 바뀌면 교통비가 달라질 수 있어요. 버스 요금은 따로 정해요.",
             "mindset": "세금이 바뀌어도 가격이 바로 움직이지는 않을 수 있어요.", "actions": ["교통비를 적어 보세요", "주유소 가격을 비교하세요"]}
    return {"title": "기름에 붙는 세금이 바뀌어요", "one_line": "유류세 인하율이 7%로 조정돼요.",
            "explain": {k: "유류세는 기름을 살 때 함께 내는 세금이에요. 인하율이 7%로 조정돼요." for k in ("what", "analogy", "why")},
            "terms": [{"word": "유류세", "meaning": "기름에 붙는 여러 세금을 묶어 부르는 말이에요."}, {"word": "인하율", "meaning": "원래보다 얼마나 낮췄는지 보여 줘요."}],
            "stages": {s: copy.deepcopy(stage) for s in checks.STAGES},
            "quizzes": [
                {"type": "ox", "question": "유류세는 기름에 붙는 세금이다.", "answer": True, "explanation": "기름을 살 때 가격에 함께 들어 있는 세금이에요."},
                {"type": "choice", "question": "조정된 유류세 인하율은 얼마일까요?", "options": ["99%", "50%", "7%", "0%"], "answer": 2, "explanation": "발표에서 인하율을 7%로 조정한다고 했어요."},
                {"type": "scenario", "question": "차로 출퇴근한다면 무엇부터 하면 좋을까요?", "options": ["교통비를 확인한다", "빚을 낸다", "아무것도 안 본다"], "answer": 0, "explanation": "지금 쓰는 돈을 알아야 변화를 판단할 수 있어요."}]}


class Checks(unittest.TestCase):
    def test_good(self):
        self.assertEqual(checks.check_story(story(), TEXT), [])
        self.assertEqual(checks.check_brief(BRIEF, TEXT), [])

    def bad(self, change, word):
        s = story()
        change(s)
        self.assertIn(word, " ".join(checks.check_story(s, TEXT)))

    def test_rejects(self):
        self.bad(lambda s: s["explain"].update(what="유류세 인하율이 15%로 크게 바뀐다고 정부가 발표했어요."), "원문에 없는 숫자: 15")
        self.bad(lambda s: s["stages"]["starter"]["actions"].append("지금 정유주 주식을 사세요"), "쓸 수 없는 표현")
        self.bad(lambda s: s["explain"].update(why="나라가 망하지 않는 한 원금이 보장되어 매우 안전해요."), "쓸 수 없는 표현")
        self.bad(lambda s: s["stages"]["starter"]["actions"].append("노후 자금 중 국채에 배분할 금액 정하기"), "쓸 수 없는 표현")
        self.bad(lambda s: s["explain"].update(why="원문과 브리프에 따르면 이번 계획은 물가 때문에 나왔다고 해요."), "쓸 수 없는 표현")
        self.bad(lambda s: s["explain"].update(why="국채로 안전하게 장기 자산을 모을 수 있도록 돕기 때문이에요."), "쓸 수 없는 표현")
        self.bad(lambda s: s["explain"].update(why="개인투자용 국채는 개인이 직접 사고팔 수 있도록 만든 채권이에요."), "사고팔 수 없습니다")
        self.bad(lambda s: s["stages"].pop("senior"), "다섯 시기")
        self.bad(lambda s: s["quizzes"].reverse(), "순서")
        self.bad(lambda s: s["quizzes"][1].update(answer=4), "answer")
        self.bad(lambda s: s["quizzes"][1].update(answer=True), "answer")
        self.bad(lambda s: s.update(one_line="<img src=x onerror=1> 유류세가 바뀌어요"), "태그")

    def test_short_years(self):
        source = "지난 ’23년과 ‘24.1월, 25년 기준 물가는 7.3% 올랐다"
        self.assertEqual(checks.unsupported_numbers("2023년, 2024년, 2025년에 7.3%", source), [])
        self.assertEqual(checks.unsupported_numbers("2026년에 20%", source), ["20", "2026"])

    def test_broken_shapes_do_not_crash(self):
        for value in (None, [], {}, {"quizzes": [1, 2, 3], "stages": [], "terms": "x"}):
            self.assertTrue(checks.check_story(value, TEXT))
            self.assertTrue(checks.check_brief(value, TEXT))


class Pipeline(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        for module, name in ((news_desk, "SITE_DATA"), (web_desk, "SITE_DATA"), (news_desk, "BRIEFS"),
                             (ops_desk, "SITE_DATA"), (ops_desk, "STATE"), (legal_desk, "STATE")):
            patch = mock.patch.object(module, name, self.root / name)
            patch.start()
            self.addCleanup(patch.stop)

    def test_retry_then_publish(self):
        wrong = story()
        wrong["one_line"] = "유류세 인하율이 88%로 조정돼요."
        answers = [{"stories": [BRIEF, {"source_id": "없음"}]}, wrong, story(), {"problems": []}]
        prompts = []

        def ask(text):
            prompts.append(text)
            return answers.pop(0)
        web_desk.run(news_desk.run(ask, [ITEM]), ask)
        self.assertIn("원문에 없는 숫자: 88", prompts[2])
        index = common.read_json(self.root / "SITE_DATA" / "index.json")
        data = common.read_json(self.root / "SITE_DATA" / f"{index['editions'][0]['date']}.json")
        self.assertEqual(data["stories"][0]["source"]["url"], ITEM["url"])

    def test_fact_desk_sends_back(self):
        bad = {"problems": [{"quote": "유류세 인하율이 7%로 조정돼요.", "reason": "계획일 뿐"}]}
        answers = [story(), bad] * 3
        with self.assertRaises(RuntimeError):
            web_desk.run([{"source": ITEM, "brief": BRIEF}], lambda _: answers.pop(0))
        self.assertEqual(answers, [])

    def test_inbox_survives_outage(self):
        fresh = {**ITEM, "date": common.today()}
        page = "저작권법 제24조의2 자유이용 제1유형 출처".encode()
        with mock.patch.object(sources, "fetch", return_value=page):
            with mock.patch.object(sources, "collect", return_value=([fresh], {"x": common.today()})):
                self.assertEqual(ops_desk.gather(set()), [fresh])
            with mock.patch.object(sources, "collect", side_effect=RuntimeError("끊김")) as collect:
                self.assertEqual(ops_desk.gather(set()), [fresh])
                self.assertEqual(collect.call_args[0][0], {fresh["url"], "x"})
                with self.assertRaises(RuntimeError):
                    ops_desk.gather({fresh["url"]})

    def test_policy_change_stops_source(self):
        self.assertEqual(legal_desk.allowed_sources(lambda _: "이용을 금지합니다".encode()), [])

        def down(_):
            raise OSError
        with mock.patch.object(legal_desk, "today", return_value="2027-01-10"):
            self.assertEqual(legal_desk.allowed_sources(down), ["재정경제부"])
        with mock.patch.object(legal_desk, "today", return_value="2027-03-10"):
            self.assertEqual(legal_desk.allowed_sources(down), [])

    def test_nothing_published_when_rejected(self):
        with self.assertRaises(RuntimeError):
            web_desk.run([{"source": ITEM, "brief": BRIEF}], lambda _: {})
        self.assertFalse((self.root / "SITE_DATA").exists())


class Desks(unittest.TestCase):
    def test_legal(self):
        self.assertEqual(legal_desk.audit(story(), ITEM), [])
        self.assertTrue(legal_desk.audit(story(), {**ITEM, "org": "어느 신문"}))
        self.assertTrue(legal_desk.audit(story(), {**ITEM, "url": "https://www.mofe.go.kr.evil.com/1"}))
        self.assertTrue(legal_desk.audit(story(), {**ITEM, "license": "공공누리 제4유형"}))
        self.assertIn("그대로", legal_desk.audit({**story(), "one_line": TEXT}, ITEM)[0])
        self.assertIn("개인정보", legal_desk.audit({**story(), "one_line": "문의 044-215-0000"}, ITEM)[0])

    def test_fact_desk_shapes(self):
        self.assertEqual(fact_desk.review(story(), TEXT, lambda _: {"problems": []}), [])
        self.assertEqual(fact_desk.review(story(), TEXT, lambda _: {"problems": [{"quote": "글에 없는 말", "reason": "x"}]}), [])
        for broken in ([], None, {"problems": "없음"}, {"problems": ["x"]}):
            self.assertTrue(fact_desk.review(story(), TEXT, lambda _: broken))


class Published(unittest.TestCase):
    def test_editions_exist(self):
        for edition in common.read_json(common.SITE_DATA / "index.json", {"editions": []})["editions"]:
            data = json.loads((common.SITE_DATA / f"{edition['date']}.json").read_text("utf-8"))
            self.assertEqual(edition["titles"], [s["title"] for s in data["stories"]])
