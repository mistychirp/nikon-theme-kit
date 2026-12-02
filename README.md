# Nikon Theme Kit

Experimental tools for exploring Nikon DSLR firmware and, eventually, building custom UI themes.

**v0.1.0 — read-only research.** Currently targets the Nikon D5100 1.02 package layout (A 1.02 / B 1.01). No firmware writer or flashing support yet. Successful CRC verification does not imply a package is safe to flash.

## Getting started

On NixOS or a system with Nix flakes:

```sh
nix develop
python -m nikonkit.cli --help
```

Alternatively, use Python 3.10+ and a virtual environment:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e .
nikonkit --help
```

## Usage

Place your own firmware in the ignored `firmware/` directory. Output directories must not already exist.

```sh
nikonkit inspect firmware/D5100_0102.bin
nikonkit verify firmware/D5100_0102.bin
nikonkit unpack firmware/D5100_0102.bin --output output/unpacked
nikonkit extract firmware/D5100_0102.bin --output output/jpeg
nikonkit diff firmware/D5100_0102.bin firmware/patched_D5100_0102.bin
mkdir -p output
nikonkit xrefs firmware/D5100_0102.bin > output/xrefs.json
python -m unittest discover -s tests -v
```

In the Nix shell, use `python -m nikonkit.cli` in place of `nikonkit`.

- Inspect and verify check the supported component layout and both component CRC-16 values, not all package metadata.
- Extract finds JPEG signatures in the decoded B component, validates candidates with Pillow, and writes a JSON manifest with component-relative offsets, lengths, dimensions and SHA-256 hashes.
- Diff reports contiguous changed ranges in the original encoded files.
- Xrefs searches for exact big-endian address/length pairs with a 0x40000 address bias. See [research notes](research/d5100/jpeg-references.md).
- JPEG carving and cross-reference searches are not authoritative resource table parsers; they can miss assets or produce false positives.

## Roadmap

1. Read-only inspection and asset extraction.
2. Identify resource descriptors and pointer/length semantics.
3. Build a constrained resource replacement and package validation pipeline.
4. Test with an emulator before considering hardware.

No Nikon firmware or extracted proprietary graphics are distributed here. Users must provide their own files. Do not commit generated assets. This is an independent research project, not affiliated with Nikon.

## Acknowledgements

The package format and XOR mask research build on [Simeon Pilgrim and Nikon Hacker's Nikon Firmware Tools](https://github.com/simeonpilgrim/nikon-firmware-tools). This project uses its own Python implementation. See upstream `firmware decode/firmware decode/Firmware.cs` for historical reference.
