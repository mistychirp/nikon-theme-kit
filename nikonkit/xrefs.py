"""Read-only search for D5100 B-component JPEG address/length pairs."""
from struct import pack
from .resources import scan

BIAS = 0x40000


def references(data: bytes, offset: int, length: int) -> list[int]:
    """Find exact, aligned or unaligned big-endian address/length pairs."""
    if offset < 0 or length <= 0 or offset + length > len(data):
        raise ValueError("resource outside component")
    needle = pack(">II", offset + BIAS, length)
    hits = []
    cursor = 0
    while (pos := data.find(needle, cursor)) != -1:
        hits.append(pos)
        cursor = pos + 1
    return hits


def inventory(data: bytes):
    records = []
    for record, _ in scan(data):
        offset, length = record["offset"], record["length"]
        records.append(dict(record, address=offset + BIAS,
                            references=references(data, offset, length)))
    return dict(address_bias=BIAS, candidates=len(records),
                referenced=sum(bool(r["references"]) for r in records),
                reference_count=sum(len(r["references"]) for r in records),
                resources=records)
