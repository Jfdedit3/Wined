package com.winlator.cmod.wined;
import org.junit.Test;
import static org.junit.Assert.*;
public class WinedPolicyTest {
    @Test public void profileCaps() {
        assertEquals(30,WinedPolicy.fps("performance",3));
        assertEquals(60,WinedPolicy.fps("performance",0));
        assertEquals(30,WinedPolicy.fps("economy",0));
        assertEquals(24,WinedPolicy.effectiveFps(24,30));
        assertEquals("960x540",WinedPolicy.resolution("balanced",4096));
        assertFalse(WinedPolicy.validProfile("manual"));
    }
    @Test public void releaseVersions() {
        assertEquals(12,WinedPolicy.releaseCode("v0.1.0-preview.11.1"));
        assertEquals(-1,WinedPolicy.releaseCode("v0.1.0-preview.bad.1"));
    }
}
