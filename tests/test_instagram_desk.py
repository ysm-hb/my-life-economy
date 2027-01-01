import unittest

from marketing.company.instagram_desk import account


class InstagramDesk(unittest.TestCase):
    def test_reads_every_page(self):
        asked = []

        def get(path, **q):
            if path == "me/accounts":
                return {"data": [{"id": "1"}, {"id": "2", "instagram_business_account": {"id": "77"}}]}
            asked.append((path, q["fields"]))
            last = ".after(NEXT)" in q["fields"]
            return {"business_discovery": {"username": "maker", "followers_count": 5, "media_count": 2, "media": {
                "data": [{"permalink": "b" if last else "a", "media_product_type": "REELS", "view_count": 9}],
                "paging": {"cursors": {} if last else {"after": "NEXT"}}}}}

        found = account("@maker", get)
        self.assertEqual([m["link"] for m in found["media"]], ["a", "b"])
        self.assertEqual({p for p, _ in asked}, {"77"})

    def test_rejects_odd_names(self):
        for name in ("a){id}", "", "a b"):
            with self.assertRaises(ValueError):
                account(name, lambda *a, **k: self.fail("묻지 말아야 한다"))
