package com.winlator.cmod.wined;

public final class WinedPolicy {
    private WinedPolicy() {}
    public static String resolution(String profile, long ramMb) {
        if ("performance".equals(profile)) return "960x540";
        if ("economy".equals(profile) || ramMb < 6000) return "960x540";
        return "1280x720";
    }
    public static int fps(String profile, int thermal) {
        if (thermal >= 3 || "economy".equals(profile)) return 30;
        if ("performance".equals(profile)) return 60;
        return 45;
    }
    public static int effectiveFps(int manual, int cap) {
        return manual > 0 ? Math.min(manual, cap) : cap;
    }
    public static boolean validProfile(String p) {
        return "balanced".equals(p) || "performance".equals(p) || "economy".equals(p);
    }
    public static long releaseCode(String tag) {
        if (tag == null || !tag.matches("v0\\.1\\.0-preview\\.[0-9]+\\.[0-9]+")) return -1;
        try { return Math.addExact(Long.parseLong(tag.split("\\.")[3]), 1L); }
        catch (RuntimeException e) { return -1; }
    }
}
