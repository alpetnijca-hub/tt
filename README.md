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

## Video rendern

Der Look ist Flat-Vector-Illustration: Landschaft, Licht und Form, bewusst
ohne jede Figur. Die Szenen entstehen als SVG, werden von Chromium gerastert
und dann animiert – Parallax zwischen Vorder- und Hintergrundebene, langsamer
Zoom, Staubpartikel, Filmkorn. Damit ist die Respekt-Regel technisch erzwungen:
es existiert kein Bildmaterial, das einen Propheten, Engel oder Iblis
darstellen könnte.

```bash
render/build.sh 01-adam-as     # → export/01-adam-as.mp4
```

Braucht ffmpeg mit `libass`, `libharfbuzz` und `libfribidi` (letzteres für
korrekt verbundene, rechts-nach-links gesetzte arabische Schrift), dazu
python3 und Chromium. Chromium wird automatisch gesucht; sonst `CHROME=/pfad`
setzen.

- `render/scenes.py` – zeichnet alle Szenen als SVG-Ebenen (bg/fg) plus Staub
- `render/anim.sh` – animiert eine Szene
- `render/build.sh` – Szenenfolge, Dauern, Endmontage
- `render/scrim.svg` – weicher Abdunkler im Textband, damit Text auf hellen
  Szenen lesbar bleibt
- `render/<name>.ass` – Texte, Timings, Typografie
- `export/<name>.mp4` – Ergebnis, 1080×1920, 30 fps, stumm

**Die Tonspur ist bewusst leer.** Dein Voiceover und der Sound kommen in
CapCut dazu. Die Szenengrenzen liegen exakt auf den Timings im Skript,
damit der gesprochene Text ohne Nachjustieren passt.

### Neue Szenen bauen

In `scenes.py` gibt es Bausteine: `band()` für Hügel und Flächen mit
handgezeichnet welliger Kante, `tree()`, `cloud()`, `sun()`, `rays()`,
`stars()`. Alle zeichnen mit Tuschekontur im Stil der Serie. Eine neue Szene
ist ein Eintrag in `S` mit `_bg`- und `_fg`-Ebene; die Reihenfolge und die
Dauern stehen in `build.sh` und müssen in der Summe zur `.ass`-Datei passen.
