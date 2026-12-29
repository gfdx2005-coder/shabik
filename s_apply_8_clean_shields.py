import os, glob, re
from PIL import Image

# 1. جلب آخر 8 صور محمّلة من مجلد Download (الأقدم إلى الأحدث = ر1 إلى ر8)
dl_dirs = ["/sdcard/Download", "/storage/emulated/0/Download", os.path.expanduser("~/Downloads")]
imgs = []
for d in dl_dirs:
    if os.path.isdir(d):
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
            imgs.extend(glob.glob(os.path.join(d, ext)))
        if imgs:
            break

imgs = sorted(imgs, key=os.path.getmtime)[-8:]
assert len(imgs) == 8, f"Found {len(imgs)} images in Download, expected 8!"

os.makedirs("static/ranks", exist_ok=True)
for idx, src_path in enumerate(imgs, start=1):
    im = Image.open(src_path).convert("RGBA").resize((420, 420), Image.LANCZOS)
    im.save(f"static/ranks/r{idx}.png", "PNG")
    print(f"SAVED_CLEAN_R{idx}_FROM_{os.path.basename(src_path)}")

# 2. تحديث التدرج السريع للمستويات الثمانية + العبارات الديناميكية + خلفية المنصة #0f172a في sh_social_api.py
s = open("sh_social_api.py", encoding="utf-8").read()

# تحديث دالة حساب الرتبة والمستوى والعبارات الديناميكية السريعة
new_rank_block = '''def _rank_meta(lv, pts=0):
    if lv >= 200 or pts >= 4000000:
        return (8, "قمة ش", "👑", "#ef4444", "linear-gradient(90deg,#7f1d1d,#dc2626,#ffd700)", "الحد الأقصى 👑 • أعلى رتبة ملكية في شابك 💎", 100)
    elif lv >= 140:
        pct = min(99, max(5, int(((lv - 140) / 60) * 100)))
        return (7, "عميد ش", "♦️", "#f87171", "linear-gradient(90deg,#991b1b,#ef4444,#fbbf24)", "تم فتح الماسة الحمراء الملكية ♦️ • الطريق نحو قمة ش 👑", pct)
    elif lv >= 90:
        pct = min(99, max(5, int(((lv - 90) / 50) * 100)))
        return (6, "زعيم ش", "🔥", "#fbbf24", "linear-gradient(90deg,#b45309,#f59e0b,#fde047)", "تم فتح 4 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥", pct)
    elif lv >= 55:
        pct = min(99, max(5, int(((lv - 55) / 35) * 100)))
        return (5, "نخبة ش", "🏆", "#ffd700", "linear-gradient(90deg,#ca8a04,#eab308,#fef08a)", "تم فتح 3 ماسات 💎 • الطريق نحو 4 ماسات 🔥", pct)
    elif lv >= 30:
        pct = min(99, max(5, int(((lv - 30) / 25) * 100)))
        return (4, "متألق ش", "✨", "#38bdf8", "linear-gradient(90deg,#0284c7,#38bdf8,#ffd700)", "تم فتح ماستان 💎💎 • الطريق نحو 3 ماسات 🏆", pct)
    elif lv >= 15:
        pct = min(99, max(5, int(((lv - 15) / 15) * 100)))
        return (3, "نجم ش", "💎", "#7dd3fc", "linear-gradient(90deg,#0369a1,#38bdf8,#bae6fd)", "تم فتح الماسة الأولى 💎 • الطريق نحو الماستان ✨", pct)
    elif lv >= 7:
        pct = min(99, max(5, int(((lv - 7) / 8) * 100)))
        return (2, "فضي ش", "✨", "#e2e8f0", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)", "تم فتح الدرع الفضي ✨ • الطريق نحو الماسة الأولى 💎", pct)
    else:
        pct = min(99, max(8, int((lv / 7) * 100)))
        return (1, "بداية ش", "👑", "#f59e0b", "linear-gradient(90deg,#78350f,#d97706,#fcd34d)", "بداية الرحلة الملكية 👑 • الطريق نحو الدرع الفضي", pct)
'''

if "def _rank_meta(" in s:
    s = re.sub(r"def _rank_meta\(.*?\n(?=\ndef |\n@|\nclass )", new_rank_block + "\n", s, flags=re.DOTALL)
else:
    s = new_rank_block + "\n" + s

# تحديث رقم النسخة ?v=2026 لفرض التحديث الفوري للصور الثمانية الجديدة وإزالة أي قناع قص قديم
s = re.sub(r"/static/ranks/r\{idx\}\.png\?v=\d+", "/static/ranks/r{idx}.png?v=2026", s)
s = re.sub(r"width:260px;height:260px;object-fit:contain", "width:265px;height:265px;object-fit:contain;border-radius:22px", s)

# تحديث نطاقات المستويات في دليل الرتب الثمانية (؟)
s = s.replace("0 — 1,499 نقطة وَهَج", "المستويات 1 — 6 (البرونزي)")
s = s.replace("1,500 — 9,999 نقطة وَهَج", "المستويات 7 — 14 (الفضي اللؤلؤي)")
s = s.replace("10,000 — 49,999 نقطة وَهَج", "المستويات 15 — 29 (الماسة الأولى)")
s = s.replace("50,000 — 149,999 نقطة وَهَج", "المستويات 30 — 54 (ماستان)")
s = s.replace("150,000 — 399,999 نقطة وَهَج", "المستويات 55 — 89 (3 ماسات)")
s = s.replace("400,000 — 1,499,999 نقطة وَهَج", "المستويات 90 — 139 (4 ماسات)")
s = s.replace("1,500,000 — 3,999,999 نقطة وَهَج", "المستويات 140 — 199 (الياقوتة الحمراء)")
s = s.replace("4,000,000 نقطة وَهَج (القمة الملكية)", "المستوى 200 (القمة الملكية الحمراء)")
s = re.sub(r"\?v=\d+' style='width:48px", "?v=2026' style='width:48px", s)

open("sh_social_api.py", "w", encoding="utf-8").write(s)

# 3. توحيد خلفية البطاقة الذهبية في templates/dashboard.html مع خلفية المنصة #0f172a
dash = open("templates/dashboard.html", encoding="utf-8").read()
dash = dash.replace("rgba(20,8,38,.82)", "#0f172a")
open("templates/dashboard.html", "w", encoding="utf-8").write(dash)

import app
print("ALL_8_NEW_SHIELDS_AND_FAST_LEVELS_APPLIED_100_OK")
