import tempfile
import unittest
from pathlib import Path

from automation import load_records, parse_bool


class InputLoaderTests(unittest.TestCase):
    def test_parse_bool_values(self):
        self.assertTrue(parse_bool("true"))
        self.assertTrue(parse_bool("YES"))
        self.assertFalse(parse_bool("false"))
        self.assertFalse(parse_bool("0"))

    def test_load_json_records(self):
        project = Path(__file__).resolve().parents[1]
        records = load_records(project / "data" / "registrations.json")
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["record_id"], "REG001")
        self.assertIs(records[0]["agree_terms"], True)

    def test_load_csv_records(self):
        project = Path(__file__).resolve().parents[1]
        records = load_records(project / "data" / "registrations.csv")
        self.assertEqual(len(records), 2)
        self.assertEqual(records[1]["course"], "Java")

    def test_reject_unsupported_extension(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "records.txt"
            path.write_text("not supported", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_records(path)


if __name__ == "__main__":
    unittest.main()
