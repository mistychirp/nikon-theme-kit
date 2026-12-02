import com.nikonhacker.disassembly.tx.TxCPUState;
import com.nikonhacker.emu.MasterClock;
import com.nikonhacker.emu.Platform;
import com.nikonhacker.emu.memory.DebuggableMemory;
import com.nikonhacker.emu.memory.listener.tx.TxIoListener;
import com.nikonhacker.emu.peripherials.clock.tx.TxClockGenerator;

public final class TxSckselAccessTest {
    private static final int SCKSEL = 0xFF001910;
    private static final DebuggableMemory.AccessSource CODE = DebuggableMemory.AccessSource.CODE;

    private static void eq(int expected, int actual, String label) {
        if (expected != actual)
            throw new AssertionError(label + ": expected " + expected + ", got " + actual);
    }

    public static void main(String[] args) {
        Platform p = new Platform(new MasterClock());
        p.setCpuState(new TxCPUState());
        TxClockGenerator clock = new TxClockGenerator();
        p.setClockGenerator(clock);
        clock.setPlatform(p);
        TxIoListener io = new TxIoListener(p, true);
        byte[] page = new byte[65536];

        // Enable both oscillators, then select low frequency as D5100 does.
        clock.setOsccr(0x0324);
        io.onStore32(page, SCKSEL, 2, CODE);
        eq(3, io.onLoadData32(page, SCKSEL, 0, CODE), "slow clock");
        eq(clock.getFsHz(), clock.getfCpuHz(), "slow CPU");
        eq(3, io.onLoadData8(page, SCKSEL + 3, (byte)0, CODE), "byte read");
        eq(3, io.onLoadData16(page, SCKSEL + 2, 0, CODE), "halfword read");
        io.onStore8(page, SCKSEL, (byte)0, CODE);
        io.onStore16(page, SCKSEL, 0, CODE);
        eq(3, clock.getCksel(), "reserved writes ignored");
        eq(0, io.onLoadData8(page, SCKSEL, (byte)0, CODE), "reserved byte");
        eq(0, io.onLoadData16(page, SCKSEL, 0, CODE), "reserved halfword");

        // Reset handler sequence: OSCCR0=24h, OSCCR1=03h, SCKSEL low byte=0.
        io.onStore8(page, 0xFF001907, (byte)0x24, CODE);
        io.onStore8(page, 0xFF001906, (byte)0x03, CODE);
        io.onStore8(page, SCKSEL + 3, (byte)0, CODE);
        eq(0, io.onLoadData32(page, SCKSEL, 0, CODE), "reset handler clock select");
        eq(clock.getFgearHz(), clock.getfCpuHz(), "high CPU");
        if (clock.getfCpuHz() <= clock.getFsHz())
            throw new AssertionError("high-speed clock must exceed slow clock");
        io.onStore16(page, SCKSEL + 2, 2, CODE);
        eq(3, clock.getCksel(), "halfword write");
        System.out.println("TX19 SCKSEL access regression: PASS");
    }
}
