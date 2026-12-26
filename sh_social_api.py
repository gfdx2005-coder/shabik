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
    pts = max(0, int(pts or 0))
    if pts >= 3000000: return 200
    if pts >= 1000000: return min(199, 100 + int(((pts - 1000000) / 2000000) * 100))
    if pts >= 500000: return min(99, 60 + int(((pts - 500000) / 500000) * 40))
    if pts >= 150000: return min(59, 30 + int(((pts - 150000) / 350000) * 30))
    if pts >= 50000: return min(29, 10 + int(((pts - 50000) / 100000) * 20))
    if pts >= 10000: return min(9, 5 + int(((pts - 10000) / 40000) * 5))
    return max(1, min(4, 1 + int((pts / 10000) * 4)))

def _royal_shield_html(lv, pts, rank_pos=1):
    pts = max(0, int(pts or 0))
    lv = _calc_level(lv, pts)
    if lv >= 200:
        r_img, title, pct = "r7.png", f"👑 قمة ش • المستوى {lv} 👑", 100
        sub = "الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(153,27,27,.6),rgba(32,10,44,.96))", "linear-gradient(90deg,#7f1d1d,#dc2626,#ffd700,#dc2626,#7f1d1d)"
    elif lv >= 100:
        r_img, title = "r6.png", f"♦️ عميد ش • المستوى {lv} ♦️"
        pct = min(99, max(5, int((pts / 3000000) * 100)))
        sub = "تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑"
        brd, pill_bg, bar_bg = "#f59e0b", "linear-gradient(180deg,rgba(180,83,9,.45),rgba(24,10,40,.96))", "linear-gradient(90deg,#991b1b,#f59e0b,#fde047)"
    elif lv >= 60:
        r_img, title = "r5.png", f"💎 نخبة ش • المستوى {lv} 💎"
        pct = min(99, max(5, int((pts / 1000000) * 100)))
        sub = "تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(202,138,4,.4),rgba(24,10,40,.96))", "linear-gradient(90deg,#b88214,#ffd700,#fef08a)"
    elif lv >= 30:
        r_img, title = "r4.png", f"✨ متألق ش • المستوى {lv} ✨"
        pct = min(99, max(5, int((pts / 500000) * 100)))
        sub = "باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎"
        brd, pill_bg, bar_bg = "#eab308", "linear-gradient(180deg,rgba(161,98,7,.38),rgba(24,10,40,.96))", "linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"
    elif lv >= 10:
        r_img, title = "r3.png", f"⭐ نجم ش • المستوى {lv} ⭐"
        pct = min(99, max(5, int((pts / 150000) * 100)))
        sub = "تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية"
        brd, pill_bg, bar_bg = "#60a5fa", "linear-gradient(180deg,rgba(30,58,138,.5),rgba(18,12,38,.96))", "linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"
    elif lv >= 5:
        r_img, title = "r2.png", f"👑 بداية ش • المستوى {lv} 👑"
        pct = min(99, max(5, int((pts / 50000) * 100)))
        sub = "اقتربت من المستوى 10 وفتح الماسة الأولى 💎"
        brd, pill_bg, bar_bg = "#d97706", "linear-gradient(180deg,rgba(120,53,15,.45),rgba(24,12,36,.96))", "linear-gradient(90deg,#92400e,#d97706,#fcd34d)"
    else:
        r_img, title = "r1.png", f"✨ عضو ش • المستوى {lv} ✨"
        pct = min(99, max(5, int((pts / 10000) * 100)))
        sub = "الانطلاقة الأولى نحو بداية ش 👑"
        brd, pill_bg, bar_bg = "#cbd5e1", "linear-gradient(180deg,rgba(71,85,105,.45),rgba(20,12,36,.96))", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"
    return f"""
    <div style='text-align:center;padding:0 0 10px;background:transparent'>
      <div style='display:flex;justify-content:center;align-items:center;background:transparent'>
        <img src='/static/ranks/{r_img}?v=35' style='width:240px;height:240px;object-fit:contain;mix-blend-mode:lighten;filter:drop-shadow(0 0 18px {brd}55)'>
      </div>
      <div style='margin-top:-4px'>
        <div style='display:inline-block;padding:9px 30px;border-radius:16px;border:2px solid {brd};background:{pill_bg};color:#ffe875;font-weight:900;font-size:15px;box-shadow:0 0 24px {brd}66,inset 0 0 12px {brd}33'>{title}</div>
      </div>
      <div style='margin:14px 4px 4px'>
        <div style='width:100%;height:12px;border-radius:999px;background:rgba(255,255,255,.08);border:1.5px solid {brd}99;overflow:hidden;padding:1px;box-shadow:0 0 14px {brd}44'>
          <div style='width:{pct}%;height:100%;border-radius:999px;background:{bar_bg};box-shadow:0 0 14px {brd}'></div>
        </div>
        <div style='font-size:12.5px;color:#f3e8ff;font-weight:800;margin-top:9px'>{sub} | 🏆 الترتيب #{rank_pos}</div>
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
    pts = max(0, int(pts or 0))
    if pts >= 3000000: return 200
    if pts >= 1000000: return min(199, 100 + int(((pts - 1000000) / 2000000) * 100))
    if pts >= 500000: return min(99, 60 + int(((pts - 500000) / 500000) * 40))
    if pts >= 150000: return min(59, 30 + int(((pts - 150000) / 350000) * 30))
    if pts >= 50000: return min(29, 10 + int(((pts - 50000) / 100000) * 20))
    if pts >= 10000: return min(9, 5 + int(((pts - 10000) / 40000) * 5))
    return max(1, min(4, 1 + int((pts / 10000) * 4)))

def _svg_diamond(cx, cy, sc=1.0, ruby=False):
    c1, c2, c3, st, gl = ("#fecaca","#ef4444","#7f1d1d","#ffffff","#ef4444") if ruby else ("#f0f9ff","#38bdf8","#1e3a8a","#ffffff","#60a5fa")
    return f"""<g transform="translate({cx},{cy}) scale({sc})" style="filter:drop-shadow(0 0 8px {gl})">
      <polygon points="0,-15 15,-4 0,17 -15,-4" fill="{c2}" stroke="{st}" stroke-width="1.3"/>
      <polygon points="0,-15 15,-4 6,-4" fill="{c1}" opacity="0.95"/>
      <polygon points="0,-15 -15,-4 -6,-4" fill="{c1}" opacity="0.8"/>
      <polygon points="-6,-4 6,-4 0,17" fill="{c3}" opacity="0.92"/>
      <polygon points="-6,-4 6,-4 0,-15" fill="#ffffff" opacity="0.45"/>
      <circle cx="-4" cy="-7" r="2" fill="#ffffff"/>
    </g>"""

def _royal_shield_html(lv, pts, rank_pos=1):
    pts = max(0, int(pts or 0))
    lv = _calc_level(lv, pts)
    if lv >= 200:
        r_img, title, pct = "r7.png", f"👑 قمة ش • المستوى {lv} 👑", 100
        sub = "الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(153,27,27,.6),rgba(32,10,44,.96))", "linear-gradient(90deg,#7f1d1d,#dc2626,#ffd700,#dc2626,#7f1d1d)"
    elif lv >= 100:
        r_img, title = "r6.png", f"♦️ عميد ش • المستوى {lv} ♦️"
        pct = min(99, max(5, int((pts / 3000000) * 100)))
        sub = "تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑"
        brd, pill_bg, bar_bg = "#f59e0b", "linear-gradient(180deg,rgba(180,83,9,.45),rgba(24,10,40,.96))", "linear-gradient(90deg,#991b1b,#f59e0b,#fde047)"
    elif lv >= 60:
        r_img, title = "r5.png", f"💎 نخبة ش • المستوى {lv} 💎"
        pct = min(99, max(5, int((pts / 1000000) * 100)))
        sub = "تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(202,138,4,.4),rgba(24,10,40,.96))", "linear-gradient(90deg,#b88214,#ffd700,#fef08a)"
    elif lv >= 30:
        r_img, title = "r4.png", f"✨ متألق ش • المستوى {lv} ✨"
        pct = min(99, max(5, int((pts / 500000) * 100)))
        sub = "باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎"
        brd, pill_bg, bar_bg = "#eab308", "linear-gradient(180deg,rgba(161,98,7,.38),rgba(24,10,40,.96))", "linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"
    elif lv >= 10:
        r_img, title = "r3.png", f"⭐ نجم ش • المستوى {lv} ⭐"
        pct = min(99, max(5, int((pts / 150000) * 100)))
        sub = "تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية"
        brd, pill_bg, bar_bg = "#60a5fa", "linear-gradient(180deg,rgba(30,58,138,.5),rgba(18,12,38,.96))", "linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"
    elif lv >= 5:
        r_img, title = "r2.png", f"👑 بداية ش • المستوى {lv} 👑"
        pct = min(99, max(5, int((pts / 50000) * 100)))
        sub = "اقتربت من المستوى 10 وفتح الماسة الأولى 💎"
        brd, pill_bg, bar_bg = "#d97706", "linear-gradient(180deg,rgba(120,53,15,.45),rgba(24,12,36,.96))", "linear-gradient(90deg,#92400e,#d97706,#fcd34d)"
    else:
        r_img, title = "r1.png", f"✨ عضو ش • المستوى {lv} ✨"
        pct = min(99, max(5, int((pts / 10000) * 100)))
        sub = "الانطلاقة الأولى نحو بداية ش 👑"
        brd, pill_bg, bar_bg = "#cbd5e1", "linear-gradient(180deg,rgba(71,85,105,.45),rgba(20,12,36,.96))", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"
    return f"""
    <div style='text-align:center;padding:0 0 10px;background:transparent'>
      <div style='display:flex;justify-content:center;align-items:center;background:transparent'>
        <img src='/static/ranks/{r_img}?v=35' style='width:240px;height:240px;object-fit:contain;mix-blend-mode:lighten;filter:drop-shadow(0 0 18px {brd}55)'>
      </div>
      <div style='margin-top:-4px'>
        <div style='display:inline-block;padding:9px 30px;border-radius:16px;border:2px solid {brd};background:{pill_bg};color:#ffe875;font-weight:900;font-size:15px;box-shadow:0 0 24px {brd}66,inset 0 0 12px {brd}33'>{title}</div>
      </div>
      <div style='margin:14px 4px 4px'>
        <div style='width:100%;height:12px;border-radius:999px;background:rgba(255,255,255,.08);border:1.5px solid {brd}99;overflow:hidden;padding:1px;box-shadow:0 0 14px {brd}44'>
          <div style='width:{pct}%;height:100%;border-radius:999px;background:{bar_bg};box-shadow:0 0 14px {brd}'></div>
        </div>
        <div style='font-size:12.5px;color:#f3e8ff;font-weight:800;margin-top:9px'>{sub} | 🏆 الترتيب #{rank_pos}</div>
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
    pts = max(0, int(pts or 0))
    if pts >= 3000000: return 200
    if pts >= 1000000: return min(199, 100 + int(((pts - 1000000) / 2000000) * 100))
    if pts >= 500000: return min(99, 60 + int(((pts - 500000) / 500000) * 40))
    if pts >= 150000: return min(59, 30 + int(((pts - 150000) / 350000) * 30))
    if pts >= 50000: return min(29, 10 + int(((pts - 50000) / 100000) * 20))
    if pts >= 10000: return min(9, 5 + int(((pts - 10000) / 40000) * 5))
    return max(1, min(4, 1 + int((pts / 10000) * 4)))

