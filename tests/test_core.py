import unittest
from io import BytesIO
from PIL import Image
from nikonkit.crypto import transform
from nikonkit.firmware import changed_runs, parse, read_package
from nikonkit.resources import scan


class CoreTests(unittest.TestCase):
    def test_xor_roundtrip(self):
        data = bytes(range(256)) * 300
        self.assertEqual(transform(transform(data)), data)

    def test_invalid_package(self):
        with self.assertRaises(ValueError):
            read_package(b"invalid")
        with self.assertRaises(ValueError):
            parse(b"invalid")

    def test_diff(self):
        self.assertEqual(list(changed_runs(b"abcde", b"abXYz")), [(2, 3)])
        self.assertEqual(list(changed_runs(b"abc", b"abc")), [])

    def test_jpeg(self):
        stream = BytesIO()
        Image.new("RGB", (16, 8)).save(stream, format="JPEG")
        jpeg = stream.getvalue()
        [(record, blob)] = list(scan(b"prefix" + jpeg + b"suffix"))
        self.assertEqual((record["offset"], record["width"], record["height"]), (6, 16, 8))
        self.assertEqual(blob, jpeg)

    def test_invalid_jpeg(self):
        self.assertEqual(list(scan(b"\xff\xd8\xffbroken\xff\xd9")), [])
