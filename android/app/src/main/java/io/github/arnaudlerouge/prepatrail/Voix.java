package io.github.arnaudlerouge.prepatrail;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;

import java.util.Locale;

/** Voix des séries de renfo : celle du téléphone. La musique baisse pendant qu'elle parle. À appeler depuis l'écran principal. */
class Voix {
    private final AudioManager audio;
    private final AudioFocusRequest priorite;
    private final TextToSpeech tts;
    private boolean prete;
    private String attente;
    private int numero;
    /** Dernière phrase prononcée jusqu'au bout, pour les essais. */
    volatile String dite = "";

    Voix(Context c) {
        audio = c.getSystemService(AudioManager.class);
        AudioAttributes a = new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_ASSISTANCE_NAVIGATION_GUIDANCE)
                .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
        priorite = new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
                .setAudioAttributes(a).build();
        tts = new TextToSpeech(c.getApplicationContext(), etat -> c.getMainExecutor().execute(() -> demarree(etat, a)));
    }

    private void demarree(int etat, AudioAttributes a) {
        if (etat != TextToSpeech.SUCCESS) return;
        tts.setLanguage(Locale.FRANCE);
        tts.setAudioAttributes(a);
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String id) { }
            @Override public void onDone(String id) { dite = id; fin(id); }
            @Override public void onError(String id) { fin(id); }
            @Override public void onError(String id, int code) { fin(id); }
        });
        prete = true;
        if (attente != null) dire(attente);
        attente = null;
    }

    // Une phrase plus récente parle encore : la musique reste basse
    private void fin(String id) {
        if (id.startsWith(numero + "|")) audio.abandonAudioFocusRequest(priorite);
    }

    /** Remplace la phrase en cours. Texte vide : silence. */
    void dire(String texte) {
        if (!prete) { attente = texte.isEmpty() ? null : texte; return; }
        numero++;
        if (texte.isEmpty()) {
            tts.stop();
            audio.abandonAudioFocusRequest(priorite);
            return;
        }
        audio.requestAudioFocus(priorite);
        if (tts.speak(texte, TextToSpeech.QUEUE_FLUSH, new Bundle(), numero + "|" + texte) != TextToSpeech.SUCCESS)
            audio.abandonAudioFocusRequest(priorite);
    }

    void fermer() {
        tts.shutdown();
        audio.abandonAudioFocusRequest(priorite);
    }
}