def _svg_diamond(cx, cy, sc=1.0, ruby=False):
    c1, c2, c3, st, gl = ("#fecaca","#ef4444","#7f1d1d","#ffffff","#ef4444") if ruby else ("#f0f9ff","#38bdf8","#1e3a8a","#ffffff","#60a5fa")
    return f"""<g transform="translate({cx},{cy}) scale({sc})" style="filter:drop-shadow(0 0 8px {gl})">
      <polygon points="0,-15 15,-4 0,17 -15,-4" fill="{c2}" stroke="{st}" stroke-width="1.3"/>
      <polygon points="0,-15 15,-4 6,-4" fill="{c1}" opacity="0.95"/>
      <polygon points="0,-15 -15,-4 -6,-4" fill="{c1}" opacity="0.8"/>
      <polygon points="-6,-4 6,-4 0,17" fill="{c3}" opacity="0.92"/>
      <polygon points="-6,-4 6,-4 0,-15" fill="#ffffff" opacity="0.45"/>
      <circle cx="-4" cy="-7" r="2" fill="#ffffff"/>
    </g>"""

def _build_svg_shield(tier):
    pal = {
        1: ("#f8fafc","#94a3b8","#334155","#1e2436","#cbd5e1"),
        2: ("#fde68a","#b45309","#451a03","#24140d","#d97706"),
        3: ("#bae6fd","#3b82f6","#1e3a8a","#111d38","#60a5fa"),
        4: ("#fef08a","#ca8a04","#713f12","#24180d","#eab308"),
        5: ("#fef08a","#eab308","#854d0e","#24190e","#ffd700"),
        6: ("#fde047","#d97706","#7f1d1d","#22121f","#f59e0b"),
        7: ("#fef08a","#eab308","#78350f","#220918","#f59e0b"),
    }[tier]
    c_hi, c_mid, c_lo, bg_in, glow_c = pal
    spin_open = '<g><animateTransform attributeName="transform" type="rotate" from="0 140 145" to="360 140 145" dur="48s" repeatCount="indefinite"/>' if tier >= 5 else '<g>'
    mini_nodes = ""
    for a in range(0, 360, 30):
        mini_nodes += f'<g transform="rotate({a} 140 145)"><circle cx="140" cy="50" r="14.5" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="2.4"/><circle cx="140" cy="50" r="11.5" fill="none" stroke="{c_hi}" stroke-width="0.7" stroke-opacity="0.65"/><text x="140" y="54.5" text-anchor="middle" fill="{c_hi}" font-size="11.5" font-weight="900">ش</text></g>'
    mini_nodes += '</g>'
    ornate = ""
    if tier >= 6:
        for a in range(0, 360, 15):
            ornate += f'<g transform="rotate({a} 140 145)"><path d="M130,30 Q140,12 150,30" fill="none" stroke="url(#gMet{tier})" stroke-width="3.4" stroke-linecap="round"/><path d="M133,32 Q140,21 147,32" fill="none" stroke="#fef08a" stroke-width="1.3"/><circle cx="140" cy="18" r="2.6" fill="#ef4444" stroke="#fef08a" stroke-width="0.8"/></g>'
    crown = ""
    if tier == 7:
        crown = """<g transform="translate(140,22)" style="filter:drop-shadow(0 4px 10px rgba(0,0,0,.7))">
          <path d="M-44,20 L-56,-18 L-22,4 L0,-30 L22,4 L56,-18 L44,20 Z" fill="url(#gMet7)" stroke="#fef08a" stroke-width="1.8"/>
          <path d="M-22,4 L0,-30 L22,4 L0,14 Z" fill="#fef08a" opacity="0.22"/>
          <rect x="-44" y="16" width="88" height="10" rx="3.5" fill="url(#gMet7)" stroke="#78350f" stroke-width="1.3"/>
          <circle cx="0" cy="-32" r="5" fill="#ef4444" stroke="#fef08a" stroke-width="1.2"/>
          <circle cx="-56" cy="-20" r="3.6" fill="#ffd700"/><circle cx="56" cy="-20" r="3.6" fill="#ffd700"/>
          <circle cx="0" cy="4" r="5.8" fill="#ef4444" stroke="#fef08a" stroke-width="1.2"/>
          <circle cx="-27" cy="8" r="3.5" fill="#38bdf8" stroke="#fff" stroke-width="0.7"/>
          <circle cx="27" cy="8" r="3.5" fill="#38bdf8" stroke="#fff" stroke-width="0.7"/>
        </g>"""
    stars = ""
    if tier >= 4:
        stars = """<g fill="#fef08a">
          <path d="M72,95 L75,102 L82,105 L75,108 L72,115 L69,108 L62,105 L69,102 Z"/>
          <path d="M208,95 L211,102 L218,105 L211,108 L208,115 L205,108 L198,105 L205,102 Z"/>
          <circle cx="96" cy="76" r="2.5"/><circle cx="184" cy="76" r="2.5"/>
          <circle cx="58" cy="145" r="2.2"/><circle cx="222" cy="145" r="2.2"/>
          <circle cx="84" cy="202" r="2"/><circle cx="196" cy="202" r="2"/>
        </g>"""
    gems = ""
    if tier == 3:
        gems = _svg_diamond(140, 102, 1.0, False)
    elif tier == 4:
        gems = _svg_diamond(122, 104, 0.96, False) + _svg_diamond(158, 104, 0.96, False)
    elif tier == 5:
        gems = _svg_diamond(111, 108, 0.9, False) + _svg_diamond(140, 99, 1.04, False) + _svg_diamond(169, 108, 0.9, False)
    elif tier == 6:
        gems = _svg_diamond(110, 108, 0.92, False) + _svg_diamond(140, 99, 1.18, True) + _svg_diamond(170, 108, 0.92, False)
    elif tier == 7:
        gems = _svg_diamond(100, 114, 0.85, False) + _svg_diamond(119, 104, 0.92, False) + _svg_diamond(140, 96, 1.24, True) + _svg_diamond(161, 104, 0.92, False) + _svg_diamond(180, 114, 0.85, False)
    ty = 172 if tier >= 3 else 163
    return f"""<svg width="256" height="260" viewBox="0 0 280 284" style="overflow:visible">
      <defs>
        <radialGradient id="gHalo{tier}" cx="50%" cy="50%" r="50%">
          <stop offset="30%" stop-color="{glow_c}" stop-opacity="0.48"/><stop offset="100%" stop-color="{glow_c}" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="gMet{tier}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{c_hi}"/><stop offset="45%" stop-color="{c_mid}"/><stop offset="100%" stop-color="{c_lo}"/>
        </linearGradient>
        <radialGradient id="gIn{tier}" cx="50%" cy="35%" r="65%">
          <stop offset="0%" stop-color="#3c2259"/><stop offset="100%" stop-color="{bg_in}"/>
        </radialGradient>
      </defs>
      <circle cx="140" cy="145" r="136" fill="url(#gHalo{tier})"/>
      <circle cx="140" cy="145" r="106" fill="none" stroke="url(#gMet{tier})" stroke-width="2.2" stroke-opacity="0.55"/>
      {ornate}{spin_open}{mini_nodes}{crown}
      <circle cx="140" cy="145" r="74" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="7.5"/>
      <circle cx="140" cy="145" r="65" fill="none" stroke="{c_hi}" stroke-width="1.4" stroke-opacity="0.65"/>
      {stars}{gems}
      <text x="140" y="{ty}" text-anchor="middle" fill="url(#gMet{tier})" stroke="#120624" stroke-width="2.6" paint-order="stroke" font-size="76" font-weight="900">ش</text>
    </svg>"""

