package com.winlator.cmod.wined;

import android.app.*;
import android.content.*;
import android.os.*;
import com.winlator.cmod.R;

public final class SessionService extends Service {
    private static final String CHANNEL = "wined_session";
    private PowerManager.WakeLock wake;
    @Override public IBinder onBind(Intent intent) { return null; }
    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent == null) { stopSelf(); return START_NOT_STICKY; }
        NotificationManager manager = getSystemService(NotificationManager.class);
        manager.createNotificationChannel(new NotificationChannel(CHANNEL, "Wined session", NotificationManager.IMPORTANCE_LOW));
        Intent resume = intent.getParcelableExtra("resume");
        Notification.Builder builder = new Notification.Builder(this, CHANNEL)
                .setSmallIcon(R.drawable.icon_container).setContentTitle("Wined — container actif")
                .setContentText("Le conteneur reste actif en arrière-plan")
                .setOngoing(true).setOnlyAlertOnce(true);
        if (resume != null) {
            resume.addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT | Intent.FLAG_ACTIVITY_SINGLE_TOP);
            builder.setContentIntent(PendingIntent.getActivity(this, 71, resume,
                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        }
        startForeground(7811, builder.build());
        if (wake == null) {
            PowerManager power = getSystemService(PowerManager.class);
            wake = power.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "Wined:session");
            wake.setReferenceCounted(false);
            wake.acquire(2L * 60L * 60L * 1000L);
        }
        return START_NOT_STICKY;
    }
    @Override public void onTaskRemoved(Intent rootIntent) { stopSelf(); super.onTaskRemoved(rootIntent); }
    @Override public void onDestroy() {
        if (wake != null && wake.isHeld()) wake.release();
        wake = null;
        stopForeground(true);
        super.onDestroy();
    }
}
