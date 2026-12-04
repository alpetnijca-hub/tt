# Prophetengeschichten – TikTok Kanal

Kurzvideos (45–70 Sek.) über die Geschichten der Propheten, erzählt auf Grundlage
von Qur'an und authentischer Sunna. Respektvoll, ohne jede Abbildung der Propheten.

## Format

| | |
|---|---|
| Länge | 45–70 Sekunden |
| Format | 9:16, 1080×1920 |
| Sprache | Deutsch |
| Stimme | eigene Stimme (ruhig, erzählend) – besser als TTS für Watchtime |
| Serie | ein Prophet pro Video, chronologisch |
| Reihenfolge | Adam → Idris → Nuh → Hud → Salih → Ibrahim → … |

## Respekt-Regeln (gelten für JEDES Video)

Diese Regeln stehen über jeder Reichweiten-Überlegung. Lieber ein Video nicht
posten als eine Regel brechen.

1. **Keine Darstellung von Propheten.** Kein Gesicht, kein Körper, keine
   Silhouette, keine Hände, keine Schauspieler, keine KI-Bilder. Auch keine
   "verschwommene" oder "von hinten" gezeigte Figur.
2. **Keine Darstellung Allahs** und keine Stimme, die Allah spricht. Qur'an-Worte
   immer als Zitat kennzeichnen (Sure:Vers im Bild oder in der Caption).
3. **Keine Darstellung von Engeln oder Iblis** als Wesen. Stattdessen abstrakt:
   Licht, Nebel, Dunkelheit, Schatten.
4. **"عليه السلام" / "a.s."** nach jedem Prophetennamen – gesprochen und im Text.
5. **Nur belegte Inhalte.** Qur'an und authentische Hadithe. Keine Israiliyyat
   oder Volkserzählungen als Fakten darstellen. Wenn unklar: weglassen.
   Lieber eine kürzere Geschichte als eine erfundene Szene.
6. **Qur'an-Recitation nie als Hintergrundmusik** unter Soundeffekten mischen.
   Wenn Recitation, dann im Vordergrund und ohne Musik darunter.
7. **Kalligrafie und Mushaf-Seiten** respektvoll zeigen – nicht angeschnitten,
   nicht unter Text, nicht auf dem Boden.
8. **Kein Clickbait**, der die Geschichte verfälscht. Spannung kommt aus der
   Geschichte selbst, nicht aus Übertreibung.
9. **Quellen angeben** – im Abspann oder in der Caption.
10. **Vor dem Posten prüfen lassen.** Wenn du jemanden mit Wissen erreichst
    (Imam, Lehrer), lass das Skript einmal lesen. Gerade bei diesem Thema.

## Aufbau (bewährt für 45–70 Sek.)

```
0:00–0:05  HOOK        eine Frage oder ein Satz, der die Szene aufreißt
0:05–0:15  SETUP       wer, wo, was ist passiert
0:15–0:45  KONFLIKT    die Prüfung, der Wendepunkt
0:45–0:58  AUFLÖSUNG   wie Allah es fügte
0:58–1:05  LEHRE       ein Satz, der beim Zuschauer bleibt
```

Die Lehre am Ende ist das Wichtigste. Sie entscheidet, ob gespeichert und
geteilt wird.

## Verzeichnis

- `skripte/_vorlage.md` – Vorlage für neue Videos
- `skripte/01-adam-as.md` – Adam عليه السلام

## Pipeline

Ein Lauf erzeugt Stimme, Bild, Untertitel und Ton:

```bash
render/get-voice.sh                                      # einmalig, 63 MB
render/build.sh script/adam.json prophet_adam_tiktok.mp4
```

Braucht ffmpeg (mit `libass`), python3, Chromium und `piper`
(`pip install piper-tts`). Chromium wird gesucht, sonst `CHROME=/pfad` setzen.

| Datei | Aufgabe |
|---|---|
| `script/adam.json` | Sprechtext, Emotions-Tags, Gold-Keywords, Szenenzuordnung |
| `render/tts.py` | Stimme je Zeile, schreibt das Timing-Manifest |
| `render/scenes.py` | zeichnet alle Bildebenen als SVG |
| `render/anim.py` | animiert eine Szene |
| `render/subs.py` | animierte Untertitel aus dem Manifest |
| `render/sound.py` | Ambient und Effekte, Mischung mit der Stimme |
| `render/build.sh` | Gesamtlauf |

### Stimme

Standard ist das lokale neuronale Modell **piper / Thorsten (de)**. Für
Fish Audio zwei Dinge setzen:

1. `FISH_API_KEY` in `.env` (Vorlage: `.env.example`)
2. `voice.fish.reference_id` in `script/adam.json` auf deine Stimm-ID

Liegt beides vor, nimmt `tts.py` automatisch Fish Audio und reicht die
Emotions-Tags (`[calm]`, `[serious]`, `[awe]`, `[emphasis]`,
`[short pause]`) im Text mit durch. Bei piper werden die Tags entfernt und
als Sprechtempo abgebildet. Für die Untertitel sind sie immer entfernt.

### Timing

Jede Sprechzeile wird einzeln synthetisiert. Dadurch ist ihre Dauer exakt
bekannt, und Untertitel, Szenenwechsel und Soundeffekte sitzen auf der
Stimme statt auf einer Schätzung. Die Videolänge ergibt sich aus der
Summe – aktuell 61,9 s.

### Gestaltung

Tiefdunkler Grund, goldene Geometrie und Licht. Die Ebenen: achtzackige
Sternkachel (driftet nahtlos), rotierende Lichtstrahlen, aufsteigende
Goldpartikel, pro Szene ein geometrisches Symbol (Erde, Rosette, Scherben,
Arabeske, Lichtbogen), dazu Korn und Vignette.

Es kommt bewusst **keine Figur** vor. `scenes.py` zeichnet ausschließlich
Muster, Licht, Erde und Sterne – es gibt also gar kein Bildmaterial, das
einen Propheten, einen Engel oder Iblis darstellen könnte. Die Regel ist
durch die Pipeline erzwungen und nicht nur eine Absicht.

### Ton

Alle Effekte werden synthetisiert, kein fremdes Material: tiefe Fläche,
dunkle Fläche für die Iblis-Szene, Einschlag am Bruch, Luftzug an den
Szenenwechseln, Glocke bei der Umkehr, Schimmern in den Lichtszenen.
Endpegel −14 LUFS, also auf TikTok-Normalisierung.
