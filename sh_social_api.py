import os, base64, sqlite3, datetime
from flask import Blueprint, request, jsonify, session
social_bp = Blueprint("social_bp", __name__)
DB = "shabik.db"

def _get_av(c, pin):
    r = c.execute("SELECT av FROM sh_avatars WHERE pin=?", (str(pin),)).fetchone()
    if r and r[0] and str(r[0]).strip(): return str(r[0]).strip()
    try:
        cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
        for col in ("avatar", "photo", "profile_pic", "img", "pic", "image", "avatar_url"):
            if col in cols:
                u = c.execute(f"SELECT {col} FROM users WHERE pin=?", (str(pin),)).fetchone()
                if u and u[0] and str(u[0]).strip(): return str(u[0]).strip()
    except Exception: pass
    return ""

def _me(c):
    mp = str(session.get("pin") or "").strip()
    uid = session.get("user_id")
    if mp:
        u = c.execute("SELECT id,pin,nickname,COALESCE(level,1) FROM users WHERE pin=?", (mp,)).fetchone()
        if u: return str(u[0]), str(u[1]), u[2] or f"PIN {mp}", int(u[3] or 1)
    if uid:
        u = c.execute("SELECT id,pin,nickname,COALESCE(level,1) FROM users WHERE id=?", (uid,)).fetchone()
        if u: return str(u[0]), str(u[1]), u[2] or f"PIN {u[1]}", int(u[3] or 1)
    return "", mp, str(session.get("nickname") or "عضو"), 1

