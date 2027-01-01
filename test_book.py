import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
from docx import Document
from bookbuilder import blocks, build, word, pdf


class TestBook(unittest.TestCase):
    def test_blocks(self):
        self.assertEqual(list(blocks("# Notes\nA\nB\n> C\n1. D")),
                         [("h1", "Notes"), ("body", "A B"), ("quote", "C"), ("list", "D")])

    def test_docx(self):
        doc = Document(BytesIO(word(blocks("# Snow\n雪 & Ž"))))
        self.assertEqual(doc.paragraphs[1].text, "雪 & Ž")

    def test_pdf(self):
        self.assertTrue(pdf(blocks("# One\nA < B & C")).startswith(b"%PDF-"))

    def test_protect_output(self):
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "notes.md"
            src.write_text("Test")
            target = build(src, "docx")
            before = target.read_bytes()
            with self.assertRaises(FileExistsError):
                build(src, "docx")
            self.assertEqual(target.read_bytes(), before)

    def test_empty(self):
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "notes.md"
            src.touch()
            with self.assertRaises(ValueError):
                build(src, "pdf")