def _royal_shield_html(lv, pts, rank_pos=1):
    pts = max(0, int(pts or 0))
    lv = _calc_level(lv, pts)
    if lv >= 200:
        tier, title, next_p, pct = 7, f"👑 قمة ش • المستوى {lv} 👑", 3000000, 100
        sub = "الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(153,27,27,.6),rgba(32,10,44,.96))", "linear-gradient(90deg,#7f1d1d,#dc2626,#ffd700,#dc2626,#7f1d1d)"
    elif lv >= 100:
        tier, title, next_p = 6, f"♦️ عميد ش • المستوى {lv} ♦️", 3000000
        pct = min(99, max(5, int((pts / 3000000) * 100)))
        sub = "تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑"
        brd, pill_bg, bar_bg = "#f59e0b", "linear-gradient(180deg,rgba(180,83,9,.45),rgba(24,10,40,.96))", "linear-gradient(90deg,#991b1b,#f59e0b,#fde047)"
    elif lv >= 60:
        tier, title, next_p = 5, f"💎 نخبة ش • المستوى {lv} 💎", 1000000
        pct = min(99, max(5, int((pts / 1000000) * 100)))
        sub = "تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(202,138,4,.4),rgba(24,10,40,.96))", "linear-gradient(90deg,#b88214,#ffd700,#fef08a)"
    elif lv >= 30:
        tier, title, next_p = 4, f"✨ متألق ش • المستوى {lv} ✨", 500000
        pct = min(99, max(5, int((pts / 500000) * 100)))
        sub = "باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎"
        brd, pill_bg, bar_bg = "#eab308", "linear-gradient(180deg,rgba(161,98,7,.38),rgba(24,10,40,.96))", "linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"
    elif lv >= 10:
        tier, title, next_p = 3, f"⭐ نجم ش • المستوى {lv} ⭐", 150000
        pct = min(99, max(5, int((pts / 150000) * 100)))
        sub = "تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية"
        brd, pill_bg, bar_bg = "#60a5fa", "linear-gradient(180deg,rgba(30,58,138,.5),rgba(18,12,38,.96))", "linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"
    elif lv >= 5:
        tier, title, next_p = 2, f"👑 بداية ش • المستوى {lv} 👑", 50000

        pct = min(99, max(5, int((pts / 50000) * 100)))
        sub = "اقتربت من المستوى 10 وفتح الماسة الأولى 💎"
        brd, pill_bg, bar_bg = "#d97706", "linear-gradient(180deg,rgba(120,53,15,.45),rgba(24,12,36,.96))", "linear-gradient(90deg,#92400e,#d97706,#fcd34d)"
    else:
        tier, title, next_p = 1, f"✨ عضو ش • المستوى {lv} ✨", 10000
        pct = min(99, max(5, int((pts / 10000) * 100)))
        sub = "الانطلاقة الأولى نحو بداية ش 👑"
        brd, pill_bg, bar_bg = "#cbd5e1", "linear-gradient(180deg,rgba(71,85,105,.45),rgba(20,12,36,.96))", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"
    svg_box = _build_svg_shield(tier)
    return f"""
    <div style='text-align:center;padding:0 0 10px;background:transparent'>
      <div style='display:flex;justify-content:center;align-items:center;background:transparent'>{svg_box}</div>
      <div style='margin-top:0'>
        <div style='display:inline-block;padding:8px 30px;border-radius:16px;border:2px solid {brd};background:{pill_bg};color:#ffe875;font-weight:900;font-size:15px;box-shadow:0 0 24px {brd}66,inset 0 0 12px {brd}33'>{title}</div>
      </div>
      <div style='margin:14px 4px 4px'>
        <div style='width:100%;height:11px;border-radius:999px;background:rgba(255,255,255,.08);border:1px solid {brd}88;overflow:hidden;padding:1px'>
          <div style='width:{pct}%;height:100%;border-radius:999px;background:{bar_bg};box-shadow:0 0 12px {brd}'></div>
        </div>
        <div style='font-size:12px;color:#e9d5ff;font-weight:800;margin-top:8px'>{sub} | 🏆 الترتيب #{rank_pos}</div>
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
    pts = max(0, int(pts or 0))
    if pts >= 3000000: return 200
    if pts >= 1000000: return min(199, 100 + int(((pts - 1000000) / 2000000) * 100))
    if pts >= 500000: return min(99, 60 + int(((pts - 500000) / 500000) * 40))
    if pts >= 150000: return min(59, 30 + int(((pts - 150000) / 350000) * 30))
    if pts >= 50000: return min(29, 10 + int(((pts - 50000) / 100000) * 20))
    if pts >= 10000: return min(9, 5 + int(((pts - 10000) / 40000) * 5))
    return max(1, min(4, 1 + int((pts / 10000) * 4)))

def _svg_diamond(cx, cy, sc=1.0, ruby=False):
    c1, c2, c3, st, gl = ("#fecaca","#ef4444","#7f1d1d","#ffffff","#ef4444") if ruby else ("#e0f2fe","#38bdf8","#1e40af","#ffffff","#38bdf8")
    return f"""<g transform="translate({cx},{cy}) scale({sc})" style="filter:drop-shadow(0 0 6px {gl})">
      <polygon points="0,-14 14,-3 0,16 -14,-3" fill="{c2}" stroke="{st}" stroke-width="1.2"/>
      <polygon points="0,-14 14,-3 5,-3" fill="{c1}" opacity="0.95"/>
      <polygon points="0,-14 -14,-3 -5,-3" fill="{c1}" opacity="0.78"/>
      <polygon points="-5,-3 5,-3 0,16" fill="{c3}" opacity="0.9"/>
      <circle cx="-4" cy="-6" r="1.8" fill="#ffffff" opacity="0.95"/>
    </g>"""

def _build_svg_shield(tier):
    pal = {
        1: ("#f1f5f9","#94a3b8","#334155","#1e2436","#cbd5e1"),
        2: ("#fde68a","#b45309","#451a03","#24140d","#d97706"),
        3: ("#bae6fd","#3b82f6","#1e3a8a","#111d38","#60a5fa"),
        4: ("#fef08a","#ca8a04","#713f12","#24180d","#eab308"),
        5: ("#fef08a","#eab308","#854d0e","#24190e","#ffd700"),
        6: ("#fde047","#d97706","#7f1d1d","#22121f","#f59e0b"),
        7: ("#fef08a","#eab308","#92400e","#240c18","#f59e0b"),
    }[tier]
    c_hi, c_mid, c_lo, bg_in, glow_c = pal
    spin_open = '<g><animateTransform attributeName="transform" type="rotate" from="0 130 135" to="360 130 135" dur="42s" repeatCount="indefinite"/>' if tier >= 5 else '<g>'
    mini_nodes = ""
    for a in range(0, 360, 30):
        mini_nodes += f'<g transform="rotate({a} 130 135)"><circle cx="130" cy="50" r="13.5" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="2.2"/><circle cx="130" cy="50" r="10.8" fill="none" stroke="{c_hi}" stroke-width="0.6" stroke-opacity="0.5"/><text x="130" y="54.5" text-anchor="middle" fill="{c_hi}" font-size="11" font-weight="900">ش</text></g>'
    mini_nodes += '</g>'
    ornate = ""
    if tier == 7:
        for a in range(0, 360, 18):
            ornate += f'<g transform="rotate({a} 130 135)"><path d="M122,31 Q130,17 138,31" fill="none" stroke="url(#gMet7)" stroke-width="3" stroke-linecap="round"/><path d="M125,33 Q130,24 135,33" fill="none" stroke="#fef08a" stroke-width="1.2"/><circle cx="130" cy="21" r="2.4" fill="#ef4444" stroke="#fef08a" stroke-width="0.7"/></g>'
    crown = ""
    if tier == 7:
        crown = """<g transform="translate(130,22)">
          <path d="M-40,18 L-50,-16 L-20,3 L0,-27 L20,3 L50,-16 L40,18 Z" fill="url(#gMet7)" stroke="#fef08a" stroke-width="1.6"/>
          <rect x="-40" y="15" width="80" height="9" rx="3" fill="url(#gMet7)" stroke="#78350f" stroke-width="1.2"/>
          <circle cx="0" cy="-29" r="4.5" fill="#ef4444" stroke="#fef08a" stroke-width="1.1"/>
          <circle cx="-50" cy="-18" r="3.2" fill="#ffd700"/><circle cx="50" cy="-18" r="3.2" fill="#ffd700"/>
          <circle cx="0" cy="4" r="5" fill="#ef4444" stroke="#fef08a" stroke-width="1.1"/>
          <circle cx="-24" cy="7" r="3.2" fill="#38bdf8"/><circle cx="24" cy="7" r="3.2" fill="#38bdf8"/>
        </g>"""
    stars = ""
    if tier >= 5:
        stars = """<g fill="#fef08a">
          <path d="M76,92 L78,98 L84,100 L78,102 L76,108 L74,102 L68,100 L74,98 Z"/>
          <path d="M184,92 L186,98 L192,100 L186,102 L184,108 L182,102 L176,100 L182,98 Z"/>
          <circle cx="94" cy="76" r="2.2"/><circle cx="166" cy="76" r="2.2"/><circle cx="62" cy="135" r="2"/><circle cx="198" cy="135" r="2"/>
        </g>"""
    gems = ""
    if tier == 3:
        gems = _svg_diamond(130, 99, 0.96, False)
    elif tier == 4:
        gems = _svg_diamond(114, 100, 0.92, False) + _svg_diamond(146, 100, 0.92, False)
    elif tier == 5:
        gems = _svg_diamond(105, 103, 0.86, False) + _svg_diamond(130, 96, 0.98, False) + _svg_diamond(155, 103, 0.86, False)
    elif tier in (6, 7):
        gems = _svg_diamond(103, 104, 0.88, False) + _svg_diamond(130, 97, 1.12, True) + _svg_diamond(157, 104, 0.88, False)
    ty = 158 if tier >= 3 else 151
    return f"""<svg width="232" height="236" viewBox="0 0 260 262" style="overflow:visible">
      <defs>
        <radialGradient id="gHalo{tier}" cx="50%" cy="50%" r="50%">
          <stop offset="35%" stop-color="{glow_c}" stop-opacity="0.42"/><stop offset="100%" stop-color="{glow_c}" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="gMet{tier}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{c_hi}"/><stop offset="48%" stop-color="{c_mid}"/><stop offset="100%" stop-color="{c_lo}"/>
        </linearGradient>
        <radialGradient id="gIn{tier}" cx="50%" cy="38%" r="62%">
          <stop offset="0%" stop-color="#35204d"/><stop offset="100%" stop-color="{bg_in}"/>
        </radialGradient>
      </defs>
      <circle cx="130" cy="135" r="126" fill="url(#gHalo{tier})"/>
      <circle cx="130" cy="135" r="98" fill="none" stroke="url(#gMet{tier})" stroke-width="2" stroke-opacity="0.5"/>
      {ornate}{spin_open}{mini_nodes}{crown}
      <circle cx="130" cy="135" r="68" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="6.5"/>
      <circle cx="130" cy="135" r="60" fill="none" stroke="{c_hi}" stroke-width="1.3" stroke-opacity="0.6"/>
      {stars}{gems}
      <text x="130" y="{ty}" text-anchor="middle" fill="url(#gMet{tier})" stroke="#120624" stroke-width="2.2" paint-order="stroke" font-size="68" font-weight="900">ش</text>
    </svg>"""

def _royal_shield_html(lv, pts, rank_pos=1):
    pts = max(0, int(pts or 0))
    lv = _calc_level(lv, pts)
    if lv >= 200:
        tier, title, next_p, pct = 7, f"👑 قمة ش • المستوى {lv}", 3000000, 100
        sub = "الحد الأقصى 👑 • أعلى رتبة ملكية في منصة ش 💎"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(153,27,27,.45),rgba(30,10,45,.95))", "linear-gradient(90deg,#991b1b,#dc2626,#ffd700)"
    elif lv >= 100:
        tier, title, next_p = 6, f"♦️ عميد ش • المستوى {lv}", 3000000
        pct = min(99, max(5, int((pts / 3000000) * 100)))
        sub = "تم فتح الماسة الحمراء ♦️ • خطوة أخيرة نحو قمة المستوى 200 👑"
        brd, pill_bg, bar_bg = "#f59e0b", "linear-gradient(180deg,rgba(180,83,9,.35),rgba(24,10,40,.95))", "linear-gradient(90deg,#b91c1c,#f59e0b,#fde047)"
    elif lv >= 60:
        tier, title, next_p = 5, f"💎 نخبة ش • المستوى {lv}", 1000000
        pct = min(99, max(5, int((pts / 1000000) * 100)))
        sub = "تم فتح 3 ماسات 💎 • الطريق نحو الماسة الحمراء الملكية 🔥"
        brd, pill_bg, bar_bg = "#ffd700", "linear-gradient(180deg,rgba(202,138,4,.32),rgba(24,10,40,.95))", "linear-gradient(90deg,#b88214,#ffd700,#fef08a)"
    elif lv >= 30:
        tier, title, next_p = 4, f"✨ متألق ش • المستوى {lv}", 500000
        pct = min(99, max(5, int((pts / 500000) * 100)))
        sub = "باقي نصف الطريق للمستوى 60 وفتح الماسة الثالثة 💎"
        brd, pill_bg, bar_bg = "#eab308", "linear-gradient(180deg,rgba(161,98,7,.32),rgba(24,10,40,.95))", "linear-gradient(90deg,#b88214,#fbbf24,#fde68a)"
    elif lv >= 10:
        tier, title, next_p = 3, f"⭐ نجم ش • المستوى {lv}", 150000
        pct = min(99, max(5, int((pts / 150000) * 100)))
        sub = "تم فتح الماسة الأولى 💎 • الطريق نحو الماسة الثانية"
        brd, pill_bg, bar_bg = "#60a5fa", "linear-gradient(180deg,rgba(30,58,138,.45),rgba(18,12,38,.95))", "linear-gradient(90deg,#2563eb,#60a5fa,#e0f2fe)"
    elif lv >= 5:
        tier, title, next_p = 2, f"👑 بداية ش • المستوى {lv}", 50000
        pct = min(99, max(5, int((pts / 50000) * 100)))
        sub = "اقتربت من المستوى 10 وفتح الماسة الأولى 💎"
        brd, pill_bg, bar_bg = "#d97706", "linear-gradient(180deg,rgba(120,53,15,.4),rgba(24,12,36,.95))", "linear-gradient(90deg,#92400e,#d97706,#fcd34d)"
    else:
        tier, title, next_p = 1, f"✨ عضو ش • المستوى {lv}", 10000
        pct = min(99, max(5, int((pts / 10000) * 100)))
        sub = "الانطلاقة الأولى نحو بداية ش 👑"
        brd, pill_bg, bar_bg = "#cbd5e1", "linear-gradient(180deg,rgba(71,85,105,.4),rgba(20,12,36,.95))", "linear-gradient(90deg,#64748b,#cbd5e1,#f8fafc)"
    cnt_txt = f"نقاط الوَهَج: {pts:,} • الحد الأقصى (3,000,000)" if lv >= 200 else f"عدّاد الوَهَج: {pts:,} من {next_p:,}"
    svg_box = _build_svg_shield(tier)
    return f"""
    <div style='text-align:center;padding:0 0 10px;background:transparent'>
      <div style='display:flex;justify-content:center;align-items:center;background:transparent'>{svg_box}</div>
      <div style='margin-top:2px'>
        <div style='display:inline-block;padding:8px 28px;border-radius:14px;border:2px solid {brd};background:{pill_bg};color:#ffe875;font-weight:900;font-size:14px;letter-spacing:.3px;box-shadow:0 0 22px {brd}55,inset 0 0 10px {brd}33'>✦ {title} ✦</div>
      </div>
      <div style='margin:14px 4px 4px'>

        <div style='width:100%;height:11px;border-radius:999px;background:rgba(255,255,255,.08);border:1px solid {brd}88;overflow:hidden;padding:1px'>
          <div style='width:{pct}%;height:100%;border-radius:999px;background:{bar_bg};box-shadow:0 0 12px {brd}'></div>
        </div>

        <div style='font-size:12px;color:#e9d5ff;font-weight:800;margin-top:8px'>{sub}</div>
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

