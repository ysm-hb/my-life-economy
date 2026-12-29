import io
import json
import os
import unittest
import urllib.error
from unittest import mock

from newsroom import common


class GeminiTest(unittest.TestCase):
    def call(self, failures):
        """처음 failures번은 503, 그다음은 정상으로 답하는 가짜 서버."""
        used, waits = [], []

        def fake(request, timeout):
            used.append(json.loads(request.data)["model"])
            if len(used) <= failures:
                raise urllib.error.HTTPError(request.full_url, 503, "busy", {}, None)
            return io.BytesIO(json.dumps({"choices": [{"message": {"content": '{"ok": true}'}}]}).encode())

        with mock.patch.dict(os.environ, GEMINI_API_KEY="x"), mock.patch("urllib.request.urlopen", fake), \
                mock.patch.object(common.time, "sleep", waits.append), \
                mock.patch.object(common, "MODELS", ["a", "b", "c"]):
            try:
                return common.ask_gemini("t"), used, waits
            except RuntimeError as error:
                return str(error), used, waits

    def test_moves_on_and_waits(self):
        self.assertEqual(self.call(1), ({"ok": True}, ["a", "b"], []))
        answer, used, waits = self.call(7)
        self.assertEqual((answer, len(used), waits), ({"ok": True}, 8, [30, 90]))

    def test_gives_up(self):
        answer, used, _ = self.call(99)
        self.assertIn("Gemini 호출 실패", answer)
        self.assertEqual(len(used), 9)


if __name__ == "__main__":
    unittest.main()
