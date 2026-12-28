import tempfile
import unittest
from pathlib import Path

from tabular import Workbook, date, export, generate, load_workbook


class Files(unittest.TestCase):
    def test_csv_to_excel(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.csv", Path(tmp) / "b.xlsx"
            a.write_text(
                "id,date,name\n12,2024-01-01,예시\n000000012,2024-01-02,예시",
                encoding="cp949",
            )
            export(a, b, encoding="cp949")
            book = load_workbook(b)
            self.assertEqual(book.active["B2"].value, book.active["B3"].value)
            self.assertEqual(book.active.max_column, 4)
            book.close()
            with self.assertRaises(FileExistsError):
                export(a, b, encoding="cp949")

    def test_excel_to_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.xlsx", Path(tmp) / "b.csv"
            book = Workbook()
            for row in [["Title"], ["id", "date"], [12, date(2024, 2, 29)]]:
                book.active.append(row)
            book.save(a)
            export(a, b, header=2, shift_days=1)
            self.assertIn(
                "STUDY-0001,2024-03-01,mapped", b.read_text(encoding="utf-8-sig")
            )

    def test_distinct(self):
        self.assertEqual(len(generate([{"id": i} for i in ("1", "01", "2", None)])), 2)
