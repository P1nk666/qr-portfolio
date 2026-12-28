# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · **Deutsch** · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Verwandle jedes Demovideo in eine kostenlose, sofort abspielbare Mobile-Seite + hochauflösenden Lebenslauf-QR-Code.**

`MIT License` · `Ohne Server` · `100 % Kostenlos` · `Kamera / Browser / WeChat` · `11 Sprachen` · `KI-freundlich`

> **Dauerhaft kostenlos** über GitHub Pages oder Cloudflare Pages – ganz ohne eigenen Server. Enthält ein **einzelnes Python-Skript ohne Frontend-Abhängigkeiten** und eine Anleitung für KI-Assistenten ([AGENTS.md](../AGENTS.md)).

---

## Schnellstart

### Option 1: Per KI-Assistent einrichten (Empfohlen)

Öffne Claude Code, Cursor, Codex oder Antigravity und füge ein:

```text
Lies AGENTS.md aus https://github.com/P1nk666/qr-portfolio,
und erstelle aus meinem Demovideo eine kostenlose mobile Showcase-Seite mit hochauflösendem QR-Code.
Videopfad: <Pfad zur Videodatei>
Projektdaten: <PPT/PDF oder Titel, Wettbewerb, 4 Kennzahlen und Kurzbeschreibung>
Design: Zeige die 4 Referenz-Themes (oder erstelle ein eigenes CSS)
Standardsprache: de (Sprachauswahl für 11 Sprachen im Footer beibehalten)
Auf GitHub Pages (oder Cloudflare Pages) deployen, HTTP 200 & Range 206 prüfen und QR-PNG bereitstellen.
```

### Option 2: Manuell in 3 Schritten

1. **Abhängigkeiten installieren**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **Konfigurieren & bauen**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang de --base-url https://<dein-name>.github.io --serve 8090
   ```
3. **Kostenlos veröffentlichen**
   - **GitHub Pages (Empfohlen)**: Inhalt von `site/` nach `main` in das öffentliche Repo `<dein-name>.github.io` pushen.
   - **Cloudflare Pages**: Den Ordner `site/` hochladen (25 MB Limit je Datei im Free-Tarif).

### So bekommst du deinen QR-Code (ohne KI)

Nach dem Ausführen von `build.py` gibt es **2 einfache Wege**:
1. **Direkt im lokalen Ordner**: Öffne `site/qr/` — `site/qr/<slug>.png` führt zum jeweiligen Projekt und `site/qr/home.png` zur Startseite (ohne Pillow als `.svg` mit weißem Hintergrund). Direkt nutzbar in Lebenslauf, Folien oder PDF.
2. **Über die Seite QR-Zentrum**: Öffne `http://127.0.0.1:8090/qr/` mit `--serve` oder `https://<dein-name>.github.io/qr/` nach dem Deployment (Link im Footer) und klicke auf **QR laden** oder **Link kopieren**.

> **Tipp**: Der QR-Code enthält deine `--base-url`. Solange `slug` und URL gleich bleiben, musst du den QR-Code bei späteren Text-, Theme- oder Video-Änderungen **nicht** neu erzeugen.

---

## 4 Referenz-Themes (nur als Vorlage, der Geschmack des Autors ist eher schlicht, frei anpassbar)

| Theme | Stil | Geeignet für |
| :--- | :--- | :--- |
| `liquid-glass` | Mattglas-Look (hell/dunkel adaptiv) | Modernes Portfolio / Standard |
| `obsidian-cinema` | Dunkler Kino-Look mit Videofokus | Robotik / Hardware / Videodemos |
| `academic-editorial` | Warmes Editorial-Design mit Serif-Schrift | Bewerbungen / Forschung / Gremien |
| `blueprint-tech` | Technisches Raster mit Monospace-Werten | Maschinenbau / Elektronik / Embedded |

Mit `--lang` legst du die Standardsprache fest (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` mit RTL) oder `auto` für automatische Browser-Erkennung. Jede Seite enthält einen Sprachumschalter im Footer, unterstützt `?lang=en`-Links und optionale `"i18n"`-Felder in `projects.json`.

---

Wenn dir diese Vorlage Zeit gespart hat, freue ich mich über einen ⭐ Star!

## License

[MIT](../LICENSE)
