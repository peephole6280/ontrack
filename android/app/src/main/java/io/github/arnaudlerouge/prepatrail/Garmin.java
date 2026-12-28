package io.github.arnaudlerouge.prepatrail;

import android.content.Context;
import android.content.SharedPreferences;
import android.util.Base64;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.json.JSONException;
import org.json.JSONObject;

/**
 * Lit les activités avec la clé personnelle Garmin de l'utilisateur (lecture seule).
 * La clé reste dans l'espace privé de l'application : ni copiée dans « donnees », ni sauvegardée par Android, ni rendue à la page.
 */
final class Garmin {
    private static final String JETON = "/personalapitoken-service/personal-api/personal-api-key/token";
    private static final String LISTE = "/activitylist-service/activities/search/activities?start=0&limit=100&startDate=%s&endDate=%s";

    /** Fichier de la montre, dans un zip : seul endroit où se trouve le parcours suivi. */
    private static final String FICHIER = "/download-service/files/activity/";

    private Garmin() { }

    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences("garmin", Context.MODE_PRIVATE); }
    static boolean connecte(Context c) { return !prefs(c).getString("cle", "").isEmpty(); }

    /** Texte vide : la clé et le jeton sont effacés. */
    static void cle(Context c, String cle) {
        SharedPreferences.Editor e = prefs(c).edit().clear();
        if (!cle.isEmpty()) e.putString("cle", cle);
        e.commit();
    }

    private static final class Reponse {
        final int code;
        final String corps;
        final byte[] octets;
        Reponse(int code, byte[] octets) { this.code = code; this.octets = octets; this.corps = new String(octets, StandardCharsets.UTF_8); }
    }

    static String activites(Context c, String debut, String fin) { return lire(c, String.format(LISTE, debut, fin)); }

    /** Services de Garmin que la page peut lire. Le service des clés n'en fait pas partie. */
    static boolean permis(String chemin) {
        return chemin.length() < 300 && !chemin.contains("..")
                && chemin.matches("/(activitylist|activity|metrics|wellness|usersummary|sleep|hrv)-service/[A-Za-z0-9/_.?=&-]+|" + FICHIER + "[0-9]+");
    }

    /** À appeler hors de l'affichage. Rend {etat: ok | cle | reseau | http, code, corps}. */
    static synchronized String lire(Context c, String chemin) {
        try {
            for (int essai = 0; ; essai++) {
                String jeton = prefs(c).getString("jeton", "");
                if (jeton.isEmpty() || prefs(c).getLong("expire", 0) < System.currentTimeMillis() + 60_000) {
                    Reponse r = demande("POST", JETON, "ApiKey " + prefs(c).getString("cle", ""));
                    if (r.code == 401 || r.code == 403) return rendre("cle", r.code, "");
                    if (r.code != 200 && r.code != 201) return rendre("http", r.code, "");
                    jeton = r.corps.trim();
                    prefs(c).edit().putString("jeton", jeton).putLong("expire", expiration(jeton)).commit();
                }
                Reponse r = demande("GET", chemin, "Bearer " + jeton);
                if (r.code == 401 && essai == 0) { // jeton annulé avant l'heure : un nouveau, une seule fois
                    prefs(c).edit().remove("jeton").commit();
                    continue;
                }
                if (r.code == 401) return rendre("cle", r.code, "");
                return rendre(r.code == 200 || r.code == 204 ? "ok" : "http", r.code, r.code != 200 ? "" : chemin.startsWith(FICHIER) ? fit(r.octets) : r.corps);
            }
        } catch (IOException e) {
            return rendre("reseau", 0, "");
        } catch (RuntimeException e) {
            return rendre("http", 0, "");
        }
    }

    private static Reponse demande(String methode, String chemin, String acces) throws IOException {
        HttpURLConnection h = (HttpURLConnection) new URL(BuildConfig.GARMIN + chemin).openConnection();
        try {
            h.setRequestMethod(methode);
            h.setInstanceFollowRedirects(false); // la clé ne part jamais vers une autre adresse
            h.setConnectTimeout(15_000);
            h.setReadTimeout(30_000);
            h.setRequestProperty("Authorization", acces);
            h.setRequestProperty("Accept", methode.equals("POST") || chemin.startsWith(FICHIER) ? "*/*" : "application/json");
            if (methode.equals("POST")) {
                h.setDoOutput(true);
                h.setFixedLengthStreamingMode(0);
                h.getOutputStream().close();
            }
            int code = h.getResponseCode();
            InputStream in = code < 400 ? h.getInputStream() : h.getErrorStream();
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            if (in != null) {
                byte[] b = new byte[8192];
                for (int n; (n = in.read(b)) > 0; ) out.write(b, 0, n);
            }
            return new Reponse(code, out.toByteArray());
        } finally {
            h.disconnect();
        }
    }

    /** Le fichier .fit du zip, en base64. Vide s'il n'y en a pas ou s'il est illisible. */
    private static String fit(byte[] zip) {
        try (ZipInputStream z = new ZipInputStream(new ByteArrayInputStream(zip))) {
            for (ZipEntry e; (e = z.getNextEntry()) != null; ) {
                if (!e.getName().toLowerCase(java.util.Locale.ROOT).endsWith(".fit")) continue;
                ByteArrayOutputStream out = new ByteArrayOutputStream();
                byte[] b = new byte[8192];
                for (int n; (n = z.read(b)) > 0 && out.size() < 20_000_000; ) out.write(b, 0, n);
                return Base64.encodeToString(out.toByteArray(), Base64.NO_WRAP);
            }
        } catch (IOException | RuntimeException ignored) { }
        return "";
    }

    /** Fin de validité inscrite dans le jeton, une heure à défaut. */
    private static long expiration(String jeton) {
        try {
            byte[] b = Base64.decode(jeton.split("\\.")[1], Base64.URL_SAFE | Base64.NO_PADDING | Base64.NO_WRAP);
            return new JSONObject(new String(b, StandardCharsets.UTF_8)).getLong("exp") * 1000;
        } catch (JSONException | RuntimeException e) {
            return System.currentTimeMillis() + 3_600_000;
        }
    }

    private static String rendre(String etat, int code, String corps) {
        try {
            return new JSONObject().put("etat", etat).put("code", code).put("corps", corps).toString();
        } catch (JSONException e) {
            return "{\"etat\":\"http\",\"code\":0}";
        }
    }
}
