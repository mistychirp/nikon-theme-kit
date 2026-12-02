"""Experimental offline replacement of one known D5100 JPEG resource.
Does not write an encoded firmware package or support flashing.
"""
import argparse
from binascii import crc_hqx
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from struct import pack

from PIL import Image

from .firmware import read_package
from .xrefs import references

OFFSET = 0x8131EE
LENGTH = 9137
DIMENSIONS = (640, 480)
ORIGINAL_SHA256 = "e27dfb68f4598504e85ee944b2e4f1309506613e956abe3821af545ebf7497b8"


def encode_exact(image: Image.Image, target: int) -> bytes:
    """Encode baseline 4:2:2 JFIF, filling remaining bytes with a COM marker."""
    if image.size != DIMENSIONS:
        raise ValueError(f"expected {DIMENSIONS[0]}x{DIMENSIONS[1]} image")
    rgb = image.convert("RGB")
    for quality in range(95, 4, -1):
        stream = BytesIO()
        rgb.save(stream, format="JPEG", quality=quality, subsampling=1,
                 progressive=False, optimize=False, dpi=(72, 72))
        jpeg = stream.getvalue()
        gap = target - len(jpeg)
        if gap == 0:
            return jpeg
        if not 4 <= gap <= 65537:
            continue
        # Place a legal JPEG comment segment after the initial JFIF APP0.
        if jpeg[:4] != b"\xff\xd8\xff\xe0":
            raise ValueError("unexpected JPEG header")
        end = 4 + int.from_bytes(jpeg[4:6], "big")
        padded = jpeg[:end] + b"\xff\xfe" + pack(">H", gap - 2) + bytes(gap - 4) + jpeg[end:]
        with Image.open(BytesIO(jpeg)) as plain, Image.open(BytesIO(padded)) as filled:
            if plain.tobytes() != filled.tobytes():
                raise ValueError("JPEG comment changed decoded pixels")
        return padded
    raise ValueError("image cannot fit the original resource slot")


def replace_background(component: bytes, image: Image.Image):
    """Return a decoded B component with only the target slot and CRC changed."""
    if len(component) != 0xA80000:
        raise ValueError("unexpected B component length")
    if crc_hqx(component[:-2], 0) != int.from_bytes(component[-2:], "big"):
        raise ValueError("invalid input component CRC")
    end = OFFSET + LENGTH
    old = component[OFFSET:end]
    if sha256(old).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("unknown original resource; refusing replacement")
    hits = references(component, OFFSET, LENGTH)
    if 0x786214 not in hits or any(p < end and p + 8 > OFFSET for p in hits):
        raise ValueError("unexpected resource references")
    jpeg = encode_exact(image, LENGTH)
    with Image.open(BytesIO(jpeg)) as decoded, Image.open(BytesIO(old)) as original:
        decoded.load()
        if decoded.size != original.size or decoded.layer != original.layer or decoded.info.get("progressive"):
            raise ValueError("replacement differs from original JPEG profile")
    body = component[:OFFSET] + jpeg + component[end:-2]
    result = body + pack(">H", crc_hqx(body, 0))
    if len(result) != len(component) or references(result, OFFSET, LENGTH) != hits:
        raise ValueError("unexpected replacement layout")
    return result, jpeg, dict(offset=OFFSET, length=LENGTH, references=hits,
                              original_sha256=ORIGINAL_SHA256,
                              replacement_sha256=sha256(jpeg).hexdigest(),
                              original_crc=component[-2:].hex(), new_crc=result[-2:].hex())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firmware", type=Path)
    parser.add_argument("image", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        _, component = read_package(args.firmware.read_bytes())
        with Image.open(args.image) as image:
            result, jpeg, report = replace_background(component.data, image)
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "component-b.research.bin").write_bytes(result)
        (args.output / "preview.jpg").write_bytes(jpeg)
        (args.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"nikonkit: {error}\n")


if __name__ == "__main__":
    main()
