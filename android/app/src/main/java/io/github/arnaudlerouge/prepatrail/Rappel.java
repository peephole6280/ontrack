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
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import org.json.JSONObject;

/** Rappel de pesée, sauf si le poids du jour est déjà saisi. Deux heures : une les jours de télétravail, une les autres jours. */
public class Rappel extends BroadcastReceiver {
    private static final String SONNE = "io.github.arnaudlerouge.prepatrail.RAPPEL";

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences("rappel", Context.MODE_PRIVATE); }
    static boolean actif(Context c) { return prefs(c).getBoolean("actif", true); }
    static String heure(Context c) { return prefs(c).getString("heure", "07:00"); }

    /** Heure des jours de télétravail : la même que les autres jours tant qu'elle n'est pas choisie. */
    static String heureTele(Context c) { return prefs(c).getString("heureTele", heure(c)); }

    static void regler(Context c, boolean actif, String heure, String heureTele) {
        prefs(c).edit().putBoolean("actif", actif).putString("heure", heure).putString("heureTele", heureTele).commit();
        programmer(c);
    }

    /** Jours de télétravail à venir (AAAA-MM-JJ, séparés par des virgules), tels que choisis dans la page. */
    static void joursTele(Context c, String jours) {
        if (jours.equals(prefs(c).getString("joursTele", ""))) return;
        prefs(c).edit().putString("joursTele", jours).commit();
        programmer(c);
    }

    private static ZonedDateTime sonnerie(Context c, LocalDate jour) {
        boolean tele = prefs(c).getString("joursTele", "").contains(jour.toString());
        return jour.atTime(LocalTime.parse(tele ? heureTele(c) : heure(c))).atZone(ZoneId.systemDefault());
    }

    static void programmer(Context c) {
        AlarmManager am = c.getSystemService(AlarmManager.class);
        PendingIntent pi = PendingIntent.getBroadcast(c, 0, new Intent(c, Rappel.class).setAction(SONNE),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        am.cancel(pi);
        if (!actif(c)) return;
        ZonedDateTime t = sonnerie(c, LocalDate.now());
        if (!t.isAfter(ZonedDateTime.now())) t = sonnerie(c, LocalDate.now().plusDays(1));
        Eau.poser(am, t, pi);
    }

    static boolean pese(Context c) {
        try {
            JSONObject tout = new JSONObject(c.getSharedPreferences("donnees", Context.MODE_PRIVATE).getString("tout", "{}"));
            return new JSONObject(tout.optString("prepa74-poids-v1", "{}")).has(LocalDate.now().toString());
        } catch (Exception e) {
            return false;
        }
    }

    static void effacerSiPese(Context c) {
        if (pese(c)) c.getSystemService(NotificationManager.class).cancel(1);
    }

    @Override
    public void onReceive(Context c, Intent i) {
        if (SONNE.equals(i.getAction()) && actif(c) && !pese(c)) {
            NotificationManager nm = c.getSystemService(NotificationManager.class);
            nm.createNotificationChannel(new NotificationChannel("pesee", "Rappel de pesée", NotificationManager.IMPORTANCE_DEFAULT));
            Intent ouvrir = new Intent(c, Ecran.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            nm.notify(1, new Notification.Builder(c, "pesee")
                    .setSmallIcon(R.drawable.ic_poids).setColor(c.getColor(R.color.pin))
                    .setContentTitle("Ton poids du jour").setAutoCancel(true)
                    .setContentIntent(PendingIntent.getActivity(c, 0, ouvrir, PendingIntent.FLAG_IMMUTABLE)).build());
        }
        programmer(c);
    }
}
