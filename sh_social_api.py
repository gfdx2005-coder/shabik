import os, base64, sqlite3, datetime
from flask import Blueprint, request, jsonify, session
social_bp = Blueprint("social_bp", __name__)
DB = "shabik.db"

def _get_av(c, pin):
    r = c.execute("SELECT av FROM sh_avatars WHERE pin=?", (str(pin),)).fetchone()
    if r and r[0]: return r[0]
    cols = [x[1] for x in c.execute("PRAGMA table_info(users)").fetchall()]
    for col in ("avatar", "photo", "profile_pic", "img"):
        if col in cols:
            u = c.execute(f"SELECT {col} FROM users WHERE pin=?", (str(pin),)).fetchone()
            if u and u[0]: return u[0]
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
            c.execute("CREATE TABLE IF NOT EXISTS sh_privacy (pin TEXT PRIMARY KEY, pm_mode TEXT DEFAULT 'all')")
            c.execute("CREATE TABLE IF NOT EXISTS sh_avatars (pin TEXT PRIMARY KEY, av TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS sh_favs (p1 TEXT, p2 TEXT, UNIQUE(p1,p2))")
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
        tp = str(u[0])
        ex = c.execute("SELECT id FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
        if ex:
            c.execute("UPDATE sh_friends SET status='accepted' WHERE id=?", (ex[0],)); c.commit()
            return jsonify({"ok": True, "msg": f"أصبح {u[1]} صديقك المعتمد الآن ✓"})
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
        _, mp, _, _ = _me(c); c.execute("DELETE FROM sh_private_msgs WHERE to_pin=? OR from_pin=?", (mp, mp)); c.commit()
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
        cur = c.execute("SELECT COALESCE(prof_lock,0) FROM sh_privacy WHERE pin=?", (tp,)).fetchone()
        lk = int(cur[0]) if cur else 0
        is_fr = bool(c.execute("SELECT 1 FROM sh_friends WHERE ((p1=? AND p2=?) OR (p1=? AND p2=?)) AND status='accepted'", (mp, tp, tp, mp)).fetchone())
    return jsonify({"ok": True, "locked": (lk == 1 and tp != mp and not is_fr)})

@social_bp.route("/api/social/threads")
def s_threads():
    with sqlite3.connect(DB) as c:
        _, mp, mn, ml = _me(c)
        rows = c.execute("SELECT id,from_pin,from_nick,to_pin,to_nick,body,media_type,is_read,created_at FROM sh_private_msgs WHERE to_pin=? OR from_pin=? ORDER BY id DESC LIMIT 100", (mp, mp)).fetchall()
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
        fr = c.execute("SELECT p1,p2,status FROM sh_friends WHERE p1=? OR p2=?", (mp, mp)).fetchall()
        friends, reqs = [], []
        for a, b, st in fr:
            op = str(b) if str(a) == mp else str(a)
            u = c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin=?", (op,)).fetchone()
            nk, lv = (u[1], int(u[2])) if u else (f"PIN {op}", 1)
            if st == "accepted": friends.append({"pin": op, "nickname": nk, "level": lv, "avatar": _get_av(c, op)})
            elif st == "pending" and str(b) == mp: reqs.append({"pin": op, "nickname": nk, "level": lv, "avatar": _get_av(c, op)})
    return jsonify({"ok": True, "me": {"pin": mp, "nickname": mn, "level": ml, "avatar": _get_av(c, mp)}, "threads": threads, "friends": friends, "requests": reqs, "unread": unread})

@social_bp.route("/api/social/chat/<op>")
def s_chat(op):
    with sqlite3.connect(DB) as c:
        _, mp, mn, ml = _me(c)
        c.execute("UPDATE sh_private_msgs SET is_read=1 WHERE to_pin=? AND from_pin=?", (mp, str(op))); c.commit()
        u2 = c.execute("SELECT nickname, COALESCE(level,1) FROM users WHERE pin=?", (str(op),)).fetchone()
        fav = bool(c.execute("SELECT 1 FROM sh_favs WHERE p1=? AND p2=?", (mp, str(op))).fetchone())
        peer = {"pin": str(op), "nickname": u2[0] if u2 else f"PIN {op}", "level": int(u2[1]) if u2 else 1, "avatar": _get_av(c, op), "fav": fav}
        me_i = {"pin": mp, "nickname": mn, "level": ml, "avatar": _get_av(c, mp)}
        rows = c.execute("SELECT from_pin,body,COALESCE(media_url,''),COALESCE(media_type,''),created_at FROM sh_private_msgs WHERE (from_pin=? AND to_pin=?) OR (from_pin=? AND to_pin=?) ORDER BY id ASC LIMIT 80", (mp, str(op), str(op), mp)).fetchall()
    return jsonify({"ok": True, "me": me_i, "peer": peer, "msgs": [{"mine":(str(r[0])==mp),"body":r[1],"media_url":r[2],"media_type":r[3],"time":r[4]} for r in rows]})

@social_bp.route("/api/social/send", methods=["POST"])
def s_send():
    d = request.get_json(silent=True) or {}
    to, body = str(d.get("to") or "").strip(), str(d.get("body") or "").strip()
    if not to or not body: return jsonify({"ok": False, "msg": "اكتب الرسالة أولاً"})
    with sqlite3.connect(DB) as c:
        fu, fp, fn, _ = _me(c)
        tu = c.execute("SELECT id,pin,nickname FROM users WHERE pin=? OR nickname=?", (to, to)).fetchone()
        if not tu: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        pr = c.execute("SELECT pm_mode FROM sh_privacy WHERE pin=?", (str(tu[1]),)).fetchone()
        if pr and pr[0] == "friends":
            fr = c.execute("SELECT 1 FROM sh_friends WHERE ((p1=? AND p2=?) OR (p1=? AND p2=?)) AND status='accepted'", (fp, str(tu[1]), str(tu[1]), fp)).fetchone()
            if not fr: return jsonify({"ok": False, "locked": True, "pin": str(tu[1]), "msg": f"🛡️ {tu[2]} حصر الرسائل للأصدقاء المعتمدين فقط"})
        now = datetime.datetime.now().strftime("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,is_read,created_at) VALUES (?,?,?,?,?,?,?,0,?)", (fu, fp, fn, str(tu[0]), str(tu[1]), tu[2], body, now)); c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/send_media", methods=["POST"])
def s_send_media():
    to = str(request.form.get("to") or "").strip()
    f = request.files.get("file")
    if not to or not f: return jsonify({"ok": False, "msg": "اختر ملفاً أولاً"})
    raw = f.read()
    mime = f.mimetype or "image/jpeg"
    mtype = "video" if mime.startswith("video/") else "image"
    b64 = f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")
    with sqlite3.connect(DB) as c:
        fu, fp, fn, _ = _me(c)
        tu = c.execute("SELECT id,pin,nickname FROM users WHERE pin=? OR nickname=?", (to, to)).fetchone()
        if not tu: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        now = datetime.datetime.now().strftime("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,media_url,media_type,is_read,created_at) VALUES (?,?,?,?,?,?,?,?,?,0,?)", (fu, fp, fn, str(tu[0]), str(tu[1]), tu[2], "", b64, mtype, now)); c.commit()
    return jsonify({"ok": True})
