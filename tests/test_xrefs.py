import unittest
from io import BytesIO
from struct import pack
from PIL import Image
from nikonkit.xrefs import BIAS, inventory, references


class ReferenceTests(unittest.TestCase):
    def test_duplicates_and_nonmatches(self):
        stream = BytesIO()
        Image.new("RGB", (16, 8)).save(stream, format="JPEG")
        jpeg = stream.getvalue()
        offset = 32
        pair = pack(">II", offset + BIAS, len(jpeg))
        wrong = pack(">II", offset + BIAS, len(jpeg) + 1)
        data = pair + wrong + pair + b"\0" * 8 + jpeg
        result = inventory(data)
        self.assertEqual(result["candidates"], 1)
        self.assertEqual(result["reference_count"], 2)
        self.assertEqual(result["resources"][0]["references"], [0, 16])

    def test_invalid_span(self):
        with self.assertRaises(ValueError):
            references(b"x", 0, 2)
