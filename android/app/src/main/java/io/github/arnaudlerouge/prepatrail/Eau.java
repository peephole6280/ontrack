package io.github.arnaudlerouge.prepatrail;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;

/** Rappels de boire, chaque jour aux heures choisies dans la page. Une seule alarme à la fois : la prochaine. */
public class Eau extends BroadcastReceiver {
    private static final String SONNE = "io.github.arnaudlerouge.prepatrail.EAU";

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences("rappel", Context.MODE_PRIVATE); }
    static boolean actif(Context c) { return prefs(c).getBoolean("eau", false) && !heures(c).isEmpty(); }
    static String heures(Context c) { return prefs(c).getString("eauHeures", ""); }
    static int quantite(Context c) { return prefs(c).getInt("eauMl", 250); }

    /** Vrai si les rappels viennent d'être activés. */
    static boolean regler(Context c, boolean actif, String heures, int ml) {
        boolean avant = actif(c);
        prefs(c).edit().putBoolean("eau", actif).putString("eauHeures", heures).putInt("eauMl", ml).commit();
        programmer(c);
        if (!actif(c)) c.getSystemService(NotificationManager.class).cancel(2);
        return actif(c) && !avant;
    }

    static ZonedDateTime prochaine(String heures, ZonedDateTime now) {
        ZonedDateTime min = null;
        for (String h : heures.split(",")) {
            ZonedDateTime t = now.toLocalDate().atTime(LocalTime.parse(h)).atZone(now.getZone());
            if (!t.isAfter(now)) t = t.plusDays(1);
            if (min == null || t.isBefore(min)) min = t;
        }
        return min;
    }

    static void programmer(Context c) {
        AlarmManager am = c.getSystemService(AlarmManager.class);
        PendingIntent pi = PendingIntent.getBroadcast(c, 0, new Intent(c, Eau.class).setAction(SONNE),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        am.cancel(pi);
        if (!actif(c)) return;
        poser(am, prochaine(heures(c), ZonedDateTime.now(ZoneId.systemDefault())), pi);
    }

    /** À l'heure pile si Android l'autorise, sinon à quelques minutes près. */
    static void poser(AlarmManager am, ZonedDateTime t, PendingIntent pi) {
        long ms = t.toInstant().toEpochMilli();
        if (android.os.Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms())
            am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, ms, pi);
        else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, ms, pi);
    }

    @Override
    public void onReceive(Context c, Intent i) {
        if (SONNE.equals(i.getAction()) && actif(c)) {
            NotificationManager nm = c.getSystemService(NotificationManager.class);
            nm.createNotificationChannel(new NotificationChannel("eau", "Rappels d'eau", NotificationManager.IMPORTANCE_DEFAULT));
            Intent ouvrir = new Intent(c, Ecran.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            nm.notify(2, new Notification.Builder(c, "eau")
                    .setSmallIcon(R.drawable.ic_eau).setColor(c.getColor(R.color.pin))
                    .setContentTitle("Bois " + quantite(c) + " ml d'eau").setAutoCancel(true)
                    .setContentIntent(PendingIntent.getActivity(c, 0, ouvrir, PendingIntent.FLAG_IMMUTABLE)).build());
        }
        programmer(c);
    }
}
