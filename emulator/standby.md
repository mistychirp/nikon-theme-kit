# TX19 standby: stage 1 — STBYCR

This incremental patch follows `tx19-scksel.patch` against upstream commit `89ad7354b6d721260b3e999061fefc51f3580ee0` (2.54). It deliberately does not implement standby entry or wake/reset.

## Evidence and reference

D5100 A 1.02, `test_system_halt`: BFC12F2A writes 2 to FF001909, BFC13F76 writes 6 to FF00190B, BFC13F80 writes 3 to FF00190A; WAIT at BFC12F42 is followed by a self-branch at BFC12F46. Existing 2.54 ignores STBYCR MMIO and WAIT sets HALT/DOZE only. The unused setStbycr also entered standby prematurely and its switch lacked breaks.

[Toshiba TMP19A44 rev.1.4 (Japanese, 2013-03-19)](https://toshiba-semicon-storage.com/info/TMP19A44FEXBG_datasheet_ja_20130319.pdf?did=2462&prodName=TMP19A44FEXBG), §§5.3.3, 5.3.6, 5.7.1–5.7.4: STBYCR selects mode; WAIT enters it; Backup SLEEP has CPU clock stopped, wake starts at reset handler and BUPRSTF (RSTFLG bit 3) is set. The document also states interrupt level must exceed mask, so bypassing IL=0 is not a justified hardware fix. Visual PDF rendering was unavailable; text was inspected.

Stage 1 implements big-endian 8/16/32-bit STBYCR MMIO, reserved-bit masking, and separates configuration from entry. No firmware, clock gate or interrupt behavior changed.

## Build and regression

In the existing upstream clone with SCKSEL patch applied:
```sh
cd ~/nikon-emulator-src
git apply --check --ignore-space-change ~/nikon-theme-kit/emulator/tx19-stbycr.patch
git apply --ignore-space-change ~/nikon-theme-kit/emulator/tx19-stbycr.patch
cd Java/Emulator
nix shell nixpkgs#jdk17 nixpkgs#ant nixpkgs#unzip
ant -Djava-level=1.8 dist
mkdir -p ant_build/regression
javac -cp 'ant_build/classes:lib/*' -d ant_build/regression ~/nikon-theme-kit/emulator/tests/TxStandbyRegisterTest.java
java -cp 'ant_build/regression:ant_build/classes:lib/*' TxStandbyRegisterTest
unzip ant_build/dist/NikonEmulator-2.54.zip -d ~/nikon-emulator-standby
cd ~/nikon-emulator-standby
env JAVA_TOOL_OPTIONS="-Dsun.java2d.uiScale=2" bash startEmulator.sh
```

Fresh run with stock A/B, power switch OFF, sync enabled. TX19 breakpoint BFC12F42 (before WAIT). Watch FF001908 (expected 00020306 if the observed sequence executes), FF001904 and FF00191C. CPU must still be RUN. Do not edit register values. Existing WAIT behavior after that point is intentionally unchanged. Record the values and the INT0 handler disassembly if available.

Next stage: implement standby entry at WAIT, CPU clock gating and backup reset, including retained CG/backup RAM, reset flags, port state, and wake-event routing; investigate IL=0 and the actual firmware reset path before changing interrupt acceptance.

Patch generated against exact pinned source with the first patch accounted for; Java build and regression execution not yet performed.
