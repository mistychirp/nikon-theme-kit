# TX19 standby: SCKSEL access-width follow-up

Stage 2 firmware observation: breakpoint BFC12F46 at 73189752 cycles, power mode BACKUP_SLEEP, exactly one cycle after WAIT. Actual clock gating and regression harness results have not been independently measured.

The D5100 reset_or_nmi routine writes OSCCR0=24h at BFC0052C, OSCCR1=03h at BFC00538 and SCKSEL=0 using a byte store at FF001913 (BFC00544). Our initial SCKSEL patch handled only word access. This follow-up adds aligned byte/halfword access, ignores reserved upper bytes and keeps the existing clock-generator semantics (instantaneous switching).

Apply after tx19-scksel.patch and tx19-stbycr.patch; compatible in source with tx19-backup-sleep-entry.patch which touches other files. Build/test using the existing Ant and regression harness commands. Run TxSckselAccessTest. No Java compilation or runtime test has been done here.

Wake source diagnosis still unresolved: D5100 sub_bfc131b4_ explicitly masks the INT6 section of IMC02 while enabling its CG configuration; no equivalent INT0 write is present in that function. Toshiba TMP19A44 rev.1.4 section 5.7.4 requires interrupt priority greater than mask; section 6.6.3.1 defines CG edge modes. We must not bypass interrupt priority globally. PA0 is wired to power but the emulator implements INT0 as alternate pin function 1. Inspect PACR/PAFC1/PAFC2/PAFC3/PIE and IMC00/IMCGA at WAIT. Confirm actual pending wake sources and trace the code that configured IMC00 before introducing automatic backup reset. Do not edit register values or wake the intermediate build.

Reset handler begins at BFC00000, then BFC00500. Hardware initialization continues through BFC009A4 and BFC14180; reset reason handling still needs to be located. No firmware copied or modified.
