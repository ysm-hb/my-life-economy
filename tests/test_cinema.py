import json
import unittest
from pathlib import Path

import numpy as np

from marketing.company import channel_desks, review_desk
from marketing.company.__main__ import daily

ROOT = Path(__file__).parent.parent / "marketing"


class Cinema(unittest.TestCase):
    def test_scripts(self):
        for path in sorted((ROOT / "episodes").glob("c[0-9][0-9]-*.json")):
            ep = json.loads(path.read_text("utf-8"))
            self.assertEqual(review_desk.check(ep, "", True), [], path.name)
            self.assertNotIn("내 생에 경제", channel_desks.run(ep))
            self.assertNotIn(path.stem, daily([]))  # 다른 계정의 영상이 매일 편성에 섞이지 않는다

    def test_catches_wrong_names(self):
        ep = json.loads((ROOT / "episodes/c01-basement.json").read_text("utf-8"))
        ep["lines"][0]["cue"] = [["없는소리", 0]]
        ep["lines"][1]["who"] = "starter"
        self.assertEqual(len(review_desk.check(ep, "", True)), 2)

    def test_english_edition(self):
        from marketing.listen import plain
        self.assertEqual(plain("4 of us. ONE!"), plain("four of us, one"))
        self.assertEqual(plain("차표도 4장"), "차표도4장")  # 한국어 숫자는 그대로 둔다
        ep = json.loads((ROOT / "episodes/c02-count1-en.json").read_text("utf-8"))
        ep["lines"][1]["cap"] = "번호 세자"
        self.assertEqual(len(review_desk.check(ep, "", True)), 1)

    def test_every_set_has_a_room(self):
        from marketing.audio.mixer import ROOMS
        self.assertEqual({s for s in review_desk.SETS} - set(ROOMS), set())  # 울림이 없는 무대가 있으면 소리가 멈춘다

    def test_every_sound_plays(self):
        from marketing.audio.scary import CUES
        for name, make in CUES.items():
            track = np.zeros((44100 * 5, 2))
            make(track, .5, 3)
            self.assertTrue(np.isfinite(track).all(), name)
            self.assertEqual(name == "wind", not track.any(), name)


if __name__ == "__main__":
    unittest.main()
