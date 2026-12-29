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
import java.time.ZoneId;
import java.time.ZonedDateTime;
import org.json.JSONObject;

/** Rappel de forme : dit ce qui reste à saisir aujourd'hui, poids ou tension, et se tait si tout est saisi. Chaque jour, à toutes les heures choisies dans la page. Une seule alarme à la fois : la prochaine. */
public class Rappel extends BroadcastReceiver {
    private static final String SONNE = "io.github.arnaudlerouge.prepatrail.RAPPEL";

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences("rappel", Context.MODE_PRIVATE); }
    /** Interrupteur de la page, même sans aucune heure. */
    static boolean allume(Context c) { return prefs(c).getBoolean("actif", true); }
    static boolean actif(Context c) { return allume(c) && !heures(c).isEmpty(); }

    /** Heures séparées par des virgules. Jusqu'à la 1.9 il y en avait deux, choisies selon le jour : elles sont reprises toutes les deux. */
    static String heures(Context c) {
        String h = prefs(c).getString("heures", null);
        if (h != null) return h;
        String a = prefs(c).getString("heure", "07:00"), b = prefs(c).getString("heureTele", a);
        return a.equals(b) ? a : a.compareTo(b) < 0 ? a + "," + b : b + "," + a;
    }

    static void regler(Context c, boolean actif, String heures) {
        prefs(c).edit().putBoolean("actif", actif).putString("heures", heures).commit();
        programmer(c);
        if (!actif(c)) c.getSystemService(NotificationManager.class).cancel(1);
    }

    static void programmer(Context c) {
        AlarmManager am = c.getSystemService(AlarmManager.class);
        PendingIntent pi = PendingIntent.getBroadcast(c, 0, new Intent(c, Rappel.class).setAction(SONNE),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        am.cancel(pi);
        if (!actif(c)) return;
        Eau.poser(am, Eau.prochaine(heures(c), ZonedDateTime.now(ZoneId.systemDefault())), pi);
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

    /** discret : corrige la notification affichée sans sonner de nouveau. */
    private static void afficher(Context c, String manque, boolean discret) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("pesee", "Rappel de forme", NotificationManager.IMPORTANCE_DEFAULT));
        Intent ouvrir = new Intent(c, Ecran.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        nm.notify(1, new Notification.Builder(c, "pesee")
                .setSmallIcon(R.drawable.ic_poids).setColor(c.getColor(R.color.pin))
                .setContentTitle("Ta forme du jour").setContentText(manque).setAutoCancel(true).setOnlyAlertOnce(discret)
                .setContentIntent(PendingIntent.getActivity(c, 0, ouvrir, PendingIntent.FLAG_IMMUTABLE)).build());
    }

    /** Après une saisie : la notification affichée est corrigée, ou retirée si tout est saisi. */
    static void actualiser(Context c) {
        NotificationManager nm = c.getSystemService(NotificationManager.class);
        for (StatusBarNotification n : nm.getActiveNotifications()) {
            if (n.getId() != 1) continue;
            String m = manque(c);
            if (m.isEmpty()) nm.cancel(1); else afficher(c, m, true);
        }
    }

    @Override
    public void onReceive(Context c, Intent i) {
        String m = manque(c);
        if (SONNE.equals(i.getAction()) && actif(c) && !m.isEmpty()) afficher(c, m, false);
        programmer(c);
    }
}
