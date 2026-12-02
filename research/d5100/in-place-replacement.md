# Offline resource replacement experiment

The experimental patcher is deliberately limited to the known dark landscape background in D5100 1.02 B firmware: offset 0x8131EE, length 9137 bytes, 640x480, baseline JPEG, 4:2:2 sampling. The original JPEG SHA-256 and expected reference at 0x786214 are checked.

The encoder uses Pillow to produce baseline JPEG data and a legal COM segment after APP0 to fill the slot exactly. It tries quality 95 down to 5 without changing dimensions. The comment is checked not to alter decoded pixels in Pillow.

## Reproduce

From the repository root in the development shell, with your own firmware in firmware/:

```sh
mkdir -p output
python -c 'from PIL import Image; Image.new("RGB", (640,480), "#202020").save("output/test-background.png")'
python -m nikonkit.patcher firmware/D5100_0102.bin output/test-background.png --output output/experiment
python -m unittest discover -s tests -v
```

The output directory must not exist. The program writes a decoded B-component research binary, JPEG preview and JSON report. It does NOT generate an encoded firmware update. Do not copy the research binary to the camera or attempt to flash it.

## Results

The solid #202020 test image was applied offline to both supplied packages (stock and already patched). In each case all bytes outside the selected JPEG slot and trailing component CRC remained identical; the inventory retained all 388 JPEG offsets and lengths and all 433 exact address/length references. CRC-16 of each modified B component was verified. The 11 synthetic unit tests passed.

Limitations: Pillow compatibility does not prove that Nikon's embedded decoder accepts the COM segment, JPEG quantization/Huffman tables, or new pixel data. No emulator or hardware tests have been performed. The tool currently supports only this exact known resource, not arbitrary resources. The complete container metadata and runtime checks remain to be investigated. Package generation is intentionally out of scope.
