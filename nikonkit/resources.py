"""JPEG signature carving, not a resource directory parser."""
from hashlib import sha256
from io import BytesIO
import json
from PIL import Image


def scan(data: bytes):
    cursor = 0
    while (start := data.find(b"\xff\xd8\xff", cursor)) != -1:
        cursor = start + 3
        end = data.find(b"\xff\xd9", cursor)
        if end == -1:
            break
        blob = data[start:end + 2]
        try:
            with Image.open(BytesIO(blob)) as image:
                if image.format != "JPEG":
                    continue
                image.load()
                width, height = image.size
        except (OSError, ValueError, Image.DecompressionBombError):
            continue
        yield dict(file=f"{start:08x}_{width}x{height}.jpg", offset=start,
                   length=len(blob), width=width, height=height,
                   sha256=sha256(blob).hexdigest()), blob


def extract(data, output):
    output.mkdir(parents=True, exist_ok=False)
    manifest = []
    for record, blob in scan(data):
        (output / record["file"]).write_bytes(blob)
        manifest.append(record)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return len(manifest)
