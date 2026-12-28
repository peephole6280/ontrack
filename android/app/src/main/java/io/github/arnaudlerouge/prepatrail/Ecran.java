package io.github.arnaudlerouge.prepatrail;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import org.json.JSONObject;

/** Affiche l'app web. Les saisies sont copiées dans « donnees », que Android sauvegarde sur le compte Google. */
public class Ecran extends Activity {
    private WebView web;
    private Voix voix;

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG);
        FrameLayout cadre = new FrameLayout(this);
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.fond));
        cadre.addView(web);
        setContentView(cadre);
        // La page reste entre la barre d'état et la barre de navigation
        cadre.setOnApplyWindowInsetsListener((v, i) -> {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                Insets s = i.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(s.left, s.top, s.right, s.bottom);
                return WindowInsets.CONSUMED;
            }
            v.setPadding(i.getSystemWindowInsetLeft(), i.getSystemWindowInsetTop(), i.getSystemWindowInsetRight(), i.getSystemWindowInsetBottom());
            return i.consumeSystemWindowInsets();
        });
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        web.addJavascriptInterface(new Pont(), "Natif");
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient() {
            // Seule l'app s'ouvre ici, tout autre lien part dans le navigateur
            @Override
            public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                if (r.getUrl().toString().startsWith(BuildConfig.ADRESSE)) return false;
                if (r.isForMainFrame() && r.hasGesture()) {
                    ouvrir(r.getUrl());
                }
                return true;
            }

            @Override
            public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame()) horsLigne();
            }

            // Android peut arrêter l'affichage de la page (mémoire, mise à jour) : on rouvre l'écran au lieu de fermer l'app
            @Override
            public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                cadre.removeView(v);
                recreate();
                return true;
            }
        });
        web.loadUrl(BuildConfig.ADRESSE);
        Rappel.programmer(this);
        Eau.programmer(this);
        if (Rappel.actif(this) || Eau.actif(this)) demanderNotifications();
    }

    /** Premier lancement sans réseau : ensuite, l'app web s'ouvre hors ligne toute seule. */
    private void horsLigne() {
        web.loadDataWithBaseURL(null, "<!doctype html><meta name=viewport content='width=device-width'><body style='font:20px sans-serif;"
                + "display:grid;place-content:center;height:90vh;text-align:center;background:#f3f5f2;color:#1b2420'><p>Pas de connexion.</p>"
                + "<a href='" + BuildConfig.ADRESSE + "' style='background:#2f6b4f;color:#fff;padding:16px;border-radius:10px;text-decoration:none'>Réessayer</a>",
                "text/html", "utf-8", null);
    }

    /** Une activité ou un parcours Garmin s'ouvre dans Garmin Connect s'il est installé, tout le reste selon les réglages du téléphone. */
    private void ouvrir(Uri u) {
        Intent i = new Intent(Intent.ACTION_VIEW, u);
        if ("connect.garmin.com".equals(u.getHost()) && String.valueOf(u.getPath()).matches("/modern/(activity|course)/.+")) {
            try { startActivity(new Intent(i).setPackage("com.garmin.android.apps.connectmobile")); return; } catch (Exception ignored) { }
        }
        try { startActivity(i); } catch (Exception ignored) { }
    }

    private void demanderNotifications() {
        if (android.os.Build.VERSION.SDK_INT >= 33
                && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 1);
    }

    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); setIntent(i); }
    @Override protected void onPause() { super.onPause(); web.onPause(); }
    @Override protected void onResume() { super.onResume(); web.onResume(); }
    @Override protected void onDestroy() { if (voix != null) voix.fermer(); web.destroy(); super.onDestroy(); }

    /** Retour : ferme la fenêtre de saisie si elle est ouverte, sinon revient à la vue précédente. */
    @Override
    public void onBackPressed() {
        web.evaluateJavascript("typeof goBack==='function'&&goBack()", r -> {
            if (!"true".equals(r)) finish();
        });
    }

    private class Pont {
        /** Voix des séries de renfo. Texte vide : silence. */
        @JavascriptInterface
        public void dire(String texte) {
            runOnUiThread(() -> {
                if (isDestroyed()) return;
                if (voix == null) voix = new Voix(Ecran.this);
                voix.dire(texte);
            });
        }

        @JavascriptInterface
        public String dite() { return voix == null ? "" : voix.dite; }

        /** Vrai si l'app demande à garder l'écran allumé (pour les essais). */
        @JavascriptInterface
        public boolean ecranRetenu() {
            return (getWindow().getAttributes().flags & WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) != 0;
        }

        /** Écran allumé pendant une série. */
        @JavascriptInterface
        public void ecranAllume(boolean oui) {
            runOnUiThread(() -> {
                if (oui) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            });
        }

        @JavascriptInterface
        public String lire() {
            return getSharedPreferences("donnees", Context.MODE_PRIVATE).getString("tout", "");
        }

        @JavascriptInterface
        public boolean ecrire(String tout) {
            boolean ok = getSharedPreferences("donnees", Context.MODE_PRIVATE).edit().putString("tout", tout).commit();
            Rappel.actualiser(Ecran.this);
            return ok;
        }

        @JavascriptInterface
        public boolean garminConnecte() { return Garmin.connecte(Ecran.this); }

        /** Enregistre la clé, ou l'efface si elle est vide. Aucune méthode ne permet de la relire. */
        @JavascriptInterface
        public void garminCle(String cle) { if (cle.matches("[\\x21-\\x7e]*")) Garmin.cle(Ecran.this, cle); }

        /** Activités entre deux jours (AAAA-MM-JJ). La réponse arrive dans garminRecu(). */
        @JavascriptInterface
        public void garmin(String debut, String fin) {
            if (!(debut + fin).matches("(\\d{4}-\\d\\d-\\d\\d){2}")) return;
            Context c = getApplicationContext();
            new Thread(() -> {
                String r = Garmin.activites(c, debut, fin);
                runOnUiThread(() -> { if (!isDestroyed()) web.evaluateJavascript("garminRecu(" + JSONObject.quote(r) + ")", null); });
            }).start();
        }

        /** Vrai si cette version peut lire ce service : la page est plus récente que l'application. */
        @JavascriptInterface
        public boolean garminPermis(String chemin) { return Garmin.permis(chemin); }

        /** Lecture d'un service Garmin permis. La réponse arrive dans garminLu(numéro, réponse). */
        @JavascriptInterface
        public void garminLire(int numero, String chemin) {
            if (!Garmin.permis(chemin)) return;
            Context c = getApplicationContext();
            new Thread(() -> {
                String r = Garmin.lire(c, chemin);
                runOnUiThread(() -> { if (!isDestroyed()) web.evaluateJavascript("garminLu(" + numero + "," + JSONObject.quote(r) + ")", null); });
            }).start();
        }

        /** Heures séparées par des virgules. */
        @JavascriptInterface
        public void reglerEau(boolean actif, String heures, int ml) {
            if (!heures.matches("(([01]\\d|2[0-3]):[0-5]\\d(,(?!$)|$))*")) return;
            if (Eau.regler(Ecran.this, actif, heures, ml)) runOnUiThread(Ecran.this::demanderNotifications);
        }

        @JavascriptInterface
        public String eau() { return (Eau.actif(Ecran.this) ? "1|" : "0|") + Eau.heures(Ecran.this) + "|" + Eau.quantite(Ecran.this); }

        @JavascriptInterface
        public String rappel() { return (Rappel.actif(Ecran.this) ? "1|" : "0|") + Rappel.heure(Ecran.this); }

        @JavascriptInterface
        public void reglerRappel(boolean actif, String heure) {
            if (!heure.matches("([01]\\d|2[0-3]):[0-5]\\d")) return;
            reglerRappels(actif, heure, Rappel.heureTele(Ecran.this));
        }

        @JavascriptInterface
        public String rappelTele() { return Rappel.heureTele(Ecran.this); }

        @JavascriptInterface
        public void reglerRappels(boolean actif, String heure, String heureTele) {
            String h = "([01]\\d|2[0-3]):[0-5]\\d";
            if (!heure.matches(h) || !heureTele.matches(h)) return;
            Rappel.regler(Ecran.this, actif, heure, heureTele);
            if (actif) runOnUiThread(Ecran.this::demanderNotifications);
        }

        /** Jours de télétravail à venir, séparés par des virgules. */
        @JavascriptInterface
        public void joursTele(String jours) {
            if (jours.matches("(\\d{4}-\\d\\d-\\d\\d(,(?!$)|$))*")) Rappel.joursTele(Ecran.this, jours);
        }
    }
}
