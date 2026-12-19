import os, glob, shutil, re

# 1. البحث عن أحدث صورة محفوظة في مجلد التنزيلات بالجوال ونسخها لمجلد static
candidates = []
for folder in ["/sdcard/Download", "/sdcard/Pictures", os.path.expanduser("~/Downloads"), os.path.expanduser("~/storage/downloads"), os.path.expanduser("~/storage/pictures")]:
    if os.path.isdir(folder):
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
            candidates.extend(glob.glob(os.path.join(folder, ext)))

assert candidates, "لم يتم العثور على الصورة في مجلد التنزيلات! احفظ الصورة في الجوال أولاً ثم أعد التشغيل."
latest_img = max(candidates, key=os.path.getmtime)
os.makedirs("static", exist_ok=True)
shutil.copy2(latest_img, "static/royal_post_exact.png")
print("COPIED_EXACT_IMAGE:", latest_img)

# 2. تطبيق الصورة نفسها طبق الأصل في صفحة الدخول templates/login.html
h = open("templates/login.html", encoding="utf-8").read()

# تنظيف التنسيقات السابقة واستبدالها بعرض الصورة نفسها طبق الأصل + نموذج الدخول الزجاجي
h = re.sub(r'<style>\s*body\s*\{.*?</style>\s*', '', h, flags=re.S)
h = re.sub(r'<div style="text-align:center;margin:6px auto 16px auto;">.*?</div>\s*</div>', '', h, flags=re.S)

exact_css = """<style>
body {
  background: #140526 !important;
  margin: 0 !important;
  padding: 10px !important;
  min-height: 100vh !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
}
.exact-post-wrap {
  width: 100%;
  max-width: 440px;
  border-radius: 26px;
  overflow: hidden;
  border: 2px solid #ffd700;
  box-shadow: 0 12px 35px rgba(0,0,0,0.75), 0 0 25px rgba(255,215,0,0.3);
  background: #1c0836;
  margin-bottom: 12px;
}
.exact-post-wrap img {
  width: 100%;
  height: auto;
  display: block;
}
.login-card, .card, form {
  width: 100% !important;
  max-width: 440px !important;
  background: rgba(28, 10, 52, 0.92) !important;
  border: 1.5px solid rgba(255, 215, 0, 0.65) !important;
  border-radius: 24px !important;
  box-shadow: 0 10px 30px rgba(0,0,0,0.65) !important;
  margin-top: 0 !important;
}
</style>
</head>"""

h = h.replace("</head>", exact_css, 1)

# وضع الصورة نفسها طبق الأصل في أعلى الصفحة قبل بطاقة الدخول مباشرةً
exact_banner = '<div class="exact-post-wrap"><img src="/static/royal_post_exact.png" alt="منصة ش • عالمك الخاص"></div>\n'
h = re.sub(r'(<body[^>]*>)', r'\1\n' + exact_banner, h, count=1)

# إزالة الدائرة البنفسجية القديمة من داخل النموذج حتى لا تتكرر تحت الصورة
h = re.sub(r'<div[^>]*class="[^"]*logo[^"]*"[^>]*>.*?</div>', '', h, flags=re.S)
h = h.replace("منصة ش • عالمك الخاص", "")

open("templates/login.html", "w", encoding="utf-8").write(h)
print("EXACT_POST_APPLIED_TO_LOGIN_100_OK")
