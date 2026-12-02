# TX19 standby: stage 2 — entering Backup SLEEP

Prerequisites: upstream pinned at 89ad7354b6d721260b3e999061fefc51f3580ee0, tx19-scksel.patch and tx19-stbycr.patch applied.

Observed stage 1 validation on D5100 original A/B: breakpoint BFC12F42, PC BFC12F42, mode RUN, STBYCR=00020306, SCKSEL=00000003, OSCCR=00001228, RSTFLG=00000000. TX19 cycle count 73189751. The standalone register test result was not supplied.

Toshiba TMP19A44 rev.1.4 §5.7.1 table 5-3/standby selection and §5.7.2 table 5-4: STBYCR0=6 with RP=0 selects Backup SLEEP on WAIT; CPU receives no clock but fs remains active. §5.7.4: wake enters reset handler, not the instruction following WAIT. Source: https://toshiba-semicon-storage.com/info/TMP19A44FEXBG_datasheet_ja_20130319.pdf?did=2462&prodName=TMP19A44FEXBG (PDF pages 44–46). Extracted text reviewed; page rendering failed.

Stage 2 promotes the existing core HALT result of WAIT to BACKUP_SLEEP if selected; gates the CPU clock, requests rescheduling, and guards against stale clock ticks. Other standby modes remain unchanged. No wake/reset implementation, no peripheral power-domain reset, no firmware edits. Do not try to wake the CPU in this intermediate build: the old interrupt controller still has incomplete wake behavior.

```sh
cd ~/nikon-emulator-src
git apply --check --ignore-space-change ~/nikon-theme-kit/emulator/tx19-backup-sleep-entry.patch
git apply --ignore-space-change ~/nikon-theme-kit/emulator/tx19-backup-sleep-entry.patch
cd Java/Emulator
ant -Djava-level=1.8 dist
mkdir -p ant_build/regression
javac -cp 'ant_build/classes:lib/*' -d ant_build/regression ~/nikon-theme-kit/emulator/tests/TxStandbyRegisterTest.java ~/nikon-theme-kit/emulator/tests/TxBackupSleepEntryTest.java
java -cp 'ant_build/regression:ant_build/classes:lib/*' TxStandbyRegisterTest
java -cp 'ant_build/regression:ant_build/classes:lib/*' TxBackupSleepEntryTest
unzip ant_build/dist/NikonEmulator-2.54.zip -d ~/nikon-emulator-backup-entry
cd ~/nikon-emulator-backup-entry
env JAVA_TOOL_OPTIONS="-Dsun.java2d.uiScale=2" bash startEmulator.sh
```

Fresh original A/B session, switch OFF, sync enabled, TX19 debug breakpoint BFC12F46 (immediately after WAIT). Expected BACKUP_SLEEP, PC BFC12F46, STBYCR=00020306 and low-speed oscillator retained. Do not resume or request an interrupt yet. In the harness an actual WAIT opcode is executed and a subsequent direct clock tick is checked not to execute the following instruction.

Build and harness execution unverified; patch anchors checked against source with stage 1 accounted for. Next stage must model wake routing, reset flags, clock reinitialization and retained hardware state before attempting normal camera power-on.
