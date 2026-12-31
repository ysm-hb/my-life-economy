import unittest

from marketing.company.research_desk import channel


class ChannelResearch(unittest.TestCase):
    def test_lists_every_page(self):
        def get(kind, **a):
            if kind == "channels":
                self.assertEqual(a["forHandle"], "@x")
                return {"items": [{"snippet": {"title": "X", "publishedAt": "2026-01-01T00:00:00Z"}, "statistics": {"subscriberCount": "5"}, "contentDetails": {"relatedPlaylists": {"uploads": "U"}}}]}
            if kind == "playlistItems":
                return {"items": [{"contentDetails": {"videoId": "b"}}]} if a.get("pageToken") else {"items": [{"contentDetails": {"videoId": "a"}}], "nextPageToken": "n"}
            return {"items": [{"id": i, "snippet": {"title": i, "publishedAt": "2026-01-02T00:00:00Z"}, "contentDetails": {"duration": "PT1M2S"}, "statistics": {"viewCount": "9"}} for i in a["id"].split(",")]}
        found = channel("@x", get)[0]
        self.assertEqual([(v["id"], v["seconds"], v["views"]) for v in found["videos"]], [("a", 62, 9), ("b", 62, 9)])


if __name__ == "__main__":
    unittest.main()
