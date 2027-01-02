import copy
import json
import unittest
from pathlib import Path

from marketing.company import __main__ as company
from marketing.company import account_desk, channel_desks, review_desk, script_desk, stats_desk, trend_desk

EP = json.loads((Path(__file__).parent.parent / "marketing/episodes/001-lunch-tax.json").read_text("utf-8"))
FILM = json.loads((Path(__file__).parent.parent / "marketing/episodes/002-gukbap.json").read_text("utf-8"))
SOURCE = "식대 비과세 한도를 월 20만원에서 25만원으로 5만원 인상할 계획"


class Marketing(unittest.TestCase):
    def bad(self, change, expect):
        ep = copy.deepcopy(EP)
        change(ep)
        self.assertIn(expect, "; ".join(review_desk.check(ep, SOURCE)))

    def test_film_cuts(self):
        ep = json.loads(json.dumps(FILM)) | {"look": "film"}
        ep["lines"][0]["cuts"] = [{"at": 0}, {"at": .5, "shot": "ecu"}]
        self.assertEqual(review_desk.check(ep, ep["summary"], True), [])
        ep["lines"][0]["cuts"][1]["at"] = 0
        ep["lines"][0]["cuts"][0]["at"] = .5
        self.assertIn("cuts", "; ".join(review_desk.check(ep, ep["summary"], True)))

    def test_review(self):
        self.assertEqual(review_desk.check(EP, SOURCE), [])
        self.assertEqual(review_desk.check(FILM, FILM["summary"], True), [])
        pet = json.loads((Path(__file__).parent.parent / "marketing/episodes/003-pet.json").read_text("utf-8"))
        self.assertEqual(review_desk.check(pet, pet["summary"], True), [])
        pet["lines"][0]["pets"] = 99
        self.assertIn("1~28마리", "; ".join(review_desk.check(pet, pet["summary"], True)))
        self.bad(lambda e: e["lines"][2].update(text="저 식대 40만원인데요?"), "발표에 없는 숫자: 40")
        self.bad(lambda e: e["lines"][5].update(text="로블록스보다 재밌다!"), "쓸 수 없는 표현")
        self.bad(lambda e: e["lines"][0].update(text="안녕하세요 여러분"), "이 마을에서는")
        self.bad(lambda e: e["lines"][7].update(who="senior"), "화면에 없습니다")
        self.bad(lambda e: e["lines"][7].update(act="fly"), "없는 값")
        self.bad(lambda e: e["lines"][4].pop("board"), "공지판")
        self.bad(lambda e: e.update(lines="x"), "모양이 아닙니다")
        for shape in (None, [], {"lines": [1] * 10}, {"lines": [{}] * 10}):
            self.assertTrue(review_desk.check(shape, SOURCE))

    def test_script_retries_then_stops(self):
        good, bad = copy.deepcopy(EP), copy.deepcopy(EP)
        bad["lines"][0]["text"] = "안녕하세요"
        idea = {"best": {"logline": "이야기"}}
        strong = {"scores": dict.fromkeys(script_desk.STORY, 8), "fixes": []}
        weak = {"scores": {**strong["scores"], "twist": 3}, "fixes": ["반전을 만드세요"]}
        answers = [idea, bad, good, {"problems": []}, weak, copy.deepcopy(EP), {"problems": []}, strong]
        self.assertEqual(script_desk.from_news("참고", lambda text: answers.pop(0), 1)["lines"], EP["lines"])
        with self.assertRaises(SystemExit):
            script_desk.from_news("참고", lambda text: idea if "시나리오 회의" in text else copy.deepcopy(bad), 1)
        answers = [idea, copy.deepcopy(FILM), {"problems": []}, strong]
        self.assertIn("물가", script_desk.from_knowledge("참고", lambda text: answers.pop(0), "물가")["disclaimer"])

    def test_every_script_passes(self):
        for path in sorted((Path(__file__).parent.parent / "marketing/episodes").glob("[0-9][0-9][0-9]-*.json")):
            ep = json.loads(path.read_text("utf-8"))
            if "source" not in ep:
                self.assertEqual(review_desk.check(ep, ep["summary"], True), [], path.stem)

    def test_daily_queue(self):
        stock = sorted(p.stem for p in (Path(__file__).parent.parent / "marketing/episodes").glob("[0-9][0-9][0-9]-*.json"))
        self.assertEqual(company.daily(set()), ["018-base-rate"])  # 예전 상황극은 저절로 만들지 않는다
        self.assertEqual(company.daily(set(stock)), [])

    def test_study(self):
        ep = json.loads((Path(__file__).parent.parent / "marketing/episodes/018-base-rate.json").read_text("utf-8"))
        self.assertEqual(review_desk.check(ep, ""), [])
        for change, expect in ((lambda e: e["lines"][0].update(text="이자가 999만 원 늘어요?!"), "근거에 없는 숫자"),
                               (lambda e: e["lines"][2]["card"].update(rows=["금리는 7.7%", "입니다"]), "근거에 없는 숫자"),
                               (lambda e: e["lines"][7].update(text="지금 이 적금에 가입하세요."), "쓸 수 없는 표현"),
                               (lambda e: e["lines"][7].update(text="내년에는 금리가 오를 거예요."), "쓸 수 없는 표현"),
                               (lambda e: e["facts"][0].update(url=""), "facts"),
                               (lambda e: [l.pop("card") for l in e["lines"] if l.get("card", {}).get("kind") == "check"], "빠진 쪽지: check")):
            bad = copy.deepcopy(ep)
            change(bad)
            self.assertIn(expect, "; ".join(review_desk.check(bad, "")))
        kit = channel_desks.run(ep)
        for word in ("은행 면접 D-30", "bok.or.kr", "AI로 만든", "코픽스"):
            self.assertIn(word, kit)

    def test_sheet(self):
        path = next(p for p in sorted((Path(__file__).parent.parent / "marketing/episodes").glob("[0-9][0-9][0-9]-*.json")) if '"sheet"' in p.read_text("utf-8"))
        ep = json.loads(path.read_text("utf-8"))
        self.assertEqual(review_desk.check(ep, ""), [])
        for change, expect in ((lambda e: e["sheet"]["rows"][0].__setitem__(1, "999만 원"), "근거에 없는 숫자"),
                               (lambda e: e["sheet"].update(rows=e["sheet"]["rows"][:3]), "sheet.rows"),
                               (lambda e: e["sheet"].update(hot=40), "hot"),
                               (lambda e: e["end"].update(text="지금 이 적금에 가입하세요."), "쓸 수 없는 표현"),
                               (lambda e: e["lines"].append(e["lines"][0]), "lines")):
            bad = copy.deepcopy(ep)
            change(bad)
            self.assertIn(expect, "; ".join(review_desk.check(bad, "")))
        kit = channel_desks.run(ep)
        ep["sheet"].update(guess=False)
        for word in (ep["title"], " → ".join(ep["sheet"]["rows"][-1]), "AI로 만든"):
            self.assertIn(word, kit)

    def test_account(self):
        row = lambda at, ep, views: {"at": at, "episode": ep, "platform": "instagram", "views": views}
        rows = [row("2027-01-01", "a", 10), row("2027-01-02", "a", 300), row("2027-01-02", "b", 120000)]
        self.assertEqual(sorted(r["views"] for r in account_desk.latest(rows)), [300, 120000])
        best = account_desk.report(rows, {"a": "study", "b": "sheet"})
        self.assertEqual([(r["format"], r["median"], r["goal"]) for r in best], [("sheet", 120000, 1), ("study", 300, 0)])
        self.assertEqual(account_desk.grip({"views": 635, "reach": 400, "watch": 4.4, "length": 8.8, "saves": 2}), "끝까지의 50% 시청, 천 명에 저장 5.0")
        self.assertEqual(account_desk.grip({"views": 10}), "")

    def test_tidy(self):
        def on(who, shot, people):
            return script_desk.tidy({"lines": [{"who": who, "shot": shot, "on": people}]})["lines"][0]["on"]
        self.assertEqual(on("senior", "pair", ["student", "starter"]), ["senior", "student"])
        self.assertEqual(on("senior", "monster", ["student", "monster"]), ["senior", "monster"])
        self.assertEqual(on("senior", "wide", ["student"]), ["senior", "student"])
        self.assertEqual(on("narrator", "pair", ["student", "starter"]), ["student", "starter"])
        for shape in (None, [], {}, {"lines": [1, {}]}):
            self.assertEqual(script_desk.tidy(shape), shape)

    def test_kit(self):
        kit = channel_desks.run(EP)
        for word in (EP["source"]["url"], "AI로 만든", "공공누리 제1유형", EP["todo"]):
            self.assertIn(word, kit)
        self.assertEqual(channel_desks.OPEN, channel_desks.SITE in kit)  # 닫힌 사이트로 안내하지 않는다
        self.assertNotIn("로블록스", kit)
        self.assertIn(FILM["disclaimer"], channel_desks.run(FILM))

    def test_trend(self):
        def get(path, **params):
            if path == "search":
                return {"items": [{"id": {"videoId": "a"}}]}
            return {"items": [{"snippet": {"title": "이상한 마을"}, "contentDetails": {"duration": "PT35S"}, "statistics": {"viewCount": "1000"}}]}
        self.assertIn("이상한 마을 / 35초 / 조회 1,000", trend_desk.run(get))
        self.assertEqual(trend_desk.seconds("PT1H2M3S"), 3723)

        def broken(path, **params):
            raise OSError
        self.assertIn("연출 교본", trend_desk.run(broken))
        self.assertEqual(stats_desk.run(broken), "")

        def ours(path, **params):
            if path == "channels":
                self.assertEqual(params["id"], "UCaHFqeehykKCHFVrONiXLwQ")
                return {"items": [{"snippet": {"title": "내 생에 경제"}, "contentDetails": {"relatedPlaylists": {"uploads": "u"}}}]}
            return {"items": [{"contentDetails": {"videoId": "a"}}]} if path == "playlistItems" else get(path)
        self.assertEqual(stats_desk.run(ours), "")  # 다른 영상은 세지 않는다
        mine = lambda path, **p: {"items": [{**get("videos")["items"][0], "snippet": {"title": "국밥 | 이 마을에서는"}}]} if path == "videos" else ours(path, **p)
        self.assertIn("국밥", stats_desk.run(mine))


if __name__ == "__main__":
    unittest.main()
