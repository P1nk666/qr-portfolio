# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Convierte cualquier video demo en una página móvil gratuita de reproducción instantánea + código QR en alta resolución para tu CV.**

`MIT License` · `Sin servidor` · `100% Gratis` · `Cámara / Navegador / WeChat` · `11 idiomas` · `Amigable con IA`

> **Totalmente gratis** en GitHub Pages o Cloudflare Pages, sin servidor propio. Incluye un **único script de Python sin dependencias frontend** y una guía para agentes de IA ([AGENTS.md](../AGENTS.md)).

---

## Inicio rápido

### Opción 1: Deja que la IA lo configure (Recomendado)

Abre Claude Code, Cursor, Codex o Antigravity y envía:

```text
Lee AGENTS.md de https://github.com/P1nk666/qr-portfolio,
y convierte mi video demo en una página pública gratuita optimizada para móvil con código QR en alta resolución.
Ruta del video: <ruta a tu video>
Detalles del proyecto: <PPT/PDF o título, competencia, 4 métricas clave y resumen breve>
Tema: Muéstrame los 4 temas de referencia (o crea un CSS personalizado)
Idioma predeterminado: es (mantén el selector de 11 idiomas en el pie)
Publica en GitHub Pages (o Cloudflare Pages), verifica HTTP 200 y Range 206, y envíame el PNG del QR.
```

### Opción 2: Configuración manual en 3 pasos

1. **Instalar dependencias**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **Configurar y generar**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang es --base-url https://<tu-usuario>.github.io --serve 8090
   ```
3. **Publicar gratis**
   - **GitHub Pages (Recomendado)**: Sube el contenido de `site/` a `main` en el repositorio público `<tu-usuario>.github.io`.
   - **Cloudflare Pages**: Arrastra la carpeta `site/` (límite gratuito de 25 MB por archivo).

### Cómo obtener tu código QR (sin usar IA)

Después de ejecutar `build.py`, tienes **2 formas directas**:
1. **Desde la carpeta local**: Abre `site/qr/` — `site/qr/<slug>.png` apunta a cada proyecto y `site/qr/home.png` a la página principal (o un `.svg` con fondo blanco si no instalaste Pillow). Listo para pegar en tu CV, PPT o PDF.
2. **Desde la página Centro QR**: Abre `http://127.0.0.1:8090/qr/` con `--serve` o `https://<tu-usuario>.github.io/qr/` al publicar (enlace en el pie de página) y pulsa **Descargar QR** o **Copiar enlace**.

> **Consejo**: El QR guarda tu `--base-url`. Si mantienes el mismo `slug` y URL, no necesitas volver a generar el QR al editar textos, tema o video.

---

## 4 temas de referencia incluidos (solo referencia, el gusto visual del autor es normalito, totalmente personalizables)

| Tema | Estilo | Ideal para |
| :--- | :--- | :--- |
| `liquid-glass` | Cristal esmerilado adaptable claro/oscuro | Portafolios modernos / uso general |
| `obsidian-cinema` | Estilo cine oscuro enfocado en el video | Robótica / hardware / demos visuales |
| `academic-editorial` | Editorial cálido con tipografía serif | Admisiones / investigación / revisiones |
| `blueprint-tech` | Plano de ingeniería con métricas monoespaciadas | Mecánica / electrónica / embebidos |

Usa `--lang` para elegir el idioma predeterminado (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` con RTL) o `auto` para detectar el idioma del navegador. Todas las páginas incluyen selector en el pie, soportan enlaces `?lang=en` y aceptan campos `"i18n"` opcionales en `projects.json`.

---

Si esta plantilla te ahorró tiempo, ¡se agradece una ⭐ Star!

## License

[MIT](../LICENSE)
