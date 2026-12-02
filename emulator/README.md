# Experimental TX19 clock-selection fix

Upstream baseline: [89ad7354b6d721260b3e999061fefc51f3580ee0](https://github.com/simeonpilgrim/nikon-firmware-tools/commit/89ad7354b6d721260b3e999061fefc51f3580ee0), whose Ant build identifies the emulator as 2.54. The observed runtime was released version 2.45 with original Nikon D5100 A 1.02 and B 1.01 firmware.

## Evidence

TX19 reached BFC13F58 at cycle 26248177, immediately before writing 0x28 to OSCCR0 (FF001907). In the unmodified run it stalled at BFC13F5C (26248178 cycles). Changing virtual r2 from 0x28 to 0x2C before the store allowed the breakpoint at BFC13F5C to fire. On further execution it stalled at BFC13F66 (26248181 cycles), immediately after writing 0x12 to OSCCR1 (FF001906), disabling XEN while enabling XTEN. The original run logged an unsupported 32-bit store of 2 to SCKSEL (FF001910) at BFC13F4E.

Upstream TxIoListener declares REGISTER_SCKSEL but has no corresponding cases. TxClockGenerator already implements getCksel/setCksel and frequency recalculation. The patch forwards only 32-bit reads/writes; byte/halfword access and other incomplete peripherals remain out of scope.

## Build and test

Clone upstream separately; leave the existing release and stock firmware untouched.

```sh
git clone https://github.com/simeonpilgrim/nikon-firmware-tools.git ~/nikon-emulator-src
cd ~/nikon-emulator-src
git checkout --detach 89ad7354b6d721260b3e999061fefc51f3580ee0
git apply --check --ignore-space-change ~/nikon-theme-kit/emulator/tx19-scksel.patch
git apply --ignore-space-change ~/nikon-theme-kit/emulator/tx19-scksel.patch
cd Java/Emulator
nix shell nixpkgs#jdk17 nixpkgs#ant nixpkgs#unzip
ant -Djava-level=1.8 dist
unzip ant_build/dist/NikonEmulator-2.54.zip -d ~/nikon-emulator-fixed
cd ~/nikon-emulator-fixed
env JAVA_TOOL_OPTIONS="-Dsun.java2d.uiScale=2" bash startEmulator.sh
```

With a fresh session, load the original A and B components, enable sync, add a TX19 breakpoint at BFC13F8C and run Debug TX19. No manual register edits. If the breakpoint is hit, the function has progressed past the observed stalls. Record cycle count, PC and console errors. Further boot and UI behavior are unverified.

The proposed change was checked against the pinned source text, but a full local clone/build was blocked by network access. No hardware testing, no firmware modification and no claim of successful full-camera boot.
