# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · **Русский** · [العربية](README.ar.md)

**Превратите любое демо-видео в бесплатную мобильную страницу с мгновенным воспроизведением и QR-кодом высокого разрешения для резюме.**

`MIT License` · `Без сервера` · `100% бесплатно` · `Камера / Браузер / WeChat` · `11 языков` · `Удобно для ИИ`

> **Полностью бесплатно** на GitHub Pages или Cloudflare Pages — свой сервер не нужен. Один **Python-скрипт без фронтенд-зависимостей** и готовая инструкция для ИИ-агентов ([AGENTS.md](../AGENTS.md)).

---

## Быстрый старт

### Вариант 1: Поручить ИИ-агенту (Рекомендуется)

Откройте Claude Code, Cursor, Codex или Antigravity и отправьте:

```text
Прочитай AGENTS.md из https://github.com/P1nk666/qr-portfolio,
и преврати моё демо-видео в бесплатную публичную страницу с QR-кодом, который открывается при обычном сканировании.
Путь к видео: <путь к файлу>
Информация о проекте: <PPT/PDF или название, конкурс, 4 метрики и короткое описание>
Тема: Покажи 4 референсных темы (или создай свой CSS)
Язык по умолчанию: ru (или auto; сохрани переключатель 11 языков в футере)
Опубликуй на GitHub Pages (или Cloudflare Pages), проверь HTTP 200 и Range 206, и пришли QR PNG.
```

### Вариант 2: Вручную за 3 шага

1. **Установить зависимости**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **Настроить и собрать**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang ru --base-url https://<username>.github.io --serve 8090
   ```
3. **Опубликовать бесплатно**
   - **GitHub Pages (Рекомендуется)**: Отправьте содержимое `site/` в ветку `main` публичного репозитория `<username>.github.io`.
   - **Cloudflare Pages**: Перетащите папку `site/` (лимит 25 МБ на файл на бесплатном тарифе).

---

## 4 референсных темы (только пример, вкус у автора обычный — смело меняйте)

| Тема | Стиль | Подходит для |
| :--- | :--- | :--- |
| `liquid-glass` | Матовое стекло (светлая/тёмная) | Универсальный вариант / портфолио |
| `obsidian-cinema` | Тёмный кинотеатр с акцентом на видео | Робототехника / железо / видео-демо |
| `academic-editorial` | Тёплая журнальная вёрстка с антиквой | Поступление / наука / защита |
| `blueprint-tech` | Инженерная сетка с моноширинными цифрами | Механика / электроника / embedded |

Параметр `--lang` задаёт язык (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` с поддержкой RTL) или `auto` для автоопределения по браузеру. Поддерживаются ссылки `?lang=en` и поле `"i18n"` в `projects.json`.

---

Если шаблон сэкономил вам время, буду рад ⭐ Star!

## License

[MIT](../LICENSE)
