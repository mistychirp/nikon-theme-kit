"""Strict layout checks for the two-component D5100 1.02 package."""
from dataclasses import dataclass
from hashlib import sha256
from binascii import crc_hqx
from struct import unpack_from
from .crypto import transform

LAYOUT = (("a640m010201.bin", 0x70, 0xC0002),
          ("b640101b.bin", 0xC0072, 0xA80000))
SIZE = 0xB40082

@dataclass(frozen=True)
class Component:
    name: str
    offset: int
    data: bytes

    @property
    def crc(self):
        return int.from_bytes(self.data[-2:], "big")

    def describe(self):
        return dict(name=self.name, offset=self.offset, size=len(self.data),
                    crc16=f"{self.crc:04x}", sha256=sha256(self.data).hexdigest())


def parse(decoded: bytes) -> tuple[Component, ...]:
    if len(decoded) != SIZE or unpack_from(">II", decoded, 32) != (2, 0x70):
        raise ValueError("unsupported package size or header")
    components = []
    for i, (name, offset, size) in enumerate(LAYOUT):
        entry = unpack_from(">16sII", decoded, 48 + i * 32)
        if entry != (name.encode().ljust(16, b"\0"), offset, size):
            raise ValueError("unsupported component layout")
        component = Component(name, offset, decoded[offset:offset + size])
        if crc_hqx(component.data[:-2], 0) != component.crc:
            raise ValueError(f"CRC mismatch: {name}")
        components.append(component)
    return tuple(components)


def read_package(raw: bytes) -> tuple[Component, ...]:
    if len(raw) != SIZE:
        raise ValueError("unsupported package size")
    return parse(transform(raw))


def changed_runs(before: bytes, after: bytes):
    if len(before) != len(after):
        raise ValueError("different lengths")
    start = None
    for i, (a, b) in enumerate(zip(before, after)):
        if a != b and start is None:
            start = i
        elif a == b and start is not None:
            yield start, i - start
            start = None
    if start is not None:
        yield start, len(before) - start
