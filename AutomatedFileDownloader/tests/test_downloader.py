
import unittest
import requests

from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer

import downloader
from test_server import CustomHandler, create_sample_files


class DownloaderTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        create_sample_files()

        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            CustomHandler
        )

        cls.port = cls.server.server_address[1]

        cls.thread = Thread(
            target=cls.server.serve_forever,
            daemon=True
        )

        cls.thread.start()

        cls.session = requests.Session()

    @classmethod
    def tearDownClass(cls):
        cls.session.close()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.test_file = downloader.DOWNLOAD_DIR / "test_file.txt"

        if self.test_file.exists():
            self.test_file.unlink()

    def test_valid_url(self):
        self.assertTrue(
            downloader.validate_url(
                "https://example.com/file.pdf"
            )
        )

    def test_invalid_url(self):
        self.assertFalse(
            downloader.validate_url("invalid-url")
        )

    def test_filename_generation(self):
        filename = downloader.generate_filename(
            "https://example.com/report",
            None,
            "application/pdf"
        )

        self.assertEqual(filename, "report.pdf")

    def test_successful_download(self):

        url = (
            f"http://127.0.0.1:{self.port}/sample.txt"
        )

        result = downloader.download_file(
            self.session,
            url,
            "test_file.txt"
        )

        self.assertEqual(result["status"], "SUCCESS")
        self.assertTrue(self.test_file.exists())
        self.assertGreater(result["size"], 0)

    def test_duplicate_file_skip(self):

        url = (
            f"http://127.0.0.1:{self.port}/sample.txt"
        )

        first = downloader.download_file(
            self.session,
            url,
            "test_file.txt"
        )

        second = downloader.download_file(
            self.session,
            url,
            "test_file.txt"
        )

        self.assertEqual(first["status"], "SUCCESS")

        self.assertEqual(
            second["status"],
            "SKIPPED_ALREADY_EXISTS"
        )

    def test_failed_download(self):

        url = (
            f"http://127.0.0.1:{self.port}/missing.pdf"
        )

        with self.assertRaises(requests.HTTPError):
            downloader.download_file(
                self.session,
                url
            )


if __name__ == "__main__":
    unittest.main()
