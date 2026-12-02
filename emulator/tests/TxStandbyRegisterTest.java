import com.nikonhacker.disassembly.tx.TxCPUState;
import com.nikonhacker.emu.MasterClock;
import com.nikonhacker.emu.Platform;
import com.nikonhacker.emu.memory.DebuggableMemory;
import com.nikonhacker.emu.memory.listener.tx.TxIoListener;
import com.nikonhacker.emu.peripherials.clock.tx.TxClockGenerator;

public final class TxStandbyRegisterTest {
    private static final int STBYCR = 0xFF001908;
    private static final DebuggableMemory.AccessSource CODE = DebuggableMemory.AccessSource.CODE;

    private static void eq(int expected, int actual, String label) {
        if (expected != actual) {
            throw new AssertionError(label + ": expected 0x" +
                    Integer.toHexString(expected) + ", got 0x" + Integer.toHexString(actual));
        }
    }

    public static void main(String[] args) {
        Platform p = new Platform(new MasterClock());
        TxCPUState cpu = new TxCPUState();
        p.setCpuState(cpu);
        TxClockGenerator clock = new TxClockGenerator();
        p.setClockGenerator(clock);
        clock.setPlatform(p);
        TxIoListener io = new TxIoListener(p, true);
        byte[] page = new byte[65536];

        eq(0x00000103, io.onLoadData32(page, STBYCR, 0, CODE), "reset");
        int initialHz = clock.getfCpuHz();

        // Observed big-endian byte writes in D5100 A 1.02.
        io.onStore8(page, STBYCR + 1, (byte)2, CODE);
        io.onStore8(page, STBYCR + 3, (byte)6, CODE);
        io.onStore8(page, STBYCR + 2, (byte)3, CODE);
        eq(0x00020306, io.onLoadData32(page, STBYCR, 0, CODE), "firmware sequence");
        eq(2, io.onLoadData8(page, STBYCR + 1, (byte)0, CODE), "STBYCR2");
        eq(3, io.onLoadData8(page, STBYCR + 2, (byte)0, CODE), "STBYCR1");
        eq(6, io.onLoadData8(page, STBYCR + 3, (byte)0, CODE), "STBYCR0");
        eq(0x0002, io.onLoadData16(page, STBYCR, 0, CODE), "high halfword");
        eq(0x0306, io.onLoadData16(page, STBYCR + 2, 0, CODE), "low halfword");

        io.onStore16(page, STBYCR + 2, 0xFF05, CODE);
        eq(0x00020305, clock.getStbycr(), "masked halfword");
        io.onStore8(page, STBYCR, (byte)0xFF, CODE);
        eq(0x00020305, clock.getStbycr(), "reserved byte");
        io.onStore32(page, STBYCR, 0xFFFFFFFF, CODE);
        eq(0x00030307, clock.getStbycr(), "reserved bits");
        if (cpu.getPowerMode() != TxCPUState.PowerMode.RUN)
            throw new AssertionError("STBYCR write must not enter standby");
        eq(initialHz, clock.getfCpuHz(), "clock unchanged before WAIT");
        System.out.println("TX19 STBYCR register regression: PASS");
    }
}
