import os, sqlite3, hashlib, random, time
from flask import Flask, request, session, redirect
app = Flask(__name__)
app.secret_key = "shabik_360_final"
DB = "/tmp/shabik360.db"
def db():
    c = sqlite3.connect(DB, timeout=30)
    c.row_factory = sqlite3.Row
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(pin TEXT PRIMARY KEY,username TEXT UNIQUE,pw TEXT,topic TEXT DEFAULT 'متصل الآن في شابك',sub TEXT DEFAULT 'عضو جديد',avatar TEXT DEFAULT '',locked INT DEFAULT 0,pts INT DEFAULT 0,online INT DEFAULT 0,room INT DEFAULT 0,last_seen REAL DEFAULT 0,gold INT DEFAULT 0,fish INT DEFAULT 0,ship INT DEFAULT 0);
    CREATE TABLE IF NOT EXISTS msgs(id INTEGER PRIMARY KEY AUTOINCREMENT,room INT,pin TEXT,username TEXT,text TEXT);
    CREATE TABLE IF NOT EXISTS friends(u1 TEXT,u2 TEXT,status INT,PRIMARY KEY(u1,u2));
    CREATE TABLE IF NOT EXISTS pms(id INTEGER PRIMARY KEY AUTOINCREMENT,sender TEXT,receiver TEXT,text TEXT);
    CREATE TABLE IF NOT EXISTS notifs(id INTEGER PRIMARY KEY AUTOINCREMENT,pin TEXT,text TEXT,from_pin TEXT);
    CREATE TABLE IF NOT EXISTS visits(id INTEGER PRIMARY KEY AUTOINCREMENT,profile_pin TEXT,visitor_pin TEXT,ts REAL);
    CREATE TABLE IF NOT EXISTS photos(id INTEGER PRIMARY KEY AUTOINCREMENT,pin TEXT,url TEXT,likes INT DEFAULT 0);
    """)
    return c
ROOMS = [
    (1, "روم السعودية العام", "بيت الجميع.. هنا يجتمع الأحباب من كل مكان 🇸🇦"),
    (2, "روم أهل الشمال", "يا هلا بريحة الهيل والكرم.. مجلس أهل الشمال 🏔️"),
    (3, "روم أهل الجنوب", "مرحباً ألف.. أصالة الجود ونسيم السحاب ☁️"),
    (4, "روم أهل نجد والرياض", "قلب المملكة النابض.. سوالف العز والأصالة 🌴"),
    (5, "روم أهل الغربية والحجاز", "أهلاً وسهلاً.. أنس البحر وليالي الحجاز الجميلة 🌊"),
    (6, "روم أهل الشرقية", "حياكم الله.. نسمة الخليج وملتقى الطيبين ⚓"),
    (7, "روم حائل والقصيم", "دار الكرم والطيب.. القهوة جاهزة والباب مفتوح ☕"),
    (8, "روم الخليج العربي", "خليجنا واحد.. أخوة تجمعنا ومحبة تدوم 🤝"),
    (9, "روم خواطر وبوح", "مساحة هادئة.. اكتب ما في قلبك ودع الحروف تتكلم ✍️"),
    (10, "روم الشعر والقصيد", "ديوان العرب.. صح لسانك وهات جزيل الأبيات 📜"),
    (11, "روم السوالف والوناسة", "وسّع صدرك.. ضحك وسوالف بدون تكلف 😄"),
    (12, "روم المسابقات والألغاز", "اختبر ذكاءك.. تحديات سريعة وجوائز نجوم 🏆"),
    (13, "روم هامور شابك", "بورصة التجار.. راقب السوق ونافس على الصدارة 📈"),
    (14, "روم التقنية والجوالات", "عالم الذكاء.. أخبار التطبيقات وحلول الجوالات 📱"),
    (15, "روم الترحيب والأصدقاء الجدد", "توّ ما نور شابك.. عرفنا بنفسك وابدأ صداقاتك ✨")
]
SHIPS = [("قارب صيد خشبي",0),("مركب متقدم",1000000),("مركب ثلجي",2500000),("حفارة",4000000),("معرض البحرية",10000000),("مركز أبحاث السفن",60000000),("غواصة",80000000),("غواصة نجمة ⭐",150000000),("غواصة نجمتين ⭐⭐",300000000),("غواصة ثلاث نجوم ⭐⭐⭐",600000000),("غواصة أربع نجوم ⭐⭐⭐⭐",1200000000),("غواصة خمس نجوم ⭐⭐⭐⭐⭐",2500000000)]
def rank_icons(pts):
    stars = pts // 10
    if stars <= 0: return ""
    crowns, rem = divmod(stars, 125)
    suns, rem = divmod(rem, 25)
    moons, st = divmod(rem, 5)
    return ("👑"*crowns) + ("☀️"*suns) + ("🌙"*moons) + ("⭐"*st)
def sync_user(c):
    now = time.time()
    c.execute("UPDATE users SET online=0, room=0 WHERE online=1 AND (? - last_seen) > 3600", (now,))
    pin = session.get("pin")
    if not pin: return None
    u = c.execute("SELECT * FROM users WHERE pin=?", (pin,)).fetchone()
    if not u: session.clear(); return None
    c.execute("UPDATE users SET online=1, last_seen=?, pts=pts+1 WHERE pin=?", (now, pin))
    c.commit()
    return c.execute("SELECT * FROM users WHERE pin=?", (pin,)).fetchone()
def room_name(rid):
    for r, n, _ in ROOMS:
        if r == rid: return n
    return ""
def status_badge(u):
    if not u["online"]: return "<span style='color:#94a3b8'>⚪ غير متصل</span>"
    if u["room"] > 0: return f"<span style='color:#38bdf8'>📍 متواجد في: {room_name(u['room'])}</span>"
    return "<span style='color:#22c55e'>🟢 متصل الآن</span>"
CSS = """<style>
body{margin:0;font-family:Tahoma,Arial;background:#f1f5f9;color:#0f172a;padding-bottom:65px}
.top{background:linear-gradient(90deg,#1e293b,#334155);color:#fff;padding:12px 14px;display:flex;justify-content:space-between;align-items:center;font-weight:bold;position:sticky;top:0;z-index:10}
.brand{background:linear-gradient(90deg,#ec4899,#8b5cf6,#f59e0b);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:19px;font-weight:900}
.box{max-width:520px;margin:12px auto;background:#fff;border-radius:10px;border:1px solid #cbd5e1;overflow:hidden;box-shadow:0 2px 6px rgba(0,0,0,0.06)}
.btn{display:block;width:100%;padding:12px;border:none;border-radius:8px;font-size:15px;font-weight:bold;cursor:pointer;text-align:center;text-decoration:none;box-sizing:border-box}
.b-purp{background:#7e22ce;color:#fff}.b-wht{background:#fff;color:#0f172a;border:1px solid #cbd5e1;margin-top:6px}.b-red{background:#dc2626;color:#fff;padding:5px 10px;font-size:12px;width:auto}
input,select{width:100%;box-sizing:border-box;padding:11px;margin:6px 0;border:1px solid #cbd5e1;border-radius:8px;font-size:14px}
.nav{position:fixed;bottom:0;left:0;right:0;background:#1e293b;display:flex;border-top:2px solid #0284c7;z-index:20}
.nav a{flex:1;color:#cbd5e1;text-decoration:none;text-align:center;padding:8px 2px;font-size:12px;font-weight:bold}
.nav a.act{background:#0284c7;color:#fff}
.row{display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border-bottom:1px solid #e2e8f0;text-decoration:none;color:inherit}
</style>"""
def page(title, body, tab="home", back=""):
    bk = f"<a href='{back}' class='btn b-red'>‹ رجوع</a>" if back else "<a href='/logout' class='btn b-red'>خروج</a>"
    return f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{title}</title>{CSS}</head><body><div class='top'><span class='brand'>🌐 {title}</span>{bk}</div>{body}<div class='nav'><a href='/' class='{'act' if tab=='home' else ''}'>🏠 الرئيسية</a><a href='/rooms' class='{'act' if tab=='rooms' else ''}'>💬 شات (15)</a><a href='/hamoor' class='{'act' if tab=='hamoor' else ''}'>🐋 هامور</a><a href='/me' class='{'act' if tab=='me' else ''}'>👤 ملفي</a></div></body></html>"
@app.route("/", methods=["GET","POST"])
def index():
    c = db(); err = ""
    if request.method == "POST":
        u, p, act = (request.form.get("u") or "").strip(), (request.form.get("p") or "").strip(), request.form.get("act")
        if len(u)<2 or len(p)<4: err = "الاسم حرفان وكلمة المرور 4 أحرف"
        else:
            pw = hashlib.sha256(p.encode()).hexdigest()
            if act == "reg":
                if c.execute("SELECT 1 FROM users WHERE username=?", (u,)).fetchone(): err = "الاسم مستخدم مسبقاً"
                else:
                    pin = "".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))
                    c.execute("INSERT INTO users(pin,username,pw,online,last_seen) VALUES(?,?,?,1,?)", (pin,u,pw,time.time())); c.commit()
                    session["pin"] = pin; return redirect("/")
            else:
                r = c.execute("SELECT pin FROM users WHERE username=? AND pw=?", (u,pw)).fetchone()
                if r: session["pin"] = r["pin"]; return redirect("/")
                err = "بيانات الدخول غير صحيحة"
    me = sync_user(c)
    if not me:
        return f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>شابك</title>{CSS}</head><body><div class='top'><span class='brand'>🌐 شابك</span></div><form method='POST' class='box' style='padding:20px'><h3 style='text-align:center;margin-top:0'>دخول شابك</h3><input name='u' placeholder='اسم المستخدم' required><input name='p' type='password' placeholder='كلمة المرور (4+)' required><button class='btn b-purp' name='act' value='login'>تسجيل الدخول</button><button class='btn b-wht' name='act' value='reg'>حساب جديد وتفعيل</button><p style='color:#dc2626;text-align:center'>{err}</p></form></body></html>"
    celebs = "".join([f"<a href='/u/{x['pin']}' style='text-align:center;text-decoration:none;color:#0f172a;min-width:65px'><img src='{x['avatar'] or "https://ui-avatars.com"+x['username']}' style='width:52px;height:52px;border-radius:8px;border:1px solid #cbd5e1;object-fit:cover'><br><small><b>{x['username'][:8]}</b></small></a>" for x in c.execute("SELECT * FROM users ORDER BY pts DESC LIMIT 10").fetchall()])
    notifs = c.execute("SELECT * FROM notifs WHERE pin=? ORDER BY id DESC LIMIT 10", (me["pin"],)).fetchall()
    n_html = "".join([f"<div class='row'><span>🔔 {n['text']}</span><a href='/u/{n['from_pin']}' style='color:#0284c7'>عرض</a></div>" for n in notifs])
    top_ph = "".join([f"<div style='text-align:center'><img src='{x['url']}' style='width:95px;height:95px;border-radius:8px;object-fit:cover'><br><a href='/like/{x['id']}' style='font-size:12px;text-decoration:none'>❤️ {x['likes']}</a></div>" for x in c.execute("SELECT * FROM photos ORDER BY likes DESC LIMIT 6").fetchall()])
    b = f"<div class='box' style='padding:14px'><div style='display:flex;gap:12px;align-items:center'><img src='{me['avatar'] or "https://ui-avatars.com"}' style='width:64px;height:64px;border-radius:8px;border:1px solid #94a3b8;object-fit:cover'><div><b>{me['username']}</b> <span style='color:#0284c7'>PIN: {me['pin']}</span><br><small>{me['topic']}</small><br>{rank_icons(me['pts']) or '<small style=\"color:#d97706\">عضو جديد</small>'}</div></div></div><div class='box'><div style='background:#e2e8f0;padding:8px 14px;font-weight:bold'>🌟 مشاهير شابك</div><div style='display:flex;gap:10px;overflow-x:auto;padding:12px'>{celebs}</div></div><div class='box'><div style='background:#e2e8f0;padding:8px 14px;font-weight:bold;display:flex;justify-content:space-between'><span>🔔 التنبيهات ({len(notifs)})</span><a href='/clear_notifs' style='color:#dc2626;font-size:12px'>حذف التنبيهات</a></div>{n_html or '<div style=\"padding:12px;color:#64748b;text-align:center\">لا توجد تنبيهات جديدة</div>'}</div><div class='box'><div style='background:#e2e8f0;padding:8px 14px;font-weight:bold'>📸 أشهر الصور</div><div style='display:flex;gap:8px;overflow-x:auto;padding:12px'>{top_ph or '<small style=\"color:#64748b\">أضف صورة من ملفك الشخصي لتظهر هنا</small>'}</div></div>"
    return page("شابك", b, "home")
@app.route("/logout")
def logout():
    if "pin" in session:
        c = db(); c.execute("UPDATE users SET online=0, room=0 WHERE pin=?", (session["pin"],)); c.commit()
    session.clear(); return redirect("/")
@app.route("/clear_notifs")
def clear_notifs():
    if "pin" in session:
        c = db(); c.execute("DELETE FROM notifs WHERE pin=?", (session["pin"],)); c.commit()
    return redirect("/")
@app.route("/like/<int:pid>")
def like_ph(pid):
    c = db(); c.execute("UPDATE photos SET likes=likes+1 WHERE id=?", (pid,)); c.commit()
    return redirect("/")
@app.route("/rooms")
def rooms():
    c = db(); me = sync_user(c)
    if not me: return redirect("/")
    c.execute("UPDATE users SET room=0 WHERE pin=?", (me["pin"],)); c.commit()
    h = "".join([f"<a href='/room/{r}' class='row'><div><b>{n}</b><br><small style='color:#64748b'>{d}</small></div><span style='background:#0284c7;color:#fff;padding:4px 8px;border-radius:6px;font-size:12px'>{c.execute('SELECT COUNT(*) FROM users WHERE online=1 AND room=?',(r,)).fetchone()[0]} / 100</span></a>" for r,n,d in ROOMS])
    return page("غرف الشات", f"<div class='box'>{h}</div>", "rooms")
@app.route("/room/<int:rid>", methods=["GET","POST"])
def room_view(rid):
    c = db(); me = sync_user(c)
    if not me: return redirect("/")
    cnt = c.execute("SELECT COUNT(*) FROM users WHERE online=1 AND room=? AND pin!=?", (rid, me["pin"])).fetchone()[0]
    if cnt >= 100: return page("الروم ممتلئ", "<div class='box' style='padding:20px;text-align:center'>عذراً، هذا الروم ممتلئ (100/100). جرب روماً آخر!</div>", "rooms", "/rooms")
    c.execute("UPDATE users SET room=?, online=1 WHERE pin=?", (rid, me["pin"])); c.commit()
    if request.method == "POST":
        t = (request.form.get("t") or "").strip()[:250]
        if t: c.execute("INSERT INTO msgs(room,pin,username,text) VALUES(?,?,?,?)", (rid,me["pin"],me["username"],t)); c.commit()
        return redirect(f"/room/{rid}")
    us = c.execute("SELECT * FROM users WHERE online=1 AND room=? ORDER BY pts DESC", (rid,)).fetchall()
    u_bar = "".join([f"<a href='/u/{x['pin']}' style='background:#e2e8f0;padding:4px 8px;border-radius:6px;text-decoration:none;color:#0f172a;font-size:12px;white-space:nowrap'>{rank_icons(x['pts'])} <b>{x['username']}</b></a>" for x in us])
    ms = "".join([f"<div style='padding:8px;border-bottom:1px solid #f1f5f9'><a href='/u/{x['pin']}' style='color:#0284c7;font-weight:bold;text-decoration:none'>{x['username']} ({x['pin']}):</a> {x['text']}</div>" for x in c.execute("SELECT * FROM msgs WHERE room=? ORDER BY id DESC LIMIT 30", (rid,)).fetchall()][::-1])
    b = f"<div class='box'><div style='background:#e2e8f0;padding:8px 12px;font-size:13px'><b>المتواجدون ({len(us)}/100):</b><div style='display:flex;gap:6px;overflow-x:auto;margin-top:6px'>{u_bar}</div></div><div style='height:270px;overflow-y:auto;padding:8px'>{ms or '<p style=\"color:#94a3b8;text-align:center\">ابدأ المحادثة الآن...</p>'}</div><form method='POST' style='display:flex;gap:6px;padding:8px;background:#f8fafc'><input name='t' placeholder='اكتب رسالتك...' required style='margin:0'><button class='btn b-purp' style='width:85px'>إرسال</button></form></div>"
    return page(room_name(rid), b, "rooms", "/rooms")
@app.route("/u/<pin>", methods=["GET","POST"])
def profile(pin):
    c = db(); me = sync_user(c)
    if not me: return redirect("/")
    u = c.execute("SELECT * FROM users WHERE pin=?", (pin,)).fetchone()
    if not u: return redirect("/")
    if pin != me["pin"]:
        c.execute("INSERT INTO visits(profile_pin,visitor_pin,ts) VALUES(?,?,?)", (pin, me["pin"], time.time())); c.commit()
    if request.method == "POST" and pin != me["pin"]:
        act = request.form.get("act")
        if act == "add":
            c.execute("INSERT OR IGNORE INTO friends VALUES(?,?,1)", (me["pin"], pin))
            c.execute("INSERT INTO notifs(pin,text,from_pin) VALUES(?,?,?)", (pin, f"{me['username']} أضافك كصديق", me["pin"])); c.commit()
        elif act == "pm":
            t = (request.form.get("t") or "").strip()[:250]
            if t:
                c.execute("INSERT INTO pms(sender,receiver,text) VALUES(?,?,?)", (me["pin"], pin, t))
                c.execute("INSERT INTO notifs(pin,text,from_pin) VALUES(?,?,?)", (pin, f"رسالة خاصة من {me['username']}: {t[:30]}", me["pin"])); c.commit()
        return redirect(f"/u/{pin}")
    top_info = f"<div style='padding:14px;display:flex;justify-content:space-between;align-items:flex-start'><div style='display:flex;gap:12px'><img src='{u['avatar'] or "https://ui-avatars.com"}' style='width:72px;height:72px;border-radius:6px;border:1px solid #94a3b8;object-fit:cover'><div><b style='font-size:17px'>{u['username']}</b><br><span style='color:#0284c7;font-size:13px'>{u['sub']}</span><br><small>‹ {u['topic']}</small><br>{status_badge(u)}<br>{rank_icons(u['pts'])}</div></div><div style='text-align:left'><small>رمز PIN</small><br><b style='color:#0284c7'>{u['pin']}</b></div></div>"
    acts = "" if pin == me["pin"] else f"<form method='POST' style='padding:0 14px 14px'><button name='act' value='add' class='btn b-purp'>إضف كصديق</button><div style='display:flex;gap:6px;margin-top:8px'><input name='t' placeholder='اكتب رسالة خاصة...' style='margin:0'><button name='act' value='pm' class='btn b-wht' style='width:120px;margin:0'>إرسال رسالة</button></div></form>"
    if u["locked"] and pin != me["pin"]:
        extra = "<div style='padding:16px;text-align:center;color:#dc2626;font-weight:bold;border-top:1px solid #e2e8f0'>بيانات هذا البروفايل خاصة.</div>"
    else:
        fc = c.execute("SELECT COUNT(*) FROM friends WHERE u1=? OR u2=?", (pin,pin)).fetchone()[0]
        pc = c.execute("SELECT COUNT(*) FROM photos WHERE pin=?", (pin,)).fetchone()[0]
        pms = "".join([f"<div style='padding:8px;border-bottom:1px solid #f1f5f9;font-size:13px'><b>{x['sender']}:</b> {x['text']}</div>" for x in c.execute("SELECT * FROM pms WHERE receiver=? OR sender=? ORDER BY id DESC LIMIT 10", (me["pin"],me["pin"])).fetchall()])
        extra = f"<div style='background:#e2e8f0;padding:6px 14px;font-weight:bold;font-size:13px'>- الخيارات</div><div class='row'><span>‹ الأصدقاء</span><span>({fc})</span></div><div class='row'><span>‹ صور</span><span>({pc})</span></div><div class='row'><span>‹ الحالة</span><span>(1)</span></div>{pms if pin==me['pin'] else ''}"
    return page(u["username"], f"<div class='box'>{top_info}{acts}{extra}</div>", "me", "/")
@app.route("/me", methods=["GET","POST"])
def my_profile():
    c = db(); me = sync_user(c)
    if not me: return redirect("/")
    if request.method == "POST":
        if request.form.get("act") == "save":
            t = (request.form.get("topic") or "").strip()[:80]
            s = (request.form.get("sub") or "").strip()[:50]
            av = (request.form.get("avatar") or "").strip()
            lk = 1 if request.form.get("locked") else 0
            c.execute("UPDATE users SET topic=?, sub=?, avatar=?, locked=? WHERE pin=?", (t,s,av,lk,me["pin"])); c.commit()
        elif request.form.get("act") == "add_ph":
            url = (request.form.get("url") or "").strip()
            if url: c.execute("INSERT INTO photos(pin,url) VALUES(?,?)", (me["pin"],url)); c.commit()
        return redirect("/me")
    vs = "".join([f"<a href='/u/{x['visitor_pin']}' class='row'><span>👁️ زائر: {x['visitor_pin']}</span><small>عرض البروفايل</small></a>" for x in c.execute("SELECT DISTINCT visitor_pin FROM visits WHERE profile_pin=? ORDER BY id DESC LIMIT 10", (me["pin"],)).fetchall()])
    b = f"<div class='box' style='padding:14px'><div style='display:flex;justify-content:space-between;align-items:center'><b>{me['username']} ({me['pin']})</b><a href='/u/{me['pin']}' style='color:#0284c7;font-size:13px'>معاينة بروفايلي</a></div><form method='POST'><label><small>التوبيك (الحالة):</small></label><input name='topic' value='{me['topic']}'><label><small>الوصف أسفل الاسم:</small></label><input name='sub' value='{me['sub']}'><label><small>رابط الصورة الشخصية:</small></label><input name='avatar' value='{me['avatar']}' placeholder='https://...'><label style='display:flex;align-items:center;gap:8px;margin:8px 0'><input type='checkbox' name='locked' style='width:auto' {'checked' if me['locked'] else ''}> <span>قفل الملف الشخصي (إظهار: بيانات هذا البروفايل خاصة)</span></label><button name='act' value='save' class='btn b-purp'>حفظ التعديلات</button></form></div><div class='box' style='padding:14px'><b>📸 إضافة صورة لأشهر الصور</b><form method='POST' style='display:flex;gap:6px;margin-top:6px'><input name='url' placeholder='رابط الصورة https://...' style='margin:0'><button name='act' value='add_ph' class='btn b-purp' style='width:90px;margin:0'>نشر</button></form></div><div class='box'><div style='background:#e2e8f0;padding:8px 14px;font-weight:bold'>👣 آخر الزوار</div>{vs or '<div style=\"padding:12px;color:#64748b;text-align:center\">لا يوجد زوار بعد</div>'}</div>"
    return page("تعديل ملفي", b, "me")
@app.route("/hamoor", methods=["GET","POST"])
def hamoor():
    c = db(); me = sync_user(c)
    if not me: return redirect("/")
    lvl = me["ship"]
    price = random.randint(15, 45) + (lvl * 25)
    whale = (lvl >= 6 and random.randint(1, 5) == 1)
    if request.method == "POST":
        act = request.form.get("act")
        if act == "fish":
            catch = random.randint(5, 15) * (lvl + 1) * (5 if whale else 1)
            c.execute("UPDATE users SET fish=fish+? WHERE pin=?", (catch, me["pin"])); c.commit()
        elif act == "sell" and me["fish"] > 0:
            earn = me["fish"] * price
            c.execute("UPDATE users SET gold=gold+?, fish=0, pts=pts+2 WHERE pin=?", (earn, me["pin"])); c.commit()
        elif act == "up" and lvl + 1 < len(SHIPS):
            cost = SHIPS[lvl + 1][1]
            if me["gold"] >= cost:
                c.execute("UPDATE users SET gold=gold-?, ship=ship+1, pts=pts+10 WHERE pin=?", (cost, me["pin"])); c.commit()
        return redirect("/hamoor")
    sname, _ = SHIPS[lvl]
    nxt = f"ترقية إلى {SHIPS[lvl+1][0]} ({SHIPS[lvl+1][1]:,} ذهب)" if lvl + 1 < len(SHIPS) else "وصلت للقمة: غواصة 5 نجوم ⭐⭐⭐⭐⭐"
    top_h = "".join([f"<div class='row'><span><b>{x['username']}</b> ({SHIPS[x['ship']][0]})</span><span style='color:#d97706;font-weight:bold'>🪙 {x['gold']:,}</span></div>" for x in c.execute("SELECT username,gold,ship FROM users ORDER BY gold DESC LIMIT 5").fetchall()])
    b = f"<div class='box' style='background:linear-gradient(180deg,#0c4a6e,#0369a1);color:#fff;padding:16px'><div style='display:flex;justify-content:space-between'><span>🚤 <b>{sname}</b></span><span>🪙 <b>{me['gold']:,}</b> | 🐟 <b>{me['fish']:,}</b></span></div><div style='background:rgba(0,0,0,0.25);padding:12px;border-radius:8px;margin:12px 0;text-align:center'>{'🐋 ظهر الحوت الصيني الأسطوري في المحيط!' if whale else '🌊 المحيط هادئ.. ابدأ الصيد وبع في البورصة'}<br><small>سعر البورصة الحالي للسمكة: <b>{price} ذهب</b></small></div><form method='POST'><button name='act' value='fish' class='btn' style='background:#f59e0b;color:#000'>🎣 ابدأ الصيد الآن</button><button name='act' value='sell' class='btn b-wht' style='margin-top:8px'>💰 بيع كل السمك في البورصة ({me['fish']*price:,} ذهب)</button><button name='act' value='up' class='btn b-purp' style='margin-top:8px'>⬆️ {nxt}</button></form></div><div class='box'><div style='background:#e2e8f0;padding:8px 14px;font-weight:bold'>🏆 هوامير شابك (الأغنى ذهباً)</div>{top_h}</div>"
    return page("هامور شابك", b, "hamoor")

try:
    c = sqlite3.connect(DB if "DB" in globals() else "shabik.db", timeout=30)
    for col in ["last_seen INTEGER DEFAULT 0", "pts INTEGER DEFAULT 0", "is_private INTEGER DEFAULT 0", "topic TEXT DEFAULT ''", "avatar TEXT DEFAULT ''"]:
        try: c.execute("ALTER TABLE users ADD COLUMN " + col)
        except: pass
    c.commit(); c.close()
except: pass


import traceback
@app.errorhandler(Exception)
def show_err(e):
    return "<pre dir=ltr>" + traceback.format_exc() + "</pre>", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
