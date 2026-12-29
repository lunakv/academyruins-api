import os
import unittest
from unittest.mock import MagicMock, Mock, call, patch

import requests

# src.db builds its engine at import time. No database connection is needed here.
with patch.dict(os.environ, DB_USER="test", DB_PASS="test", DB_HOST="localhost", DB_DATABASE="test"):
    from src.scraper import cr_scraper, docs_scraper


class ScrapedLinksTest(unittest.TestCase):
    def test_live_and_pending_downloads_are_not_requested_again(self):
        found = {"mtr": "https://example.org/live.pdf", "jar": "https://example.org/pending.pdf"}
        with (
            patch.object(docs_scraper, "links_service") as links,
            patch.object(requests, "get") as get,
            patch.object(docs_scraper, "notify_new_doc") as announce,
        ):
            links.get_redirect.side_effect = [found["mtr"], None]
            docs_scraper.update_pending_links(Mock(), {"jar": found["jar"]}, found)

        get.assert_not_called()
        links.set_pending_redirect.assert_not_called()
        announce.assert_not_called()

    def test_missing_rules_file_is_not_queued(self):
        link = "https://example.org/rules.txt"
        page = Mock(status_code=200, text=f'<a href="{link}">Rules</a>')
        missing = MagicMock()
        missing.__enter__.return_value.status_code = 404
        with (
            patch.object(cr_scraper, "SessionLocal"),
            patch.object(cr_scraper, "links_service", get_pending_redirect=Mock(return_value=None)) as links,
            patch.object(requests, "get", side_effect=[page, missing]),
            patch.object(cr_scraper, "notify_new_cr") as announce,
            patch("src.scraper.download.notify_scrape_error") as error,
        ):
            cr_scraper.scrape_rules_page()

        links.set_pending_redirect.assert_not_called()
        announce.assert_not_called()
        error.assert_called_once()
        self.assertIn("404", error.call_args.args[0])
        missing.__exit__.assert_called_once()

    def test_failed_download_does_not_block_other_documents(self):
        session = Mock()
        found = {key: f"https://example.org/{key}.pdf" for key in ("ipg", "mtr", "jar")}
        success = MagicMock()
        success.__enter__.return_value.status_code = 200
        with (
            patch.object(docs_scraper, "links_service") as links,
            patch.object(requests, "get", side_effect=[requests.Timeout(), success]) as get,
            patch.object(docs_scraper, "notify_new_doc") as announce,
            patch("src.scraper.download.notify_scrape_error") as error,
        ):
            links.get_redirect.return_value = None
            docs_scraper.update_pending_links(session, {"jar": found["jar"]}, found)

        self.assertEqual(get.call_args_list, [call(found[k], stream=True, timeout=10) for k in ("ipg", "mtr")])
        links.set_pending_redirect.assert_called_once_with(session, "mtr", found["mtr"])
        announce.assert_called_once_with(found["mtr"], "mtr")
        error.assert_called_once()
        self.assertIn(found["ipg"], error.call_args.args[0])
        success.__exit__.assert_called_once()
