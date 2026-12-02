# D5100 1.02: JPEG reference candidates

Observed in decoded `b640101b.bin` (B 1.01). All offsets below are relative to the start of this component, not the encoded package.

## Address and length

An exact byte search for each carved JPEG's `>II` pair (`offset + 0x40000`, `length`) finds 433 candidate references to 350 of 388 JPEGs, in both the stock and previously patched packages studied. This is evidence for an address bias of 0x40000, not proof of the complete runtime memory map. JPEG carving may miss resources.

A particularly strong example is a contiguous array of 16 eight-byte entries at 0x7861D4 through 0x78624C inclusive. Fifteen entries point to 640x480 or 480x640 images; one points to a 96x96 image. The array is followed by JPEG data at 0x786254. Three of the landscape assets:

| Entry | Address | JPEG offset | Length (bytes) |
| --- | --- | --- | ---: |
| 0x78620C | 0x85559F | 0x81559F | 10711 |
| 0x786214 | 0x8531EE | 0x8131EE | 9137 |
| 0x78621C | 0x8508C4 | 0x8108C4 | 10538 |

Other candidate arrays include 54 consecutive pairs starting at 0x785B74, 0x785D94 and 0x785FB4. A separate region starting at 0x352FC0 contains examples of 16-byte records with two additional big-endian words matching JPEG width and height (58,56). These are observations, not fully decoded table schemas.

## Implications

Images are often packed back-to-back. Do not overwrite neighboring bytes, assume free space, or assume a single reference per image. A first experiment should preserve the original dimensions, address and occupied length; validate the JPEG and all container checksums, and verify that no other bytes change unexpectedly. Runtime decoder compatibility, renderer behavior, relocation, and hardware recovery remain unverified. No flashable package is produced by this research.

## Reproduction

`mkdir -p output`

`python -m nikonkit.cli xrefs firmware/D5100_0102.bin > output/xrefs.json`

The manifest reports all exact pair matches, including possible coincidental matches. No claims are made about the 38 unmatched JPEGs or non-JPEG resources.
