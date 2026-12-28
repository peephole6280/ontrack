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
import android.service.notification.StatusBarNotification;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import org.json.JSONObject;

/** Rappel de forme : dit ce qui reste à saisir aujourd'hui, poids ou tension, et se tait si tout est saisi. Deux heures : une les jours de télétravail, une les autres jours. */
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

    private static boolean saisi(JSONObject tout, String cle) {
        try {
            return new JSONObject(tout.optString(cle, "{}")).has(LocalDate.now().toString());
        } catch (Exception e) {
            return false;
        }
    }

    /** Ce qui reste à saisir aujourd'hui, vide si tout est saisi. */
    static String manque(Context c) {
        JSONObject tout;
        try {
            tout = new JSONObject(c.getSharedPreferences("donnees", Context.MODE_PRIVATE).getString("tout", "{}"));
        } catch (Exception e) {
            tout = new JSONObject();
        }
        boolean poids = !saisi(tout, "prepa74-poids-v1"), tension = !saisi(tout, "prepa74-tension-v1");
        return poids && tension ? "Poids et tension à saisir" : poids ? "Poids à saisir" : tension ? "Tension à saisir" : "";
    }

    private static void afficher(Context c, String manque) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("pesee", "Rappel de forme", NotificationManager.IMPORTANCE_DEFAULT));
        Intent ouvrir = new Intent(c, Ecran.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        nm.notify(1, new Notification.Builder(c, "pesee")
                .setSmallIcon(R.drawable.ic_poids).setColor(c.getColor(R.color.pin))
                .setContentTitle("Ta forme du jour").setContentText(manque).setAutoCancel(true).setOnlyAlertOnce(true)
                .setContentIntent(PendingIntent.getActivity(c, 0, ouvrir, PendingIntent.FLAG_IMMUTABLE)).build());
    }

    /** Après une saisie : la notification affichée est corrigée, ou retirée si tout est saisi. */
    static void actualiser(Context c) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        for (StatusBarNotification n : nm.getActiveNotifications()) {
            if (n.getId() != 1) continue;
            String m = manque(c);
            if (m.isEmpty()) nm.cancel(1); else afficher(c, m);
        }
    }

    @Override
    public void onReceive(Context c, Intent i) {
        String m = manque(c);
        if (SONNE.equals(i.getAction()) && actif(c) && !m.isEmpty()) afficher(c, m);
        programmer(c);
    }
}