def _svg_diamond(cx, cy, sc=1.0, ruby=False):
    c1, c2, c3, st = ("#fecaca","#ef4444","#7f1d1d","#fee2e2") if ruby else ("#f0f9ff","#38bdf8","#1e40af","#ffffff")
    return f"""<g transform="translate({cx},{cy}) scale({sc})">
      <polygon points="0,-13 13,-3 0,15 -13,-3" fill="{c2}" stroke="{st}" stroke-width="1.1"/>
      <polygon points="0,-13 13,-3 5,-3" fill="{c1}" opacity="0.92"/>
      <polygon points="0,-13 -13,-3 -5,-3" fill="{c1}" opacity="0.72"/>
      <polygon points="-5,-3 5,-3 0,15" fill="{c3}" opacity="0.88"/>
    </g>"""

def _build_svg_shield(tier):
    pal = {
        1: ("#f1f5f9","#94a3b8","#334155","#1e2436","#cbd5e1"),
        2: ("#fde68a","#b45309","#451a03","#24140d","#d97706"),
        3: ("#bae6fd","#3b82f6","#1e3a8a","#111d38","#60a5fa"),
        4: ("#fef08a","#ca8a04","#713f12","#24180d","#eab308"),
        5: ("#fef08a","#eab308","#854d0e","#24190e","#ffd700"),
        6: ("#fde047","#d97706","#7f1d1d","#22121f","#f59e0b"),
        7: ("#fef08a","#eab308","#92400e","#240c18","#f59e0b"),
    }[tier]
    c_hi, c_mid, c_lo, bg_in, glow_c = pal
    spin_open = '<g><animateTransform attributeName="transform" type="rotate" from="0 130 135" to="360 130 135" dur="42s" repeatCount="indefinite"/>' if tier >= 5 else '<g>'
    mini_nodes = ""
    for a in range(0, 360, 30):
        mini_nodes += f'<g transform="rotate({a} 130 135)"><circle cx="130" cy="50" r="13.5" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="2.2"/><circle cx="130" cy="50" r="10.8" fill="none" stroke="{c_hi}" stroke-width="0.6" stroke-opacity="0.5"/><text x="130" y="54.5" text-anchor="middle" fill="{c_hi}" font-size="11" font-weight="900">ش</text></g>'
    mini_nodes += '</g>'
    ornate = ""
    if tier == 7:
        for a in range(0, 360, 18):
            ornate += f'<g transform="rotate({a} 130 135)"><path d="M122,31 Q130,17 138,31" fill="none" stroke="url(#gMet7)" stroke-width="3" stroke-linecap="round"/><path d="M125,33 Q130,24 135,33" fill="none" stroke="#fef08a" stroke-width="1.2"/><circle cx="130" cy="21" r="2.4" fill="#ef4444" stroke="#fef08a" stroke-width="0.7"/></g>'
    crown = ""
    if tier == 7:
        crown = """<g transform="translate(130,22)">
          <path d="M-40,18 L-50,-16 L-20,3 L0,-27 L20,3 L50,-16 L40,18 Z" fill="url(#gMet7)" stroke="#fef08a" stroke-width="1.6"/>
          <rect x="-40" y="15" width="80" height="9" rx="3" fill="url(#gMet7)" stroke="#78350f" stroke-width="1.2"/>
          <circle cx="0" cy="-29" r="4.5" fill="#ef4444" stroke="#fef08a" stroke-width="1.1"/>
          <circle cx="-50" cy="-18" r="3.2" fill="#ffd700"/><circle cx="50" cy="-18" r="3.2" fill="#ffd700"/>
          <circle cx="0" cy="4" r="5" fill="#ef4444" stroke="#fef08a" stroke-width="1.1"/>
          <circle cx="-24" cy="7" r="3.2" fill="#38bdf8"/><circle cx="24" cy="7" r="3.2" fill="#38bdf8"/>
        </g>"""
    stars = ""
    if tier >= 5:
        stars = """<g fill="#fef08a">
          <path d="M76,92 L78,98 L84,100 L78,102 L76,108 L74,102 L68,100 L74,98 Z"/>
          <path d="M184,92 L186,98 L192,100 L186,102 L184,108 L182,102 L176,100 L182,98 Z"/>
          <circle cx="94" cy="76" r="2.2"/><circle cx="166" cy="76" r="2.2"/><circle cx="62" cy="135" r="2"/><circle cx="198" cy="135" r="2"/>
        </g>"""
    gems = ""
    if tier == 3:
        gems = _svg_diamond(130, 99, 0.96, False)
    elif tier == 4:
        gems = _svg_diamond(114, 100, 0.92, False) + _svg_diamond(146, 100, 0.92, False)
    elif tier == 5:
        gems = _svg_diamond(105, 103, 0.86, False) + _svg_diamond(130, 96, 0.98, False) + _svg_diamond(155, 103, 0.86, False)
    elif tier in (6, 7):
        gems = _svg_diamond(103, 104, 0.88, False) + _svg_diamond(130, 97, 1.12, True) + _svg_diamond(157, 104, 0.88, False)
    ty = 158 if tier >= 3 else 151
    return f"""<svg width="232" height="236" viewBox="0 0 260 262" style="overflow:visible">
      <defs>
        <radialGradient id="gHalo{tier}" cx="50%" cy="50%" r="50%">
          <stop offset="35%" stop-color="{glow_c}" stop-opacity="0.42"/><stop offset="100%" stop-color="{glow_c}" stop-opacity="0"/>
        </radialGradient>
        <linearGradient id="gMet{tier}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{c_hi}"/><stop offset="48%" stop-color="{c_mid}"/><stop offset="100%" stop-color="{c_lo}"/>
        </linearGradient>
        <radialGradient id="gIn{tier}" cx="50%" cy="38%" r="62%">
          <stop offset="0%" stop-color="#35204d"/><stop offset="100%" stop-color="{bg_in}"/>
        </radialGradient>
      </defs>
      <circle cx="130" cy="135" r="126" fill="url(#gHalo{tier})"/>
      <circle cx="130" cy="135" r="98" fill="none" stroke="url(#gMet{tier})" stroke-width="2" stroke-opacity="0.5"/>
      {ornate}{spin_open}{mini_nodes}{crown}
      <circle cx="130" cy="135" r="68" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="6.5"/>
      <circle cx="130" cy="135" r="60" fill="none" stroke="{c_hi}" stroke-width="1.3" stroke-opacity="0.6"/>
      {stars}{gems}
      <text x="130" y="{ty}" text-anchor="middle" fill="url(#gMet{tier})" stroke="#120624" stroke-width="2.2" paint-order="stroke" font-size="68" font-weight="900">ش</text>
    </svg>"""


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

