import tempfile
import unittest
from pathlib import Path

from demos.safe_sync import read_rows, sync, write_rows


class SafeSyncTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.sheet, self.db = Path(folder.name, "s.csv"), Path(folder.name, "d.db")
        write_rows(self.sheet, [{"id": "", "item": "A", "status": "New"}])

    def test_adds_updates_and_repeats_safely(self):
        self.assertEqual(sync(self.sheet, self.db), (1, 0))
        rows = read_rows(self.sheet)
        rows[0]["status"] = "Done"
        write_rows(self.sheet, rows)
        self.assertEqual(sync(self.sheet, self.db), (0, 1))
        self.assertEqual(sync(self.sheet, self.db), (0, 0))

    def test_every_failure_restores_both_sides(self):
        before = self.sheet.read_bytes()
        for step in ("write", "check", "commit"):
            with self.subTest(step=step):
                with self.assertRaises(Exception):
                    sync(self.sheet, self.db, fail_at=step)
                self.assertEqual(self.sheet.read_bytes(), before)
        self.assertEqual(sync(self.sheet, self.db), (1, 0))
        self.assertEqual(read_rows(self.sheet)[0]["id"], "1")

    def test_unknown_id_stops_the_sync(self):
        write_rows(self.sheet, [{"id": "9", "item": "A", "status": "New"}])
        with self.assertRaises(ValueError):
            sync(self.sheet, self.db)
