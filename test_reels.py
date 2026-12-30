import tempfile
import unittest
from unittest.mock import patch, MagicMock
import reels as r


class ReelTest(unittest.TestCase):
    def test_daily(self):
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(
                r, STATE=r.Path(tmp), VIDEO=r.Path(tmp)/"video", drive=MagicMock(),
                videos=MagicMock()), patch.dict(r.os.environ, GITHUB_RUN_ID="1",
                GITHUB_RUN_ATTEMPT="1", GITHUB_OUTPUT=tmp+"/out", POST_DATE="",
                INSTAGRAM_TOKEN_INITIAL="mock"), patch.object(r.ig, "account_id", return_value="123"), \
                patch.object(r.ig, "graph") as graph, patch.object(r.ig, "await_ready"), \
                patch.object(r.requests, "post") as post:
            r.videos.return_value = []
            r.main("prepare")
            self.assertFalse((r.STATE/"out").exists())
            client = r.drive.return_value
            download = client.get.return_value.__enter__.return_value
            download.status_code = 200
            download.iter_content.return_value = [b"abc"]
            r.videos.return_value = [{"id": "one", "size": "3"}]
            r.main("prepare")
            self.assertIn("should_post=true\n", (r.STATE/"out").read_text())
            r.main("prepare")
            self.assertEqual(client.get.call_count, 1)
            with patch.dict(r.os.environ, GITHUB_RUN_ATTEMPT="2"):
                self.assertRaises(RuntimeError, r.main, "publish")
            graph.side_effect = [{"id": "123"}, {"id": "456"}]
            r.main("publish")
            r.main("publish")
            self.assertEqual(graph.call_count, 2)
            self.assertEqual(graph.call_args_list[0].kwargs["data"]["media_type"], "REELS")
            post.assert_called_once()
            self.assertIsNone(r.select(client))
            r.videos.return_value = [{"id": "copy", "size": "3"}]
            self.assertIsNone(r.select(client))
