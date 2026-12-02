import com.nikonhacker.disassembly.OutputOption;
import com.nikonhacker.disassembly.tx.TxCPUState;
import com.nikonhacker.emu.MasterClock;
import com.nikonhacker.emu.Platform;
import com.nikonhacker.emu.TxEmulator;
import com.nikonhacker.emu.memory.DebuggableMemory;
import com.nikonhacker.emu.peripherials.clock.tx.TxClockGenerator;
import com.nikonhacker.emu.peripherials.interruptController.tx.TxInterruptController;
import java.util.EnumSet;

public final class TxBackupSleepEntryTest {
    private static void check(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
    }

    public static void main(String[] args) throws Exception {
        Platform p = new Platform(new MasterClock());
        TxCPUState cpu = new TxCPUState(0x1001);
        p.setCpuState(cpu);
        DebuggableMemory mem = new DebuggableMemory(false);
        p.setMemory(mem);
        p.setInterruptController(new TxInterruptController(p));
        TxClockGenerator clock = new TxClockGenerator();
        p.setClockGenerator(clock);
        clock.setPlatform(p);
        TxEmulator emu = new TxEmulator(p);
        emu.setContextFromPlatform(p);
        emu.setOutputOptions(EnumSet.noneOf(OutputOption.class));

        // Actual extended 16-bit WAIT opcode from D5100.
        mem.store16(0x1000, 0xF200);
        mem.store16(0x1002, 0xE800);
        mem.store16(0x1004, 0x6A12); // li r2, 0x12: must not execute asleep

        clock.setCksel(2);
        clock.setOsccr(0x1228);
        clock.setStbycr(0x00020306);
        check(cpu.getPowerMode() == TxCPUState.PowerMode.RUN, "RUN before WAIT");
        check(emu.getFrequencyHz() > 0, "CPU clock before WAIT");
        int fs = clock.getFsHz();
        check(fs > 0, "low-speed oscillator");
        long before = emu.getTotalCycles();
        emu.onClockTick();
        check(cpu.getPowerMode() == TxCPUState.PowerMode.BACKUP_SLEEP, "WAIT enters BACKUP_SLEEP");
        check((cpu.getPc() & ~1) == 0x1004, "PC after WAIT");
        check(emu.getTotalCycles() == before + 1, "WAIT executed once");
        check(emu.getFrequencyHz() == 0, "CPU clock gated");
        check(clock.getFsHz() == fs, "low-speed oscillator retained");
        emu.onClockTick();
        check((cpu.getPc() & ~1) == 0x1004, "no instruction after WAIT");
        check(emu.getTotalCycles() == before + 1, "no CPU cycles while asleep");
        check(cpu.getReg(2) == 0, "following instruction did not execute");
        System.out.println("TX19 Backup SLEEP entry regression: PASS");
    }
}
