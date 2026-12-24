s = open("sh_social_api.py", encoding="utf-8").read()

# 1. تقوية دالة جلب الصورة _get_av لتقرأ من كافة الجداول والأعمدة
old_gav = '''def _get_av(c, pin):
    r = c.execute("SELECT av FROM sh_avatars WHERE pin=?", (str(pin),)).fetchone()
    if r and r[0]: return r[0]
    try:
        cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
        for col in ("avatar", "photo", "profile_pic", "img", "pic"):
            if col in cols:
                u = c.execute(f"SELECT {col} FROM users WHERE pin=?", (str(pin),)).fetchone()
                if u and u[0]: return str(u[0])
    except Exception: pass
    return ""'''

new_gav = '''def _get_av(c, pin):
    r = c.execute("SELECT av FROM sh_avatars WHERE pin=?", (str(pin),)).fetchone()
    if r and r[0]: return str(r[0])
    try:
        cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
        for col in ("avatar", "photo", "profile_pic", "img", "pic", "image", "avatar_url"):
            if col in cols:
                u = c.execute(f"SELECT {col} FROM users WHERE pin=?", (str(pin),)).fetchone()
                if u and u[0] and str(u[0]).strip(): return str(u[0]).strip()
    except Exception: pass
    return ""'''

assert old_gav in s, "GAV_ERR"
s = s.replace(old_gav, new_gav, 1)

# 2. إضافة أنيميشن الوسام المتحرك المتوهج + رقم المستوى في صفحة زيارة البروفايل
old_rk = 'rk = "قمة ش 👑" if lv >= 100 else ("نخبة 💎" if lv >= 80 else f"المستوى {lv}")'
new_rk = 'rk = f"👑 وسام المؤسس الأعلى • المستوى {lv}" if lv >= 100 else (f"💎 وسام النخبة الذهبي • المستوى {lv}" if lv >= 80 else f"⭐ وسام التميز • المستوى {lv}")'
assert old_rk in s, "RK_ERR"
s = s.replace(old_rk, new_rk, 1)

old_head = "<title>{nk}</title></head>"
new_head = "<title>{nk}</title><style>@keyframes shMedalGlow{{0%,100%{{box-shadow:0 0 8px rgba(255,215,0,.35);transform:scale(1)}}50%{{box-shadow:0 0 18px rgba(255,215,0,.85);transform:scale(1.03)}}}}.sh-medal-anim{{display:inline-block;padding:4px 12px;border-radius:999px;background:rgba(255,215,0,.14);border:1px solid #ffd700;animation:shMedalGlow 2.2s infinite ease-in-out}}</style></head>"
assert old_head in s, "HEAD_ERR"
s = s.replace(old_head, new_head, 1)

s = s.replace("<div style='color:#ffd700;font-size:13px;font-weight:800'>{rk} • ● متصل</div>",
              "<div style='margin:6px 0'><span class='sh-medal-anim' style='color:#ffe875;font-size:12px;font-weight:900'>{rk}</span> <span style='color:#4ade80;font-size:12px'>• ● متصل</span></div>")

open("sh_social_api.py", "w", encoding="utf-8").write(s)
print("STEP_1_AVATAR_AND_ANIMATED_MEDAL_100_OK")
