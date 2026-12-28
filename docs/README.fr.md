# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · **Français** · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Transformez n'importe quelle vidéo démo en une page mobile gratuite à lecture instantanée + QR code haute résolution pour votre CV.**

`MIT License` · `Sans serveur` · `100 % Gratuit` · `Caméra / Navigateur / WeChat` · `11 langues` · `Pensé pour l'IA`

> **Totalement gratuit** sur GitHub Pages ou Cloudflare Pages, sans serveur dédié. Fourni avec un **script Python unique sans dépendance frontend** et un guide IA complet ([AGENTS.md](../AGENTS.md)).

---

## Démarrage rapide

### Option 1 : Laisser une IA s'en charger (Recommandé)

Dans Claude Code, Cursor, Codex ou Antigravity, collez :

```text
Lis AGENTS.md depuis https://github.com/P1nk666/qr-portfolio,
et transforme ma vidéo démo en page publique mobile gratuite avec un QR code haute résolution.
Chemin de la vidéo : <chemin du fichier>
Infos du projet : <PPT/PDF ou titre, concours, 4 indicateurs clés et résumé court>
Thème : Présente les 4 thèmes de référence (ou crée un CSS personnalisé)
Langue par défaut : fr (conserve le sélecteur 11 langues en pied de page)
Déploie sur GitHub Pages (ou Cloudflare Pages), vérifie HTTP 200 et Range 206, puis envoie-moi le QR PNG.
```

### Option 2 : En 3 étapes manuelles

1. **Installer les dépendances**
   - Ubuntu / Debian : `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS : `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows : `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **Configurer et générer**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang fr --base-url https://<votre-pseudo>.github.io --serve 8090
   ```
3. **Publier gratuitement**
   - **GitHub Pages (Recommandé)** : Poussez le contenu de `site/` sur `main` dans le dépôt public `<votre-pseudo>.github.io`.
   - **Cloudflare Pages** : Glissez-déposez le dossier `site/` (limite gratuite de 25 Mo par fichier).

### Comment récupérer votre QR code (sans IA)

Après avoir lancé `build.py`, **2 options simples** s'offrent à vous :
1. **Dans le dossier local** : Ouvrez `site/qr/` — `site/qr/<slug>.png` pointe vers un projet précis et `site/qr/home.png` vers l'accueil (ou un `.svg` à fond blanc sans Pillow). Prêt pour CV, slides ou PDF.
2. **Via la page Centre QR** : Ouvrez `http://127.0.0.1:8090/qr/` avec `--serve`, ou `https://<votre-pseudo>.github.io/qr/` en ligne (lien en pied de page), puis cliquez sur **Télécharger QR** ou **Copier le lien**.

> **Astuce** : Le QR code encode votre `--base-url`. Tant que le `slug` et l'URL ne changent pas, modifier le texte, le thème ou la vidéo ne nécessite **pas** de régénérer le QR code.

---

## 4 thèmes de référence inclus (à titre indicatif, les goûts visuels de l'auteur sont moyens, librement modifiables)

| Thème | Style | Usage idéal |
| :--- | :--- | :--- |
| `liquid-glass` | Verre dépoli adaptatif clair/sombre | Portfolio moderne / défaut polyvalent |
| `obsidian-cinema` | Cinéma sombre centré sur la vidéo | Robotique / matériel / démos vidéo |
| `academic-editorial` | Éditorial papier chaud avec titres serif | Recherche / candidatures / jurys |
| `blueprint-tech` | Plan d'ingénierie à grille monospace | Mécanique / électronique / embarqué |

Utilisez `--lang` pour la langue par défaut (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` avec RTL) ou `auto` pour détecter la langue du navigateur. Chaque page dispose d'un sélecteur en pied de page, prend en charge `?lang=en` et accepte des champs `"i18n"` optionnels dans `projects.json`.

---

Si ce modèle vous a fait gagner du temps, n'hésitez pas à laisser une ⭐ Star !

## License

[MIT](../LICENSE)
