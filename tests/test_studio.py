import copy
import json
import unittest
from pathlib import Path

from marketing.studio import continuity, editing

ROOT = Path(__file__).parent.parent / "marketing"
EP = json.loads((ROOT / "episodes/011-blind.json").read_text("utf-8"))


class Studio(unittest.TestCase):
    def test_teams_are_real(self):
        for team in json.loads((ROOT / "company/teams.json").read_text("utf-8"))["teams"]:
            self.assertGreaterEqual(len(team["members"]), 3, team["name"])
            for name, _, status, file in team["members"]:
                self.assertIn(status, ("auto", "call", "wait"))
                self.assertTrue((ROOT / file).exists(), f"{name}: {file}")

    def test_script_supervisor(self):
        self.assertEqual(continuity.check(EP), [])
        ep = copy.deepcopy(EP)
        ep["lines"][7]["heads"] = {"starter": "70냥"}
        ep["lines"][8]["on"] = ["starter"]
        ep["lines"][21]["rain"] = False
        ep["lines"][23]["umbrella"] = {"who": "family"}
        found = " ".join(continuity.check(ep))
        for word in ("까닭 없이", "화면에 없습니다", "비가 갑자기", "우산을 든"):
            self.assertIn(word, found)

    def test_rhythm(self):
        cut = lambda i, dur, shot: {"line": i, "start": i * dur, "dur": dur, "shot": shot, "set": "town", "who": "a", "mood": "day"}
        _, notes = editing.rhythm([cut(i, 3, "close") for i in range(6)])
        for word in ("깁니다", "머무는", "똑같아", "구도가 같아", "첫 3초"):
            self.assertIn(word, " ".join(notes))

    def test_flicker(self):
        try:
            import numpy as np
            from marketing.studio import picture
        except ImportError:
            self.skipTest("numpy 없음")
        light = np.full(40, .4)
        light[20] = .03
        self.assertEqual(picture.flashes(light), [20])
        self.assertEqual(picture.flashes(np.r_[np.full(20, .4), np.full(20, .05)]), [])  # 장면이 바뀐 것은 깜빡임이 아니다

    def test_subtitles(self):
        srt = editing.subtitles([{"text": "안녕"}], [{"start": 61, "lead": .12, "voice": 1, "dur": 2}])
        self.assertIn("00:01:01,120 --> 00:01:02,620\n안녕", srt)


if __name__ == "__main__":
    unittest.main()