@social_bp.before_app_request
def _init_soc():
    try:
        with sqlite3.connect(DB) as c:
            c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, pin TEXT UNIQUE, nickname TEXT, password TEXT, points INTEGER DEFAULT 0, gold INTEGER DEFAULT 10, level INTEGER DEFAULT 1, role TEXT DEFAULT 'user', banned INTEGER DEFAULT 0, created_at TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS sh_private_msgs (id INTEGER PRIMARY KEY AUTOINCREMENT, from_uid TEXT, from_pin TEXT, from_nick TEXT, to_uid TEXT, to_pin TEXT, to_nick TEXT, body TEXT, media_url TEXT DEFAULT '', media_type TEXT DEFAULT '', is_read INTEGER DEFAULT 0, created_at TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS sh_friends (id INTEGER PRIMARY KEY AUTOINCREMENT, p1 TEXT, p2 TEXT, status TEXT DEFAULT 'pending', UNIQUE(p1,p2))")
            c.execute("CREATE TABLE IF NOT EXISTS sh_privacy (pin TEXT PRIMARY KEY, pm_mode TEXT DEFAULT 'all', prof_lock INTEGER DEFAULT 0)")
            try: c.execute("ALTER TABLE sh_privacy ADD COLUMN prof_lock INTEGER DEFAULT 0")
            except Exception: pass
            c.execute("SELECT 1")
            c.execute("CREATE TABLE IF NOT EXISTS sh_avatars (pin TEXT PRIMARY KEY, av TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS sh_favs (p1 TEXT, p2 TEXT, UNIQUE(p1,p2))")
            c.execute("CREATE TABLE IF NOT EXISTS sh_visitors (id INTEGER PRIMARY KEY AUTOINCREMENT, owner_pin TEXT, visitor_pin TEXT, visitor_nick TEXT, visited_at TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS sh_blocks (p1 TEXT, p2 TEXT, UNIQUE(p1,p2))")
            c.execute("CREATE TABLE IF NOT EXISTS sh_bios (pin TEXT PRIMARY KEY, bio TEXT)")
            try: c.execute("ALTER TABLE sh_private_msgs ADD COLUMN media_url TEXT DEFAULT ''")
            except Exception: pass
            try: c.execute("ALTER TABLE sh_private_msgs ADD COLUMN media_type TEXT DEFAULT ''")
            except Exception: pass
            try: c.execute("ALTER TABLE sh_private_msgs ADD COLUMN view_once INTEGER DEFAULT 0")
            except Exception: pass
            c.execute("INSERT OR IGNORE INTO users (pin,nickname,password,points,gold,level,role,banned) VALUES ('111','مغلق س','founder111',3000000,3000000,100,'founder',0)")
            c.execute("INSERT OR IGNORE INTO users (pin,nickname,password,points,gold,level,role,banned) VALUES ('10','نائب ش','deputy10',2500000,2500000,85,'admin',0)")
            c.commit()
    except Exception: pass

@social_bp.route("/api/social/users")
def s_users():
    q = (request.args.get("q") or "").strip()
    if not q: return jsonify({"ok": True, "users": []})
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        rows = c.execute("SELECT pin,nickname,COALESCE(level,1),COALESCE(points,0) FROM users WHERE pin!=? AND (pin LIKE ? OR nickname LIKE ?) LIMIT 25", (mp, f"%{q}%", f"%{q}%")).fetchall()
        res = []
        for r in rows:
            tp = str(r[0])
            pr = c.execute("SELECT pm_mode FROM sh_privacy WHERE pin=?", (tp,)).fetchone()
            fr = c.execute("SELECT status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
            res.append({"pin":tp,"nickname":r[1] or "عضو","level":int(r[2] or 1),"points":int(r[3] or 0),"avatar":_get_av(c,tp),"pm_mode":pr[0] if pr else "all","friend_status":fr[0] if fr else "none"})
    return jsonify({"ok": True, "users": res})

@social_bp.route("/api/social/card/<qp>")
def s_card(qp):
    q = str(qp or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        u = c.execute("SELECT pin,nickname,COALESCE(level,1),COALESCE(points,0) FROM users WHERE pin=? OR nickname=?", (q, q)).fetchone()
        if not u: return jsonify({"ok": False})
        tp = str(u[0])
        fr = c.execute("SELECT status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
    return jsonify({"ok": True, "pin": tp, "nickname": u[1] or f"PIN {tp}", "level": int(u[2] or 1), "points": int(u[3] or 0), "avatar": _get_av(c, tp), "status": fr[0] if fr else "none"})

@social_bp.route("/api/social/avatar", methods=["POST"])
def s_avatar():
    d = request.get_json(silent=True) or {}
    av = str(d.get("av") or "").strip()
    if not av: return jsonify({"ok": False})
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        if mp:
            c.execute("INSERT OR REPLACE INTO sh_avatars (pin, av) VALUES (?, ?)", (mp, av))
            c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/friend/add", methods=["POST"])
def s_fadd():
    tp = str((request.get_json(silent=True) or {}).get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        if not mp or not tp or tp == mp: return jsonify({"ok": False, "msg": "رمز غير صالح"})
        u = c.execute("SELECT pin,nickname FROM users WHERE pin=? OR nickname=?", (tp, tp)).fetchone()
        if not u: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        if str(u[0]) == mp: return jsonify({"ok": False, "msg": "👑 لا يمكنك إرسال طلب صداقة لنفسك"})
        tp = str(u[0])
        ex_in = c.execute("SELECT id,status FROM sh_friends WHERE p1=? AND p2=?", (tp, mp)).fetchone()
        if ex_in:
            c.execute("UPDATE sh_friends SET status='accepted' WHERE id=?", (ex_in[0],)); c.commit()
            return jsonify({"ok": True, "status": "accepted", "msg": f"تم قبول صداقة {u[1]} وأصبح صديقك المعتمد ✓"})
        ex_out = c.execute("SELECT status FROM sh_friends WHERE p1=? AND p2=?", (mp, tp)).fetchone()
        if ex_out:
            return jsonify({"ok": True, "status": ex_out[0], "msg": "أنتما أصدقاء بالفعل ✓" if ex_out[0]=="accepted" else f"⏳ طلب الصداقة مُرسل مسبقاً إلى {u[1]}"})
        c.execute("INSERT INTO sh_friends (p1,p2,status) VALUES (?,?,'pending')", (mp, tp)); c.commit()
    return jsonify({"ok": True, "msg": f"تم إرسال طلب الصداقة إلى {u[1]} ✓"})

@social_bp.route("/api/social/friend/rej", methods=["POST"])
def s_frej():
    tp = str((request.get_json(silent=True) or {}).get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c); c.execute("DELETE FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)); c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/mark_all_read", methods=["POST"])
def s_mread():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c); c.execute("UPDATE sh_private_msgs SET is_read=1 WHERE to_pin=?", (mp,)); c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/clear_all", methods=["POST"])
def s_clear():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c); c.execute("DELETE FROM sh_private_msgs WHERE to_pin=? OR from_pin=?", (mp, mp, str(mu), str(mu))); c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/fav", methods=["POST"])
def s_fav():
    tp = str((request.get_json(silent=True) or {}).get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        ex = c.execute("SELECT 1 FROM sh_favs WHERE p1=? AND p2=?", (mp, tp)).fetchone()
        if ex: c.execute("DELETE FROM sh_favs WHERE p1=? AND p2=?", (mp, tp)); st = False
        else: c.execute("INSERT OR IGNORE INTO sh_favs (p1,p2) VALUES (?,?)", (mp, tp)); st = True
        c.commit()
    return jsonify({"ok": True, "fav": st})

@social_bp.route("/api/social/privacy", methods=["GET", "POST"])
def s_priv():
    with sqlite3.connect(DB) as c:
        try: c.execute("ALTER TABLE sh_privacy ADD COLUMN prof_lock INTEGER DEFAULT 0")
        except Exception: pass
        _, mp, _, _ = _me(c)
        cur = c.execute("SELECT pm_mode, COALESCE(prof_lock,0) FROM sh_privacy WHERE pin=?", (mp,)).fetchone()
        pm, lk = (cur[0], int(cur[1])) if cur else ("all", 0)
        if request.method == "POST":
            d = request.get_json(silent=True) or {}
            if "pm_mode" in d and d["pm_mode"] in ("all", "friends"): pm = d["pm_mode"]
            if "prof_lock" in d: lk = 1 if int(d["prof_lock"]) == 1 else 0
            c.execute("INSERT OR REPLACE INTO sh_privacy (pin, pm_mode, prof_lock) VALUES (?, ?, ?)", (mp, pm, lk)); c.commit()
            return jsonify({"ok": True, "pm_mode": pm, "prof_lock": lk})
    return jsonify({"ok": True, "pm_mode": pm, "prof_lock": lk})

@social_bp.route("/api/social/prof_status/<qp>")
def s_prof_st(qp):
    with sqlite3.connect(DB) as c:
        try: c.execute("ALTER TABLE sh_privacy ADD COLUMN prof_lock INTEGER DEFAULT 0")
        except Exception: pass
        _, mp, _, _ = _me(c)
        tp = str(qp or "").strip()
        try: c.execute("ALTER TABLE sh_privacy ADD COLUMN prof_lock INTEGER DEFAULT 0")
        except Exception: pass
        cur = c.execute("SELECT COALESCE(prof_lock,0) FROM sh_privacy WHERE pin=?", (tp,)).fetchone()
        lk = int(cur[0]) if cur else 0
        is_fr = bool(c.execute("SELECT 1 FROM sh_friends WHERE ((p1=? AND p2=?) OR (p1=? AND p2=?)) AND status='accepted'", (mp, tp, tp, mp)).fetchone())
    return jsonify({"ok": True, "locked": (lk == 1 and tp != mp and not is_fr)})

@social_bp.route("/api/social/threads")
def s_threads():
    with sqlite3.connect(DB) as c:
        _, mp, mn, ml = _me(c)
        rows = c.execute("SELECT id,from_pin,from_nick,to_pin,to_nick,body,media_type,is_read,created_at FROM sh_private_msgs WHERE to_pin=? OR from_pin=? ORDER BY id DESC LIMIT 100", (mp, mp, str(mu), str(mu))).fetchall()
        seen, threads, unread = {}, [], 0
        for r in rows:
            inc = (str(r[3]) == mp)
            if inc and r[7] == 0: unread += 1
            op, on = (str(r[1]), r[2]) if inc else (str(r[3]), r[4])
            if op not in seen:
                seen[op] = True
                u2 = c.execute("SELECT COALESCE(level,1) FROM users WHERE pin=?", (op,)).fetchone()
                last_txt = r[5] or ("📷 رسالة مصورة" if r[6]=="image" else ("🎬 مقطع فيديو" if r[6]=="video" else ""))
                threads.append({"pin": op, "nickname": on, "level": int(u2[0]) if u2 else 1, "avatar": _get_av(c, op), "last": last_txt, "time": r[8], "unread": 1 if (inc and r[7] == 0) else 0})
        fr = c.execute("SELECT p1,p2,status FROM sh_friends WHERE p1=? OR p2=?", (mp, mp, str(mu), str(mu))).fetchall()
        friends, reqs = [], []
        for a, b, st in fr:
            op = str(b) if str(a) == mp else str(a)
            u = c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin=?", (op,)).fetchone()
            nk, lv = (u[1], int(u[2])) if u else (f"PIN {op}", 1)
            if st == "accepted": friends.append({"pin": op, "nickname": nk, "level": lv, "avatar": _get_av(c, op)})
            elif st == "pending" and str(b) == mp: reqs.append({"pin": op, "nickname": nk, "level": lv, "avatar": _get_av(c, op)})
    return jsonify({"ok": True, "me": {"pin": mp, "nickname": mn, "level": ml, "avatar": _get_av(c, mp)}, "threads": threads, "friends": friends, "requests": reqs, "unread": unread})

def _sa_now(fmt="%H:%M"):
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3)).strftime(fmt)

def _medal(lv):
    lv = int(lv or 1)
    if lv >= 200: return "👑 قمة ش"
    if lv >= 100: return "♦️ عميد ش"
    if lv >= 60: return "💎 نخبة ش"
    if lv >= 30: return "✨ متألق ش"
    if lv >= 10: return "⭐ نجم ش"
    if lv >= 5: return "👑 بداية ش"
    return "✨ عضو ش"

def _user_rank_pos(c, pin, pts_col=""):
    try:
        cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
        for col in ("wahaj", "points", "balance", "score"):
            if col in cols:
                pts_col = col
                break
        order_expr = f"CAST(COALESCE({pts_col},0) AS INTEGER) DESC, CAST(COALESCE(level,1) AS INTEGER) DESC" if pts_col else "CAST(COALESCE(level,1) AS INTEGER) DESC"
        rows = c.execute(f"SELECT pin FROM users ORDER BY {order_expr}, rowid ASC").fetchall()
        for idx, r in enumerate(rows, 1):
            if str(r[0]) == str(pin): return idx
    except Exception: pass
    return 1

def _calc_level(lv, pts):
    lv = int(lv or 1)
    pts = int(pts or 0)
    if pts >= 3000000: return max(lv, 200)
    if pts >= 1000000: return max(lv, 100)
    if pts >= 500000: return max(lv, 60)
    if pts >= 150000: return max(lv, 30)
    if pts >= 50000: return max(lv, 10)
    if pts >= 10000: return max(lv, 5)
    return max(1, lv)

def _royal_shield_html(lv, pts, rank_pos=1):
    pts = max(0, int(pts or 0))
    lv = _calc_level(lv, pts)
    if lv >= 200:
        r_img, title, next_p, pct = "r7.png", f"👑 قمة ش • المستوى {lv}", 3000000, 100
        sub = "الحد الأقصى (3,000,000) 👑 • أعلى رتبة ملكية في شابك 💎"
        brd, bar_bg = "#ffd700", "linear-gradient(90deg,#991b1b,#ef4444,#ffd700)"
    elif lv >= 100:
        r_img, title, next_p = "r6.png", f"♦️ عميد ش • المستوى {lv}", 3000000
        pct = min(99, max(5, int((pts / 3000000) * 100)))
        sub = "تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑"
        brd, bar_bg = "#f87171", "linear-gradient(90deg,#b91c1c,#f59e0b,#fde047)"
    elif lv >= 60:
        r_img, title, next_p = "r5.png", f"💎 نخبة ش • المستوى {lv}", 1000000
        pct = min(99, max(5, int((pts / 1000000) * 100)))
        sub = "تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥"
        brd, bar_bg = "#ffd700", "linear-gradient(90deg,#b88214,#ffd700,#fef08a)"
    elif lv >= 30:
        r_img, title, next_p = "r4.png", f"✨ متألق ش • المستوى {lv}", 500000
        pct = min(99, max(5, int((pts / 500000) * 100)))
        sub = "باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎"
        brd, bar_bg = "#fbbf24", "linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"
    elif lv >= 10:
        r_img, title, next_p = "r3.png", f"⭐ نجم ش • المستوى {lv}", 150000
        pct = min(99, max(5, int((pts / 150000) * 100)))
        sub = "تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية"
        brd, bar_bg = "#93c5fd", "linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"
    elif lv >= 5:
        r_img, title, next_p = "r2.png", f"👑 بداية ش • المستوى {lv}", 50000
        pct = min(99, max(5, int((pts / 50000) * 100)))
        sub = "اقتربت من المستوى 10 وفتح الماسة الأولى 💎"
        brd, bar_bg = "#d97706", "linear-gradient(90deg,#92400e,#d97706,#fcd34d)"
    else:
        r_img, title, next_p = "r1.png", f"✨ عضو ش • المستوى {lv}", 10000
        pct = min(99, max(5, int((pts / 10000) * 100)))
        sub = "الانطلاقة الأولى نحو بداية ش 👑"
        brd, bar_bg = "#cbd5e1", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"
    cnt_txt = f"نقاط الوَهَج: {pts:,} • الحد الأقصى (3,000,000) 👑" if lv >= 200 else f"عدّاد الوَهَج: {pts:,} من {next_p:,}"
    img_box = f"<div style='position:relative;width:185px;height:185px;margin:2px auto;display:flex;align-items:center;justify-content:center;background:transparent'><img src='/api/social/rank_img/{r_img[1]}?v=3' style='max-width:185px;max-height:185px;object-fit:contain;border-radius:18px;filter:drop-shadow(0 0 18px {brd}66)'></div>"
    return f"""
    <div style='text-align:center;padding:4px 0 10px;background:transparent'>
      {img_box}
      <div style='display:flex;justify-content:center;align-items:center;gap:8px;flex-wrap:wrap;margin-top:6px'>
        <div style='display:inline-block;padding:7px 20px;border-radius:12px;border:1.8px solid {brd};background:linear-gradient(180deg,rgba(255,215,0,.16),rgba(20,5,38,.92));color:#ffe875;font-weight:900;font-size:13px;box-shadow:0 4px 16px rgba(0,0,0,.45)'>✦ {title} ✦</div>
        <div style='display:inline-block;padding:7px 14px;border-radius:12px;border:1.5px solid #ffd700;background:rgba(255,215,0,.14);color:#ffd700;font-weight:900;font-size:13px'>🏆 الترتيب #{rank_pos}</div>
      </div>
      <div style='margin:14px 4px 4px'>
        <div style='display:flex;justify-content:space-between;font-size:12px;font-weight:800;color:#ffe875;margin-bottom:5px'>
          <span style='color:#cbd5e1'>{cnt_txt}</span>
          <span>{pct}%</span>
        </div>
        <div style='width:100%;height:11px;border-radius:999px;background:rgba(255,255,255,.08);border:1px solid rgba(255,215,0,.45);overflow:hidden;padding:1px'>
          <div style='width:{pct}%;height:100%;border-radius:999px;background:{bar_bg};box-shadow:0 0 12px {brd}'></div>
        </div>
        <div style='font-size:12px;color:#e9d5ff;font-weight:800;margin-top:7px'>{sub}</div>
      </div>
    </div>"""

def _medal(lv):
    lv = int(lv or 1)
    if lv >= 200: return "👑 قمة ش"
    if lv >= 100: return "♦️ عميد ش"
    if lv >= 60: return "💎 نخبة ش"
    if lv >= 30: return "✨ متألق ش"
    if lv >= 10: return "⭐ نجم ش"
    if lv >= 5: return "👑 بداية ش"
    return "✨ عضو ش"

def _user_rank_pos(c, pin, pts_col):
    try:
        rows = c.execute(f"SELECT pin FROM users ORDER BY CAST(COALESCE({pts_col},0) AS INTEGER) DESC, CAST(COALESCE(level,1) AS INTEGER) DESC, rowid ASC").fetchall()
        for idx, r in enumerate(rows, 1):
            if str(r[0]) == str(pin): return idx
    except Exception: pass
    return 1

def _calc_level(lv, pts):
    lv = int(lv or 1)
    pts = int(pts or 0)
    if pts >= 1000000: return max(lv, 200)
    if pts >= 300000: return max(lv, 100)
    if pts >= 100000: return max(lv, 60)
    if pts >= 30000: return max(lv, 30)
    if pts >= 5000: return max(lv, 10)
    if pts >= 1000: return max(lv, 5)
    return max(1, lv)

def _royal_shield_html(lv, pts, rank_pos=1):
    pts = max(0, int(pts or 0))
    lv = _calc_level(lv, pts)
    if lv >= 200:
        r_img, title, next_p, pct = "r7.png", f"👑 قمة ش • المستوى {lv}", 1000000, 100
        sub = "الحد الأقصى 👑 • أعلى رتبة ملكية في شابك 💎"
        gems, crown, brd, bar_bg = "💎 ♦️ 💎", "👑", "#ffd700", "linear-gradient(90deg,#991b1b,#ef4444,#ffd700)"
    elif lv >= 100:
        r_img, title, next_p = "r6.png", f"♦️ عميد ش • المستوى {lv}", 1000000
        pct = min(99, max(5, int((pts / 1000000) * 100)))
        sub = "تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑"
        gems, crown, brd, bar_bg = "💎 ♦️ 💎", "", "#f87171", "linear-gradient(90deg,#b91c1c,#f59e0b,#fde047)"
    elif lv >= 60:
        r_img, title, next_p = "r5.png", f"💎 نخبة ش • المستوى {lv}", 300000
        pct = min(99, max(5, int((pts / 300000) * 100)))
        sub = "تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥"
        gems, crown, brd, bar_bg = "💎 💎 💎", "", "#ffd700", "linear-gradient(90deg,#b88214,#ffd700,#fef08a)"
    elif lv >= 30:
        r_img, title, next_p = "r4.png", f"✨ متألق ش • المستوى {lv}", 100000
        pct = min(99, max(5, int((pts / 100000) * 100)))
        sub = "باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎"
        gems, crown, brd, bar_bg = "💎 💎", "", "#fbbf24", "linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"
    elif lv >= 10:
        r_img, title, next_p = "r3.png", f"⭐ نجم ش • المستوى {lv}", 30000
        pct = min(99, max(5, int((pts / 30000) * 100)))
        sub = "تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية"
        gems, crown, brd, bar_bg = "💎", "", "#93c5fd", "linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"
    elif lv >= 5:
        r_img, title, next_p = "r2.png", f"👑 بداية ش • المستوى {lv}", 5000
        pct = min(99, max(5, int((pts / 5000) * 100)))
        sub = "اقتربت من المستوى 10 وفتح الماسة الأولى 💎"
        gems, crown, brd, bar_bg = "", "", "#d97706", "linear-gradient(90deg,#92400e,#d97706,#fcd34d)"
    else:
        r_img, title, next_p = "r1.png", f"✨ عضو ش • المستوى {lv}", 1000
        pct = min(99, max(5, int((pts / 1000) * 100)))
        sub = "الانطلاقة الأولى نحو بداية ش 👑"
        gems, crown, brd, bar_bg = "", "", "#cbd5e1", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"
    fallback = f"<div style='width:146px;height:146px;margin:0 auto;border-radius:50%;background:radial-gradient(circle,#34115e,#140426);border:3px solid {brd};box-shadow:0 0 28px {brd}66;display:flex;flex-direction:column;align-items:center;justify-content:center'><div style='font-size:22px;margin-bottom:-4px'>{crown}</div><div style='font-size:14px;margin-bottom:2px'>{gems}</div><div style='font-size:44px;font-weight:900;color:#ffd700;line-height:1'>ش</div></div>"
    img_box = f"<div style='position:relative;width:168px;height:168px;margin:4px auto;display:flex;align-items:center;justify-content:center'><img src='/static/ranks/{r_img}' onerror=\"this.style.display='none';this.nextElementSibling.style.display='flex'\" style='max-width:168px;max-height:168px;object-fit:contain;filter:drop-shadow(0 0 18px {brd}88)'><div style='display:none;width:100%;height:100%;align-items:center;justify-content:center'>{fallback}</div></div>"
    return f"""
    <div style='text-align:center;padding:4px 0 10px;background:transparent'>
      {img_box}
      <div style='display:flex;justify-content:center;align-items:center;gap:8px;flex-wrap:wrap;margin-top:6px'>
        <div style='display:inline-block;padding:7px 20px;border-radius:12px;border:1.8px solid {brd};background:linear-gradient(180deg,rgba(255,215,0,.16),rgba(20,5,38,.92));color:#ffe875;font-weight:900;font-size:13px;box-shadow:0 4px 16px rgba(0,0,0,.45)'>✦ {title} ✦</div>
        <div style='display:inline-block;padding:7px 14px;border-radius:12px;border:1.5px solid #ffd700;background:rgba(255,215,0,.14);color:#ffd700;font-weight:900;font-size:13px'>🏆 الترتيب #{rank_pos}</div>
      </div>
      <div style='margin:14px 4px 4px'>
        <div style='display:flex;justify-content:space-between;font-size:12px;font-weight:800;color:#ffe875;margin-bottom:5px'>
          <span style='color:#cbd5e1'>نقاط الوَهَج: {pts:,} من {next_p:,}</span>
          <span>{pct}%</span>
        </div>
        <div style='width:100%;height:11px;border-radius:999px;background:rgba(255,255,255,.08);border:1px solid rgba(255,215,0,.45);overflow:hidden;padding:1px'>
          <div style='width:{pct}%;height:100%;border-radius:999px;background:{bar_bg};box-shadow:0 0 12px {brd}'></div>
        </div>
        <div style='font-size:12px;color:#e9d5ff;font-weight:800;margin-top:7px'>{sub}</div>
      </div>
    </div>"""

def _medal(lv):
    lv = int(lv or 1)
    if lv >= 200: return "👑 قمة ش"
    if lv >= 100: return "♦️ عميد ش"
    if lv >= 60: return "💎 نخبة ش"
    if lv >= 30: return "✨ متألق ش"
    if lv >= 10: return "⭐ نجم ش"
    if lv >= 5: return "👑 بداية ش"
    return "✨ عضو ش"

def _user_rank_pos(c, pin, pts_col):
    try:
        rows = c.execute(f"SELECT pin FROM users ORDER BY CAST(COALESCE({pts_col},0) AS INTEGER) DESC, CAST(COALESCE(level,1) AS INTEGER) DESC, rowid ASC").fetchall()
        for idx, r in enumerate(rows, 1):
            if str(r[0]) == str(pin): return idx
    except Exception: pass
    return 1


def s_chat(op):
    with sqlite3.connect(DB) as c:
        _, mp, mn, ml = _me(c)
        c.execute("UPDATE sh_private_msgs SET is_read=1 WHERE to_pin=? AND from_pin=?", (mp, str(op))); c.commit()
        u2 = c.execute("SELECT nickname, COALESCE(level,1) FROM users WHERE pin=?", (str(op),)).fetchone()
        plv = int(u2[1]) if u2 else 1
        fav = bool(c.execute("SELECT 1 FROM sh_favs WHERE p1=? AND p2=?", (mp, str(op))).fetchone())
        peer = {"pin": str(op), "nickname": u2[0] if u2 else f"PIN {op}", "level": plv, "rank": _user_rank_pos(c, op, "points" if "points" in [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()] else "0"), "medal": _medal(plv), "avatar": _get_av(c, op), "fav": fav}
        me_i = {"pin": mp, "nickname": mn, "level": ml, "rank": _user_rank_pos(c, mp, "points" if "points" in [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()] else "0"), "medal": _medal(ml), "avatar": _get_av(c, mp)}
        rows = c.execute("SELECT id,from_pin,body,COALESCE(media_url,''),COALESCE(media_type,''),COALESCE(view_once,0),created_at FROM sh_private_msgs WHERE (from_pin=? AND to_pin=?) OR (from_pin=? AND to_pin=?) ORDER BY id ASC LIMIT 80", (mp, str(op), str(op), mp)).fetchall()
        msgs = []
        for r in rows:
            vo = int(r[5] or 0)
            m_url = "" if vo in (1, 2) else r[3]
            msgs.append({"id": r[0], "mine": (str(r[1]) == mp), "body": r[2], "media_url": m_url, "media_type": r[4], "view_once": vo, "time": r[6]})
    return jsonify({"ok": True, "me": me_i, "peer": peer, "msgs": msgs})

@social_bp.route("/api/social/send", methods=["POST"])
def s_send():
    d = request.get_json(silent=True) or {}
    to, body = str(d.get("to") or "").strip(), str(d.get("body") or "").strip()
    if not to or not body: return jsonify({"ok": False, "msg": "اكتب الرسالة أولاً"})
    with sqlite3.connect(DB) as c:
        fu, fp, fn, _ = _me(c)
        tu = c.execute("SELECT id,pin,nickname FROM users WHERE pin=? OR nickname=?", (to, to)).fetchone()
        if not tu: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        tp = str(tu[1])
        if tp == fp: return jsonify({"ok": False, "locked": True, "msg": "👑 لا يمكنك مراسلة نفسك"})
        blk = c.execute("SELECT 1 FROM sh_blocks WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (fp, tp, tp, fp)).fetchone()
        if blk: return jsonify({"ok": False, "locked": True, "pin": tp, "msg": "🚫 تعذّر الإرسال لوجود حظر بين الطرفين"})
        is_fr = bool(c.execute("SELECT 1 FROM sh_friends WHERE ((p1=? AND p2=?) OR (p1=? AND p2=?)) AND status='accepted'", (fp, tp, tp, fp)).fetchone())
        if not is_fr:
            pr = c.execute("SELECT pm_mode, COALESCE(prof_lock,0) FROM sh_privacy WHERE pin=?", (tp,)).fetchone()
            if pr and (pr[0] == "friends" or int(pr[1]) == 1):
                return jsonify({"ok": False, "locked": True, "pin": tp, "msg": f"🔒 {tu[2]} أغلق الرسائل — أرسل له طلب صداقة أولاً"})
            sent_cnt = c.execute("SELECT COUNT(*) FROM sh_private_msgs WHERE from_pin=? AND to_pin=?", (fp, tp)).fetchone()[0]
            if sent_cnt >= 1:
                return jsonify({"ok": False, "intro_used": True, "pin": tp, "msg": f"✉️ أرسلت رسالة التعارف مسبقاً — ستُفتح الدردشة الكاملة فور قبول {tu[2]} لطلب الصداقة"})
        now = _sa_now("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,is_read,created_at) VALUES (?,?,?,?,?,?,?,0,?)", (fu, fp, fn, str(tu[0]), str(tu[1]), tu[2], body, now)); c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/send_media", methods=["POST"])
def s_send_media():
    to = str(request.form.get("to") or "").strip()
    cap = str(request.form.get("caption") or "").strip()
    vo = 1 if str(request.form.get("view_once") or "0") == "1" else 0
    f = request.files.get("file")
    if not to or not f: return jsonify({"ok": False, "msg": "اختر ملفاً أولاً"})
    mime = f.mimetype or "image/jpeg"
    if mime.startswith("video/"): mtype, ext = "video", ".mp4"
    elif mime.startswith("audio/"): mtype, ext = "audio", ".webm"
    else: mtype, ext = "image", ".jpg"
    os.makedirs("static/chat_media", exist_ok=True)
    fname = f"m_{int(datetime.datetime.now().timestamp()*1000)}{ext}"
    fpath = os.path.join("static/chat_media", fname)
    f.save(fpath)
    url = "/" + fpath
    with sqlite3.connect(DB) as c:
        fu, fp, fn, _ = _me(c)
        tu = c.execute("SELECT id,pin,nickname FROM users WHERE pin=? OR nickname=?", (to, to)).fetchone()
        if not tu: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        now = _sa_now("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,media_url,media_type,view_once,is_read,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,0,?)", (fu, fp, fn, str(tu[0]), str(tu[1]), tu[2], cap, url, mtype, vo, now)); c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/view_once/<int:mid>", methods=["POST"])
def s_open_vo(mid):
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        r = c.execute("SELECT from_pin,to_pin,media_url,media_type,COALESCE(view_once,0) FROM sh_private_msgs WHERE id=?", (mid,)).fetchone()
        if not r or int(r[4]) != 1: return jsonify({"ok": False, "msg": "تم فتح هذا الوسيط مسبقاً"})
        if str(r[1]) != mp and str(r[0]) != mp: return jsonify({"ok": False})
        url, mtype = r[2], r[3]
        if str(r[1]) == mp:
            c.execute("UPDATE sh_private_msgs SET view_once=2, media_url='' WHERE id=?", (mid,)); c.commit()
    return jsonify({"ok": True, "media_url": url, "media_type": mtype})


@social_bp.route("/api/social/bio", methods=["GET", "POST"])
def s_bio():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        if request.method == "POST":
            txt = str((request.get_json(silent=True) or {}).get("bio") or "").strip()[:120]
            c.execute("INSERT OR REPLACE INTO sh_bios (pin, bio) VALUES (?, ?)", (mp, txt)); c.commit()
            return jsonify({"ok": True, "bio": txt})
        r = c.execute("SELECT bio FROM sh_bios WHERE pin=?", (mp,)).fetchone()
    return jsonify({"ok": True, "bio": r[0] if r else "قمة المجد تُصنع ولا تُمنح 👑"})

@social_bp.route("/api/social/block", methods=["POST"])
def s_block():
    tp = str((request.get_json(silent=True) or {}).get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        ex = c.execute("SELECT 1 FROM sh_blocks WHERE p1=? AND p2=?", (mp, tp)).fetchone()
        if ex: c.execute("DELETE FROM sh_blocks WHERE p1=? AND p2=?", (mp, tp)); st = False
        else:
            c.execute("INSERT OR IGNORE INTO sh_blocks (p1, p2) VALUES (?, ?)", (mp, tp)); st = True
            c.execute("DELETE FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp))
        c.commit()
    return jsonify({"ok": True, "blocked": st})

@social_bp.route("/api/social/visitors")
def s_visitors():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        try: c.execute("ALTER TABLE sh_visitors ADD COLUMN seen INTEGER DEFAULT 0")
        except Exception: pass
        rows = c.execute("SELECT visitor_pin, visitor_nick, visited_at FROM sh_visitors WHERE owner_pin=? ORDER BY id DESC LIMIT 25", (mp,)).fetchall()
        c.execute("UPDATE sh_visitors SET seen=1 WHERE owner_pin=?", (mp,)); c.commit()
        res = [{"pin": r[0], "nickname": r[1], "time": r[2], "avatar": _get_av(c, r[0])} for r in rows]
    return jsonify({"ok": True, "visitors": res})

@social_bp.route("/api/social/badge_count")
def s_badge_count():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        try: c.execute("ALTER TABLE sh_visitors ADD COLUMN seen INTEGER DEFAULT 0")
        except Exception: pass
        v_cnt = c.execute("SELECT COUNT(*) FROM sh_visitors WHERE owner_pin=? AND COALESCE(seen,0)=0", (mp,)).fetchone()[0]
        r_cnt = c.execute("SELECT COUNT(*) FROM sh_friends WHERE p2=? AND status='pending'", (mp,)).fetchone()[0]
        m_cnt = c.execute("SELECT COUNT(*) FROM sh_private_msgs WHERE to_pin=? AND is_read=0", (mp,)).fetchone()[0]
    return jsonify({"ok": True, "total": int(v_cnt + r_cnt + m_cnt), "visitors": int(v_cnt), "requests": int(r_cnt), "msgs": int(m_cnt)})

@social_bp.route("/profile/<qp>")
def s_view_profile_page(qp):
    q = str(qp or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, mn, _ = _me(c)
        cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
        pts_col = "points" if "points" in cols else ("wahaj" if "wahaj" in cols else ("balance" if "balance" in cols else "0"))
        u = c.execute(f"SELECT pin,nickname,COALESCE(level,1),COALESCE({pts_col},0),COALESCE(created_at,'2026') FROM users WHERE pin=? OR nickname=?", (q, q)).fetchone()
        if not u: return "<h3 style='text-align:center;color:#fff;background:#1a0633;padding:40px'>العضو غير موجود</h3>", 404
        tp, nk, lv, pts, dt = str(u[0]), u[1] or f"PIN {u[0]}", int(u[2] or 1), int(u[3] or 0), str(u[4] or "2026")[:10]
        if mp and tp != mp:
            now_v = _sa_now("%Y-%m-%d %H:%M")
            c.execute("DELETE FROM sh_visitors WHERE owner_pin=? AND visitor_pin=?", (tp, mp))
            c.execute("INSERT INTO sh_visitors (owner_pin, visitor_pin, visitor_nick, visited_at, seen) VALUES (?, ?, ?, ?, 0)", (tp, mp, mn, now_v))
            c.commit()
        av = _get_av(c, tp)
        bio_r = c.execute("SELECT bio FROM sh_bios WHERE pin=?", (tp,)).fetchone()
        bio = bio_r[0] if (bio_r and bio_r[0]) else "عضو في نخبة منصة ش ✨"
        try: c.execute("ALTER TABLE sh_privacy ADD COLUMN prof_lock INTEGER DEFAULT 0")
        except Exception: pass
        cur = c.execute("SELECT COALESCE(prof_lock,0) FROM sh_privacy WHERE pin=?", (tp,)).fetchone()
        lk = int(cur[0]) if cur else 0
        fr_row = c.execute("SELECT status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
        fr_st = fr_row[0] if fr_row else "none"
        locked = (lk == 1 and tp != mp and fr_st != "accepted")
        fr_rows = c.execute("SELECT p1,p2 FROM sh_friends WHERE (p1=? OR p2=?) AND status='accepted'", (tp, tp)).fetchall()
        fr_html = ""
        fr_cnt = 0
        for a, b in fr_rows:
            fr_cnt += 1
            fp2 = str(b) if str(a) == tp else str(a)
            u2 = c.execute("SELECT nickname, COALESCE(level,1) FROM users WHERE pin=?", (fp2,)).fetchone()
            fn2, fl2 = (u2[0], int(u2[1])) if u2 else (f"PIN {fp2}", 1)
            fr_html += "<div onclick='location.href=\"/profile/" + fp2 + "\"' style='cursor:pointer;padding:11px;border-bottom:1px solid rgba(255,255,255,.08);display:flex;justify-content:space-between'><b>" + fn2 + "</b><span style='color:#ffd700;font-size:12px'>المستوى " + str(fl2) + " ‹</span></div>"
        if not fr_html: fr_html = "<div style='padding:14px;color:#cbd5e1;font-size:13px'>لا يوجد أصدقاء معتمدون بعد</div>"
        try:
            media_rows = c.execute("SELECT media_url, media_type FROM sh_private_msgs WHERE from_pin=? AND media_url!='' AND COALESCE(view_once,0)=0 ORDER BY id DESC LIMIT 12", (tp,)).fetchall()
        except Exception:
            media_rows = []
        md_cnt = len([m for m in media_rows if m[1] == "image"])
        md_html = "".join(["<img src='" + m[0] + "' style='width:48%;border-radius:12px;margin:1%;border:1px solid #ffd700'>" for m in media_rows if m[1]=="image"]) or "<div style='padding:14px;color:#cbd5e1;font-size:13px'>لا توجد صور منشورة حالياً</div>"
    with sqlite3.connect(DB) as c2:
        cols2 = [x[1] for x in c2.execute("PRAGMA table_info(users)").fetchall()]
        pcol2 = "points" if "points" in cols2 else ("wahaj" if "wahaj" in cols2 else ("balance" if "balance" in cols2 else "0"))
        rk_pos = _user_rank_pos(c2, tp, pcol2)
    lv = _calc_level(lv, pts)
    rk = f"👑 قمة ش • المستوى {lv}" if lv >= 200 else (f"♦️ عميد ش • المستوى {lv}" if lv >= 100 else (f"💎 نخبة ش • المستوى {lv}" if lv >= 60 else f"⭐ نجم ش • المستوى {lv}"))
    shield_block = _royal_shield_html(lv, pts, rk_pos)
    fr_btn = "✓ صديق معتمد" if fr_st == "accepted" else ("⏳ بانتظار القبول" if fr_st == "pending" else "أضف كصديق ➕")
    av_sq = f"<img src='{av}' style='width:86px;height:86px;border-radius:18px;object-fit:cover;border:2.5px solid #ffd700;box-shadow:0 0 18px rgba(255,215,0,.35)'>" if av else "<div style='width:86px;height:86px;border-radius:18px;background:radial-gradient(circle,#3b1768,#160829);border:2.5px solid #ffd700;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:900;color:#ffd700'>ش</div>"
    act_btns = "<div style='padding:12px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,215,0,.1);color:#ffe875;text-align:center;font-weight:900;font-size:14px'>👑 هذا ملفك الشخصي</div>" if (tp == mp) else f"<div style='display:flex;flex-direction:column;gap:10px;margin:6px 0'><button id='btnAdd' onclick='addFr()' style='width:100%;padding:13px;border-radius:14px;border:1.5px solid #ffd700;background:rgba(255,255,255,.05);color:#ffd700;font-weight:900;font-size:15px;cursor:pointer'>{fr_btn}</button><button onclick='location.href=\"/dashboard?chat={tp}&nk={nk}\"' style='width:100%;padding:13px;border-radius:14px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;font-size:15px;cursor:pointer'>إرسال رسالة ✉️</button></div>"
    body_h = "<div style='margin:18px 0;padding:26px 14px;text-align:center;border:1.5px dashed rgba(255,215,0,.45);border-radius:18px;background:rgba(255,255,255,.03)'><div style='font-size:34px;margin-bottom:8px'>🔒</div><b style='color:#fca5a5;font-size:15px'>هذا الحساب محمي بخصوصية النخبة</b></div>" if locked else f"""
      <div style='text-align:right;color:#d8b4fe;font-size:13px;font-weight:900;margin:18px 0 10px'>- الخيارات</div>
      <div style='background:transparent;border-top:1px solid rgba(255,255,255,.08);text-align:right'>
        <div onclick='togBox("boxFr")' style='cursor:pointer;padding:15px 6px;border-bottom:1px solid rgba(255,255,255,.08);display:flex;justify-content:space-between;align-items:center'><span>👥 الأصدقاء ({fr_cnt})</span><span style='color:#ffd700;font-weight:900'>‹</span></div>
        <div id='boxFr' style='display:none;background:rgba(255,255,255,.04);border-radius:12px;padding:6px 12px;margin:6px 0'>{fr_html}</div>
        <div onclick='togBox("boxMd")' style='cursor:pointer;padding:15px 6px;border-bottom:1px solid rgba(255,255,255,.08);display:flex;justify-content:space-between;align-items:center'><span>🖼️ صور ومقاطع ({md_cnt})</span><span style='color:#ffd700;font-weight:900'>‹</span></div>
        <div id='boxMd' style='display:none;background:rgba(255,255,255,.04);border-radius:12px;padding:10px;margin:6px 0;text-align:center'>{md_html}</div>
        <div onclick='togBox("boxBd")' style='cursor:pointer;padding:15px 6px;border-bottom:1px solid rgba(255,255,255,.08);display:flex;justify-content:space-between;align-items:center'><span>🎖️ الأوسمة والإنجازات</span><span style='color:#ffd700;font-weight:900'>‹</span></div>
        <div id='boxBd' style='display:none;background:rgba(255,255,255,.04);border-radius:12px;padding:12px 15px;margin:6px 0;font-size:13px;line-height:1.9'><div>👑 <b>الرتبة:</b> {rk}</div><div>✦ <b>رصيد وَهَج ش:</b> {pts:,}</div><div>📅 <b>تاريخ الانضمام:</b> {dt}</div></div>
        <div onclick='blkUser()' style='cursor:pointer;padding:15px 6px;border-bottom:1px solid rgba(255,255,255,.08);display:flex;justify-content:space-between;align-items:center;color:#fca5a5'><span>🚫 حظر / فك حظر العضو</span><span>‹</span></div>
      </div>"""
    return f"""<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta name='viewport' content='width=device-width,initial-scale=1'><title>{nk}</title>
    <style>@keyframes shSpin{{0%{{transform:rotate(0deg)}}100%{{transform:rotate(360deg)}}}}@keyframes shGlow{{0%,100%{{box-shadow:0 0 10px rgba(255,215,0,.35)}}50%{{box-shadow:0 0 22px rgba(255,215,0,.85)}}}}.sh-ring{{position:relative;width:186px;height:186px;margin:14px auto;background:transparent}}.sh-orb-fast{{animation:shSpin 14s linear infinite}}.sh-orb-slow{{animation:shSpin 32s linear infinite}}.sh-orb-still{{}}.sh-rk{{display:inline-block;padding:6px 18px;border-radius:999px;border:1.5px solid #ffd700;background:rgba(255,215,0,.1);color:#ffe875;font-weight:900;font-size:13px;animation:shGlow 2.2s infinite}}</style></head>
    <body style='margin:0;background:linear-gradient(180deg,#1a0633,#0d031c);color:#fff;font-family:sans-serif;min-height:100vh'>
    <div style='max-width:480px;margin:0 auto;padding:14px'>
      <div style='display:flex;justify-content:space-between;align-items:center;padding-bottom:12px;border-bottom:1px solid rgba(255,215,0,.18)'>
        <div style='display:flex;align-items:center;gap:8px'><button onclick='location.href="/dashboard"' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900;cursor:pointer'>→</button><b style='color:#ffd700;font-size:14px'>رمز PIN</b></div>
        <b style='color:#60a5fa;font-size:15px'>{tp}</b>
      </div>
      <div id='shToast' style='display:none;margin-top:10px;padding:11px;border-radius:12px;background:rgba(255,215,0,.18);border:1px solid #ffd700;color:#ffe875;text-align:center;font-weight:800;font-size:13px'></div>
      <div style='display:flex;justify-content:space-between;align-items:center;padding:16px 4px 8px'>
        <div style='text-align:right'>
          <h2 style='margin:0 0 6px;color:#ffd700;font-size:21px'>{nk}</h2>
          <div style='color:#ffe875;font-size:13px;font-weight:800'>✦ وَهَج ش: {pts:,}</div>
          <div style='color:#d8b4fe;font-size:12px;margin-top:5px'>« {bio} »</div>
        </div>
        {av_sq}
      </div>
      {shield_block}{act_btns}{body_h}
    </div>
    <script>
      function showT(m){{var t=document.getElementById("shToast");t.innerText=m;t.style.display="block";setTimeout(function(){{t.style.display="none";}},2600);}}
      function togBox(id){{var e=document.getElementById(id);if(e)e.style.display=e.style.display==="none"?"block":"none";}}
      function addFr(){{fetch("/api/social/friend/add",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{pin:"{tp}"}})}}).then(r=>r.json()).then(d=>{{showT(d.msg||"");if(d.ok)document.getElementById("btnAdd").innerText=d.status==="accepted"?"✓ صديق معتمد":"⏳ بانتظار القبول";}});}}
      function blkUser(){{fetch("/api/social/block",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{pin:"{tp}"}})}}).then(r=>r.json()).then(d=>{{showT(d.blocked?"🚫 تم حظر العضو":"✓ تم فك الحظر عن العضو");}});}}
    </script></body></html>"""


@social_bp.route("/api/social/nashra/<qp>")
def s_nashra_info(qp):
    q = str(qp or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        u = c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin=? OR nickname=?", (q, q)).fetchone()
        if not u: return jsonify({"ok": False})
        tp, nk, lv = str(u[0]), u[1] or f"PIN {u[0]}", int(u[2] or 1)
        fr_r = c.execute("SELECT status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
        fr_st = fr_r[0] if fr_r else "none"
        frs = []
        for a, b in c.execute("SELECT p1,p2 FROM sh_friends WHERE (p1=? OR p2=?) AND status='accepted'", (tp, tp)).fetchall():
            fp2 = str(b) if str(a) == tp else str(a)
            u2 = c.execute("SELECT nickname, COALESCE(level,1) FROM users WHERE pin=?", (fp2,)).fetchone()
            frs.append({"pin": fp2, "nickname": u2[0] if u2 else f"PIN {fp2}", "level": int(u2[1]) if u2 else 1, "avatar": _get_av(c, fp2)})
        try:
            mds = [{"url": r[0], "type": r[1]} for r in c.execute("SELECT media_url, media_type FROM sh_private_msgs WHERE from_pin=? AND media_url!='' AND COALESCE(view_once,0)=0 ORDER BY id DESC LIMIT 15", (tp,)).fetchall()]
        except Exception:
            mds = []
    cols_n = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
    pcol_n = "points" if "points" in cols_n else ("wahaj" if "wahaj" in cols_n else ("balance" if "balance" in cols_n else "0"))
    pts_n = c.execute(f"SELECT COALESCE({pcol_n},0) FROM users WHERE pin=?", (tp,)).fetchone()[0]
    rk_n = _user_rank_pos(c, tp, pcol_n)
    sh_html = _royal_shield_html(lv, pts_n, rk_n)
    return jsonify({"ok": True, "pin": tp, "nickname": nk, "level": lv, "rank": rk_n, "shield_html": sh_html, "avatar": _get_av(c, tp), "fr_status": fr_st, "friends": frs, "media": mds, "is_me": (tp == mp)})

@social_bp.route("/api/social/stories", methods=["GET", "POST"])
def s_stories():
    with sqlite3.connect(DB) as c:
        _, mp, mn, _ = _me(c)
        c.execute("CREATE TABLE IF NOT EXISTS sh_stories (id INTEGER PRIMARY KEY AUTOINCREMENT, pin TEXT, nickname TEXT, body TEXT, created_ts REAL, time_str TEXT)")
        now_ts = datetime.datetime.now().timestamp()
        c.execute("DELETE FROM sh_stories WHERE ? - created_ts > 86400", (now_ts,))
        if request.method == "POST":
            txt = str((request.get_json(silent=True) or {}).get("body") or "").strip()[:200]
            if not txt: return jsonify({"ok": False})
            c.execute("INSERT INTO sh_stories (pin, nickname, body, created_ts, time_str) VALUES (?, ?, ?, ?, ?)", (mp, mn, txt, now_ts, _sa_now("%H:%M")))
            c.commit()
            return jsonify({"ok": True})
        q_pin = str(request.args.get("pin") or "").strip()
        rows = c.execute("SELECT id,pin,nickname,body,time_str FROM sh_stories WHERE pin=? ORDER BY id DESC", (q_pin,)).fetchall() if q_pin else c.execute("SELECT id,pin,nickname,body,time_str FROM sh_stories ORDER BY id DESC LIMIT 30").fetchall()
        c.commit()
        res = [{"id": r[0], "pin": r[1], "nickname": r[2], "body": r[3], "time": r[4], "avatar": _get_av(c, r[1])} for r in rows]
    return jsonify({"ok": True, "stories": res, "me_pin": mp})



def _crop_and_save_rank(idx, raw_bytes):
    from PIL import Image
    import io, base64
    im = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
    w, h = im.size
    # إذا كانت الصورة لقطة شاشة كاملة من الجوال نقص منطقة الدرع في المنتصف تلقائياً
    if h > w * 1.35:
        im = im.crop((int(w*0.18), int(h*0.17), int(w*0.82), int(h*0.60)))
    im.thumbnail((360, 360), Image.LANCZOS)
    px = im.load()
    sw, sh = im.size
    bg = px[2, 2]
    for y in range(sh):
        for x in range(sw):
            r, g, b, a = px[x, y]
            if abs(r - bg[0]) < 26 and abs(g - bg[1]) < 26 and abs(b - bg[2]) < 26:
                px[x, y] = (r, g, b, 0)
    out = io.BytesIO()
    im.save(out, format="PNG")
    png_bytes = out.getvalue()
    os.makedirs("static/ranks", exist_ok=True)
    open(f"static/ranks/r{idx}.png", "wb").write(png_bytes)
    b64 = base64.b64encode(png_bytes).decode("ascii")
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS sh_rank_imgs (idx TEXT PRIMARY KEY, b64 TEXT)")
        c.execute("INSERT OR REPLACE INTO sh_rank_imgs (idx, b64) VALUES (?, ?)", (str(idx), b64))
        c.commit()

@social_bp.route("/api/social/upload_rank_img", methods=["POST"])
def s_upload_rank_img():
    idx = str(request.form.get("idx") or "").strip()
    f = request.files.get("file")
    if idx not in ("1","2","3","4","5","6","7") or not f:
        return jsonify({"ok": False})
    _crop_and_save_rank(idx, f.read())
    return jsonify({"ok": True})

@social_bp.route("/api/social/rank_img/<idx>")
def s_get_rank_img(idx):
    import base64
    from flask import Response
    idx = str(idx or "").strip()
    if idx not in ("1","2","3","4","5","6","7"):
        return "", 404
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS sh_rank_imgs (idx TEXT PRIMARY KEY, b64 TEXT)")
        row = c.execute("SELECT b64 FROM sh_rank_imgs WHERE idx=?", (idx,)).fetchone()
        if row and row[0]:
            return Response(base64.b64decode(row[0]), mimetype="image/png", headers={"Cache-Control": "no-cache"})
    fp = f"static/ranks/r{idx}.png"
    if os.path.exists(fp):
        return Response(open(fp, "rb").read(), mimetype="image/png", headers={"Cache-Control": "no-cache"})
    return "", 404

@social_bp.route("/admin_ranks")
def s_admin_ranks_page():
    items = [
        ("1", "الرتبة 1: عضو ش (المستوى 1 - 4)"),
        ("2", "الرتبة 2: بداية ش (المستوى 5 - 9)"),
        ("3", "الرتبة 3: نجم ش — ماسة واحدة (المستوى 10 - 29)"),
        ("4", "الرتبة 4: متألق ش — ماستان (المستوى 30 - 59)"),
        ("5", "الرتبة 5: نخبة ش — 3 ماسات (المستوى 60 - 99)"),
        ("6", "الرتبة 6: عميد ش — الياقوتة الحمراء (المستوى 100 - 199)"),
        ("7", "الرتبة 7: قمة ش — التاج الملكي 200 (3,000,000)"),
    ]
    cards = ""
    for i, label in items:
        cards += f"""
        <div style='background:rgba(255,255,255,.06);border:1.5px solid #ffd700;border-radius:16px;padding:12px;margin-bottom:12px;display:flex;align-items:center;justify-content:space-between;gap:10px'>
          <div style='text-align:right'>
            <b style='color:#ffe875;font-size:14px;display:block;margin-bottom:8px'>{label}</b>
            <label style='display:inline-block;padding:8px 16px;border-radius:10px;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;font-size:13px;cursor:pointer'>
              📷 اختر الصورة من الاستوديو
              <input type='file' accept='image/*' onchange='upRank("{i}", this)' style='display:none'>
            </label>
            <div id='st_{i}' style='font-size:11px;color:#4ade80;margin-top:6px'></div>
          </div>
          <img id='pv_{i}' src='/api/social/rank_img/{i}?t=1' style='width:84px;height:84px;object-fit:contain;border-radius:12px;background:rgba(0,0,0,.25);border:1px solid rgba(255,215,0,.35)'>
        </div>"""
    return f"""<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta name='viewport' content='width=device-width,initial-scale=1'><title>إدارة صور الدروع السبعة</title></head>
    <body style='margin:0;background:linear-gradient(180deg,#1a0633,#0b0217);color:#fff;font-family:sans-serif;padding:16px'>
      <div style='max-width:480px;margin:0 auto'>
        <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:16px'>
          <b style='color:#ffd700;font-size:18px'>👑 رفع صور الدروع السبعة الحقيقية</b>
          <button onclick='location.href="/dashboard"' style='padding:7px 14px;border-radius:10px;border:1px solid #ffd700;background:none;color:#ffd700;font-weight:900'>رجوع للمنصة</button>
        </div>
        {cards}
      </div>
      <script>
        function upRank(idx, inp){{
          if(!inp.files||!inp.files[0])return;
          var st=document.getElementById("st_"+idx);
          st.innerText="⏳ جاري القص والحفظ...";
          var fd=new FormData();fd.append("idx",idx);fd.append("file",inp.files[0]);
          fetch("/api/social/upload_rank_img",{{method:"POST",body:fd}}).then(r=>r.json()).then(d=>{{
            if(d.ok){{
              st.innerText="✓ تم الحفظ الدائم بنجاح!";
              document.getElementById("pv_"+idx).src="/api/social/rank_img/"+idx+"?t="+Date.now();
            }}
          }});
        }}
      </script>
    </body></html>"""
