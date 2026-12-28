# qr-portfolio

[简体中文](../README.md) · [繁體中文](README.zh-TW.md) · [English](README.en.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · **العربية**

**حوّل أي فيديو تجريبي إلى صفحة عرض مجانية تفتح فوراً على الهاتف + رمز QR عالي الدقة للسيرة الذاتية.**

`MIT License` · `بدون خادم` · `مجاني 100%` · `الكاميرا / المتصفح / WeChat` · `11 لغة + RTL` · `صديق للذكاء الاصطناعي`

> **مجاني تماماً** عبر GitHub Pages أو Cloudflare Pages بدون الحاجة لأي خادم. يأتي مع **سكربت Python واحد بدون أي اعتماديات واجهة أمامية** ودليل كامل لوكلاء الذكاء الاصطناعي ([AGENTS.md](../AGENTS.md)).

---

## البداية السريعة

### الطريقة 1: دع الذكاء الاصطناعي ينجزه (مُوصى بها)

افتح Claude Code أو Cursor أو Codex أو Antigravity وأرسل:

```text
اقرأ AGENTS.md من https://github.com/P1nk666/qr-portfolio،
وحوّل الفيديو التجريبي إلى صفحة عامة مجانية ورمز QR عالي الدقة يعمل عند أي مسح عادي.
مسار الفيديو: <مسار الملف>
معلومات المشروع: <PPT/PDF أو العنوان والمسابقة و4 أرقام رئيسية ونبذة قصيرة>
المظهر: اعرض الثيمات الـ 4 المرجعية (أو صمّم CSS خاص)
اللغة الافتراضية: ar (أو auto؛ مع إبقاء مبدّل اللغات الـ 11 ودعم RTL)
انشر على GitHub Pages (أو Cloudflare Pages) وتحقق من HTTP 200 و Range 206 ثم أعطني ملف QR PNG.
```

### الطريقة 2: الإعداد اليدوي في 3 خطوات

1. **تثبيت المتطلبات**
   - Ubuntu / Debian: `sudo apt install -y ffmpeg python3-qrcode python3-pil`
   - macOS: `brew install ffmpeg && pip3 install -r requirements.txt`
   - Windows: `winget install Gyan.FFmpeg` && `pip install -r requirements.txt`
2. **الإعداد والبناء**
   ```bash
   cp projects.example.json projects.json
   python3 build.py --theme liquid-glass --lang ar --base-url https://<username>.github.io --serve 8090
   ```
3. **النشر المجاني**
   - **GitHub Pages (الأفضل)**: ارفع محتوى `site/` إلى فرع `main` في المستودع العام `<username>.github.io`.
   - **Cloudflare Pages**: اسحب مجلد `site/` وأفلته مباشرة (الحد المجاني 25 ميجابايت لكل ملف).

### كيفية الحصول على رمز QR (بدون ذكاء اصطناعي)

بعد تشغيل `build.py` يمكنك الحصول على رمز QR بطريقتين سهلتين:
1. **مباشرة من المجلد المحلي**: افتح `site/qr/` — الملف `site/qr/<slug>.png` يفتح صفحة المشروع مباشرة، و`site/qr/home.png` يفتح الصفحة الرئيسية (أو `.svg` بخلفية بيضاء إذا لم يُثبّت Pillow). جاهز للاستخدام في السيرة الذاتية أو العروض أو PDF.
2. **من صفحة مركز QR**: افتح `http://127.0.0.1:8090/qr/` أثناء المعاينة بـ `--serve`، أو `https://<username>.github.io/qr/` بعد النشر (يوجد رابط في التذييل)، واضغط **تحميل QR** أو **نسخ الرابط**.

> **ملاحظة**: يحتوي رمز QR على رابط `--base-url` العام. طالما بقي `slug` والرابط كما هما، لا تحتاج لإعادة إنشاء رمز QR عند تحديث النص أو الثيم أو الفيديو.

---

## 4 ثيمات مرجعية (للاسترشاد فقط — ذوق المؤلف عادي، عدّلها بحرية)

| الثيم | الأسلوب | الأنسب لـ |
| :--- | :--- | :--- |
| `liquid-glass` | زجاج مصنفر متكيف (فاتح/داكن) | الخيار العام / معارض الأعمال الحديثة |
| `obsidian-cinema` | نمط سينمائي داكن يركز على الفيديو | الروبوتات / العتاد / العروض المرئية |
| `academic-editorial` | تصميم مجلات هادئ ودافئ | القبول الجامعي / الأبحاث / اللجان |
| `blueprint-tech` | شبكة هندسية وأرقام أحادية العرض | الميكانيك / الإلكترونيات / الأنظمة المدمجة |

استخدم `--lang` لاختيار اللغة (`zh-CN`, `zh-TW`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` مع دعم RTL) أو `auto` لاكتشاف لغة المتصفح تلقائياً، مع دعم روابط `?lang=en` وحقول `"i18n"` الاختيارية في `projects.json`.

---

إذا وفّر عليك هذا القالب الوقت، يسعدنا دعمك بـ ⭐ Star!

## License

[MIT](../LICENSE)