def _svg_diamond(cx, cy, sc=1.0, ruby=False):
    c1, c2, c3, st = ("#fecaca","#ef4444","#991b1b","#fef2f2") if ruby else ("#e0f2fe","#38bdf8","#1d4ed8","#ffffff")
    return f"""<g transform="translate({cx},{cy}) scale({sc})">
      <polygon points="0,-14 13,-4 0,15 -13,-4" fill="{c2}" stroke="{st}" stroke-width="1.2"/>
      <polygon points="0,-14 13,-4 5,-4" fill="{c1}" opacity="0.9"/>
      <polygon points="0,-14 -13,-4 -5,-4" fill="{c1}" opacity="0.75"/>
      <polygon points="-5,-4 5,-4 0,15" fill="{c3}" opacity="0.85"/>
    </g>"""

def _build_svg_shield(tier):
    # ألوان المعدن والتوهج لكل رتبة من 1 إلى 7
    pal = {
        1: ("#e2e8f0","#94a3b8","#475569","#1e1b4b","#cbd5e1"),
        2: ("#fcd34d","#d97706","#78350f","#271206","#f59e0b"),
        3: ("#93c5fd","#3b82f6","#1e3a8a","#0f172a","#60a5fa"),
        4: ("#fef08a","#eab308","#854d0e","#241038","#fbbf24"),
        5: ("#fef08a","#ffd700","#a16207","#240c40","#ffd700"),
        6: ("#fde047","#f59e0b","#991b1b","#240836","#ef4444"),
        7: ("#fef08a","#ffd700","#b45309","#220736","#ffd700"),
    }[tier]
    c_hi, c_mid, c_lo, bg_in, glow_c = pal
    # الحلقات الـ 12 المحيطة بالدرع (مع دوران خفيف من الرتبة 5 فما فوق)
    spin_open = '<g><animateTransform attributeName="transform" type="rotate" from="0 120 130" to="360 120 130" dur="36s" repeatCount="indefinite"/>' if tier >= 5 else '<g>'
    mini_nodes = ""
    for a in range(0, 360, 30):
        mini_nodes += f'<g transform="rotate({a} 120 130)"><circle cx="120" cy="48" r="12.5" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="2"/><text x="120" y="52" text-anchor="middle" fill="{c_hi}" font-size="10" font-weight="900">ش</text></g>'
    mini_nodes += '</g>'
    # النقوش البارزة للرتبة 7 (المستوى 200)
    ornate = ""
    if tier == 7:
        for a in range(0, 360, 20):
            ornate += f'<g transform="rotate({a} 120 130)"><path d="M114,32 Q120,22 126,32" fill="none" stroke="url(#gMet7)" stroke-width="2.6" stroke-linecap="round"/><circle cx="120" cy="25" r="2.2" fill="#fef08a"/></g>'
    # التاج الملكي للرتبة 7
    crown = ""
    if tier == 7:
        crown = f"""<g transform="translate(120,24)">
          <path d="M-36,16 L-44,-14 L-18,2 L0,-24 L18,2 L44,-14 L36,16 Z" fill="url(#gMet7)" stroke="#fef08a" stroke-width="1.5"/>
          <rect x="-36" y="13" width="72" height="8" rx="3" fill="url(#gMet7)" stroke="#78350f" stroke-width="1"/>
          <circle cx="0" cy="-26" r="4" fill="#ef4444" stroke="#fef08a" stroke-width="1"/>
          <circle cx="0" cy="3" r="4.5" fill="#ef4444" stroke="#fef08a" stroke-width="1"/>
          <circle cx="-22" cy="6" r="3" fill="#38bdf8"/>
          <circle cx="22" cy="6" r="3" fill="#38bdf8"/>
        </g>"""
    # النجوم المتلألئة
    stars = ""
    if tier >= 5:
        stars = """<g fill="#fef08a" opacity="0.9">
          <path d="M74,88 L76,93 L81,95 L76,97 L74,102 L72,97 L67,95 L72,93 Z"/>
          <path d="M166,88 L168,93 L173,95 L168,97 L166,102 L164,97 L159,95 L164,93 Z"/>
          <circle cx="88" cy="74" r="2"/><circle cx="152" cy="74" r="2"/>
        </g>"""
    # الماسات والياقوتة الحمراء حسب الرتبة
    gems = ""
    if tier == 3:
        gems = _svg_diamond(120, 96, 0.92, False)
    elif tier == 4:
        gems = _svg_diamond(105, 97, 0.88, False) + _svg_diamond(135, 97, 0.88, False)
    elif tier == 5:
        gems = _svg_diamond(96, 99, 0.82, False) + _svg_diamond(120, 93, 0.95, False) + _svg_diamond(144, 99, 0.82, False)
    elif tier in (6, 7):
        gems = _svg_diamond(95, 100, 0.84, False) + _svg_diamond(120, 94, 1.05, True) + _svg_diamond(145, 100, 0.84, False)
    ty = 152 if tier >= 3 else 145
    return f"""<svg width="210" height="215" viewBox="0 0 240 245" style="overflow:visible;filter:drop-shadow(0 0 18px {glow_c}66)">
      <defs>
        <linearGradient id="gMet{tier}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{c_hi}"/><stop offset="50%" stop-color="{c_mid}"/><stop offset="100%" stop-color="{c_lo}"/>
        </linearGradient>
        <radialGradient id="gIn{tier}" cx="50%" cy="40%" r="60%">
          <stop offset="0%" stop-color="#3b166b"/><stop offset="100%" stop-color="{bg_in}"/>
        </radialGradient>
      </defs>
      <circle cx="120" cy="130" r="92" fill="none" stroke="{glow_c}" stroke-width="1.2" stroke-opacity="0.35"/>
      {ornate}{spin_open}{mini_nodes}{crown}
      <circle cx="120" cy="130" r="64" fill="url(#gIn{tier})" stroke="url(#gMet{tier})" stroke-width="5.5"/>
      <circle cx="120" cy="130" r="57" fill="none" stroke="{c_hi}" stroke-width="1.2" stroke-opacity="0.55"/>
      {stars}{gems}
      <text x="120" y="{ty}" text-anchor="middle" fill="url(#gMet{tier})" stroke="#1a0633" stroke-width="1.5" paint-order="stroke" font-size="64" font-weight="900">ش</text>
    </svg>"""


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
    av_inner = f"<img src='{av}' style='width:84px;height:84px;border-radius:14px;object-fit:cover;display:block'>" if av else "<div style='width:84px;height:84px;border-radius:14px;background:radial-gradient(circle,#26143d,#120721);display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:900;color:#ffe875'>بدون صورة</div>"
    av_crown = "<div style='position:absolute;top:-13px;left:50%;transform:translateX(-50%);font-size:15px;filter:drop-shadow(0 0 6px #ffd700)'>👑</div>" if lv >= 200 else ""
    av_sq = f"<div style='position:relative;padding:3px;border-radius:17px;background:linear-gradient(135deg,#fef08a,#d97706,#fef08a);box-shadow:0 0 20px rgba(255,215,0,.45),inset 0 0 8px rgba(255,215,0,.5)'>{av_crown}{av_inner}</div>"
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




