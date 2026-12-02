import unittest
from io import BytesIO

from PIL import Image

from nikonkit.patcher import DIMENSIONS, LENGTH, encode_exact, replace_background


class PatcherTests(unittest.TestCase):
    def test_exact_jpeg(self):
        jpeg = encode_exact(Image.new("RGB", DIMENSIONS, "#202020"), LENGTH)
        self.assertEqual(len(jpeg), LENGTH)
        self.assertEqual(jpeg[-2:], b"\xff\xd9")
        with Image.open(BytesIO(jpeg)) as image:
            self.assertEqual(image.size, DIMENSIONS)
            self.assertEqual(image.layer, [(1, 2, 1, 0), (2, 1, 1, 1), (3, 1, 1, 1)])
            image.load()
            self.assertFalse(image.info.get("progressive"))

    def test_wrong_dimensions(self):
        with self.assertRaises(ValueError):
            encode_exact(Image.new("RGB", (1, 1)), LENGTH)

    def test_too_small_slot(self):
        with self.assertRaises(ValueError):
            encode_exact(Image.new("RGB", DIMENSIONS), 100)

    def test_bad_component(self):
        with self.assertRaises(ValueError):
            replace_background(b"invalid", Image.new("RGB", DIMENSIONS))
