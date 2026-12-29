from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import struct

from scenet_cbz import build

SOURCE = Path(__file__).with_name("example.scene.yaml")


class Tests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.out = Path(d.name) / "book.cbz"

    def test_pages(self):
        build(SOURCE, self.out, "AM", "01", "en")
        with ZipFile(self.out) as z:
            self.assertEqual(z.namelist(), ["0001.png", "0002.png", "ComicInfo.xml"])
            self.assertNotEqual(z.read("0001.png"), z.read("0002.png"))
            for page in z.namelist()[:2]:
                self.assertEqual(struct.unpack(">II",z.read(page)[16:24]), (800,1200))
            root = ET.fromstring(z.read("ComicInfo.xml"))
            self.assertEqual({x.tag:x.text for x in root}, dict(Title="Morning & Evening",
                Series="AM", Number="01", Writer="Lin", Penciller="Jo", PageCount="2",
                LanguageISO="en", Manga="YesAndRightToLeft"))

    def test_repeat(self):
        other = self.out.with_name("copy.cbz")
        build(SOURCE, self.out)
        build(SOURCE, other)
        self.assertEqual(self.out.read_bytes(), other.read_bytes())

    def test_existing(self):
        self.out.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            build(SOURCE, self.out)
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_no_pages(self):
        src = self.out.with_suffix(".scene.yaml")
        src.write_text("cast: {a: {reference: alice}}",encoding="utf8")
        with self.assertRaises(ValueError):
            build(src,self.out)
        self.assertFalse(self.out.exists())