@social_bp.route("/api/social/my_shield")
def s_my_shield():
    with sqlite3.connect(DB) as c:
        _, mp, nk, _ = _me(c)
        cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
        pcol = next((col for col in ("wahaj","points","balance","score") if col in cols), "0")
        row = c.execute(f"SELECT COALESCE(level,1), COALESCE({pcol},0) FROM users WHERE pin=?", (mp,)).fetchone()
        lv, pts = (int(row[0]), int(row[1])) if row else (1, 0)
        rk = _user_rank_pos(c, mp, pcol)
        return jsonify({"ok": True, "pin": mp, "nickname": nk, "level": _calc_level(lv, pts), "pts": pts, "rank": rk, "shield_html": _royal_shield_html(lv, pts, rk)})

def _crop_and_save_rank(idx, raw_bytes):
    from PIL import Image
    import io, base64
    im = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
    w, h = im.size
    if h > w * 1.35:
        im = im.crop((int(w*0.18), int(h*0.17), int(w*0.82), int(h*0.60)))
    im.thumbnail((420, 420), Image.LANCZOS)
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


@social_bp.route("/api/social/trim_all_ranks")
def s_trim_all_ranks():
    import io, base64
    from PIL import Image
    with sqlite3.connect(DB) as c:
        rows = c.execute("SELECT idx, b64 FROM sh_rank_imgs").fetchall()
        for idx, b64 in rows:
            im = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")
            w, h = im.size
            # قص الدرع الدائري في منتصف اللقطة بدقة عالية
            im = im.crop((int(w*0.21), int(h*0.17), int(w*0.79), int(h*0.54)))
            im.thumbnail((420, 420), Image.LANCZOS)
            px = im.load()
            sw, sh = im.size
            bg = px[2, 2]
            for y in range(sh):
                for x in range(sw):
                    r, g, b, a = px[x, y]
                    if abs(r - bg[0]) < 24 and abs(g - bg[1]) < 24 and abs(b - bg[2]) < 24:
                        px[x, y] = (r, g, b, 0)
            out = io.BytesIO()
            im.save(out, format="PNG")
            c.execute("UPDATE sh_rank_imgs SET b64=? WHERE idx=?", (base64.b64encode(out.getvalue()).decode("ascii"), idx))
        c.commit()
    return jsonify({"ok": True, "trimmed": len(rows)})
