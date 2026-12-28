# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Português** · [Русский](README.ru.md) · [العربية](README.ar.md)

**Transforme qualquer vídeo demo em uma página móvel gratuita de reprodução instantânea + QR code em alta resolução para seu currículo.**

`MIT License` · `Sem servidor` · `100% Grátis` · `Câmera / Navegador / WeChat` · `11 idiomas` · `Amigável com IA`

> **Totalmente grátis** no GitHub Pages ou Cloudflare Pages, sem servidor próprio. Inclui um **único script Python sem dependências frontend** e um guia completo para agentes de IA ([AGENTS.md](../AGENTS.md)).

---

## Início rápido

### Opção 1: Deixe a IA configurar (Recomendado)

Abra Claude Code, Cursor, Codex ou Antigravity e envie:

```text
Leia AGENTS.md em https://github.com/P1nk666/qr-portfolio,
e transforme meu vídeo demo em uma página pública gratuita com QR code que abre direto em qualquer leitura normal.
Caminho do vídeo: <caminho do arquivo>
Dados do projeto: <PPT/PDF ou título, competição, 4 métricas e resumo curto>
Tema: Mostre os 4 temas de referência (ou crie um CSS personalizado)
Idioma padrão: pt (ou auto; mantenha o seletor de 11 idiomas no rodapé)
Publique no GitHub Pages (ou Cloudflare Pages), valide HTTP 200 e Range 206, e envie o PNG do QR.
```

### Opção 2: Configuração manual em 3 passos

1. **Instalar dependências**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **Configurar e gerar**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang pt --base-url https://<seu-usuario>.github.io --serve 8090
   ```
3. **Publicar grátis**
   - **GitHub Pages (Recomendado)**: Envie o conteúdo de `site/` para `main` no repositório público `<seu-usuario>.github.io`.
   - **Cloudflare Pages**: Arraste a pasta `site/` (limite gratuito de 25 MB por arquivo).

### Como obter seu QR code (sem usar IA)

Depois de rodar `build.py`, você tem **2 caminhos diretos**:
1. **Na pasta local**: Abra `site/qr/` — `site/qr/<slug>.png` aponta para um projeto e `site/qr/home.png` para a página inicial (ou `.svg` com fundo branco se não houver Pillow). Pronto para currículo, slides ou PDF.
2. **Na página Central QR**: Abra `http://127.0.0.1:8090/qr/` com `--serve`, ou `https://<seu-usuario>.github.io/qr/` após publicar (link no rodapé), e clique em **Baixar QR** ou **Copiar link**.

> **Dica**: O QR code codifica sua `--base-url`. Enquanto `slug` e URL permanecerem iguais, você **não** precisa gerar o QR novamente ao atualizar texto, tema ou vídeo.

---

## 4 temas de referência (apenas referência, o gosto visual do autor é mediano, personalize livremente)

| Tema | Estilo | Ideal para |
| :--- | :--- | :--- |
| `liquid-glass` | Vidro fosco adaptável claro/escuro | Portfólios modernos / uso geral |
| `obsidian-cinema` | Cinema escuro com foco no vídeo | Robótica / hardware / demos visuais |
| `academic-editorial` | Editorial quente com títulos serif | Pesquisa / pós-graduação / bancas |
| `blueprint-tech` | Grade de engenharia com monospace | Mecânica / eletrônica / embarcados |

Use `--lang` para definir o idioma padrão (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` com RTL) ou `auto` para detectar o idioma do navegador. Suporta links `?lang=en` e campos opcionais `"i18n"` em `projects.json`.

---

Se este modelo ajudou você, fique à vontade para deixar uma ⭐ Star!

## License

[MIT](../LICENSE)
