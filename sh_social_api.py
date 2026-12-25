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

def _medal(lv):
    if lv >= 100: return "👑 وسام المؤسس"
    if lv >= 80: return "💎 وسام النخبة"
    return "⭐ وسام التميز"

@social_bp.route("/api/social/chat/<op>")
def s_chat(op):
    with sqlite3.connect(DB) as c:
        _, mp, mn, ml = _me(c)
        c.execute("UPDATE sh_private_msgs SET is_read=1 WHERE to_pin=? AND from_pin=?", (mp, str(op))); c.commit()
        u2 = c.execute("SELECT nickname, COALESCE(level,1) FROM users WHERE pin=?", (str(op),)).fetchone()
        plv = int(u2[1]) if u2 else 1
        fav = bool(c.execute("SELECT 1 FROM sh_favs WHERE p1=? AND p2=?", (mp, str(op))).fetchone())
        peer = {"pin": str(op), "nickname": u2[0] if u2 else f"PIN {op}", "level": plv, "medal": _medal(plv), "avatar": _get_av(c, op), "fav": fav}
        me_i = {"pin": mp, "nickname": mn, "level": ml, "medal": _medal(ml), "avatar": _get_av(c, mp)}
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
        now = datetime.datetime.now().strftime("%H:%M")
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
        now = datetime.datetime.now().strftime("%H:%M")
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
        u = c.execute("SELECT pin,nickname,COALESCE(level,1),COALESCE(created_at,'2026') FROM users WHERE pin=? OR nickname=?", (q, q)).fetchone()
        if not u: return "<h3 style='text-align:center;color:#fff;background:#1a0633;padding:40px'>العضو غير موجود</h3>", 404
        tp, nk, lv, dt = str(u[0]), u[1] or f"PIN {u[0]}", int(u[2] or 1), str(u[3] or "2026")[:10]
        if mp and tp != mp:
            now_v = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            c.execute("DELETE FROM sh_visitors WHERE owner_pin=? AND visitor_pin=?", (tp, mp))
            try: c.execute("ALTER TABLE sh_visitors ADD COLUMN seen INTEGER DEFAULT 0")
            except Exception: pass
            c.execute("INSERT INTO sh_visitors (owner_pin, visitor_pin, visitor_nick, visited_at, seen) VALUES (?, ?, ?, ?, 0)", (tp, mp, mn, now_v))
            c.commit()
        av = _get_av(c, tp)
        bio_r = c.execute("SELECT bio FROM sh_bios WHERE pin=?", (tp,)).fetchone()
        bio = bio_r[0] if (bio_r and bio_r[0]) else "عضو في نخبة منصة ش ✨"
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
            fr_html += "<div onclick='location.href=\"/profile/" + fp2 + "\"' style='cursor:pointer;padding:10px;border-bottom:1px solid rgba(255,255,255,.08);display:flex;justify-content:space-between'><b>" + fn2 + "</b><span style='color:#ffd700;font-size:12px'>المستوى " + str(fl2) + " ‹</span></div>"
        if not fr_html: fr_html = "<div style='padding:14px;color:#cbd5e1;font-size:13px'>لا يوجد أصدقاء معتمدون بعد</div>"
        try:
            media_rows = c.execute("SELECT media_url, media_type FROM sh_private_msgs WHERE from_pin=? AND media_url!='' ORDER BY id DESC LIMIT 12", (tp,)).fetchall()
        except Exception:
            media_rows = []
        md_html = "".join(["<img src='" + m[0] + "' style='width:48%;border-radius:12px;margin:1%;border:1px solid #ffd700'>" for m in media_rows if m[1]=="image"]) or "<div style='padding:14px;color:#cbd5e1;font-size:13px'>لا توجد صور منشورة حالياً</div>"
    rk = f"👑 وسام المؤسس الأعلى • المستوى {lv}" if lv >= 100 else (f"💎 وسام النخبة الذهبي • المستوى {lv}" if lv >= 80 else f"⭐ وسام التميز • المستوى {lv}")
    fr_btn = "✓ صديق معتمد" if fr_st == "accepted" else ("⏳ بانتظار القبول" if fr_st == "pending" else "➕ أضف كصديق")
    av_h = f"<img src='{av}' style='width:92px;height:92px;border-radius:50%;object-fit:cover;border:3px solid #ffd700;box-shadow:0 0 22px rgba(255,215,0,.45)'>" if av else "<div style='width:92px;height:92px;border-radius:50%;background:radial-gradient(circle,#3b1768,#160829);border:3px solid #ffd700;box-shadow:0 0 22px rgba(255,215,0,.45);display:flex;align-items:center;justify-content:center;font-size:38px;font-weight:900;color:#ffd700;margin:0 auto'>ش</div>"
    badge = "👑 وسام المؤسس الأعلى" if lv >= 100 else ("💎 وسام النخبة الذهبي" if lv >= 80 else "⭐ وسام التميز")
    body_h = "<div style='margin:18px 0;padding:26px 14px;text-align:center;border:1.5px dashed rgba(255,215,0,.45);border-radius:18px;background:rgba(255,255,255,.04)'><div style='font-size:34px;margin-bottom:8px'>🔒</div><b style='color:#fca5a5;font-size:15px'>هذا الحساب محمي بخصوصية النخبة</b></div>" if locked else f"""
      <div style='text-align:right;color:#d8b4fe;font-size:13px;font-weight:900;margin:16px 0 8px'>- الخيارات الملكية</div>
      <div style='background:rgba(255,255,255,.05);border:1px solid rgba(255,215,0,.28);border-radius:16px;overflow:hidden;text-align:right'>
        <div onclick='togBox("boxFr")' style='cursor:pointer;padding:14px 15px;border-bottom:1px solid rgba(255,255,255,.07);display:flex;justify-content:space-between'><span>👥 دائرة الأصدقاء ({fr_cnt})</span><span style='color:#ffd700'>▼</span></div>
        <div id='boxFr' style='display:none;background:rgba(0,0,0,.3);padding:6px 12px'>{fr_html}</div>
        <div onclick='togBox("boxMd")' style='cursor:pointer;padding:14px 15px;border-bottom:1px solid rgba(255,255,255,.07);display:flex;justify-content:space-between'><span>🖼️ صور ومقاطع ش</span><span style='color:#ffd700'>▼</span></div>
        <div id='boxMd' style='display:none;background:rgba(0,0,0,.3);padding:10px;text-align:center'>{md_html}</div>
        <div onclick='togBox("boxBd")' style='cursor:pointer;padding:14px 15px;display:flex;justify-content:space-between'><span>🎖️ خزانة الأوسمة والإنجازات</span><span style='color:#ffd700'>▼</span></div>
        <div id='boxBd' style='display:none;background:rgba(0,0,0,.3);padding:12px 15px;font-size:13px;line-height:1.9'><div>👑 <b>الرتبة:</b> {rk}</div><div>📅 <b>تاريخ الانضمام:</b> {dt}</div><div>✨ <b>الوسام:</b> {badge}</div></div>
      </div>"""
    return f"""<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta name='viewport' content='width=device-width,initial-scale=1'><title>{nk}</title><style>@keyframes shMedalGlow{{0%,100%{{box-shadow:0 0 8px rgba(255,215,0,.35);transform:scale(1)}}50%{{box-shadow:0 0 18px rgba(255,215,0,.85);transform:scale(1.03)}}}}.sh-medal-anim{{display:inline-block;padding:4px 12px;border-radius:999px;background:rgba(255,215,0,.14);border:1px solid #ffd700;animation:shMedalGlow 2.2s infinite ease-in-out}}</style></head>
    <body style='margin:0;background:linear-gradient(180deg,#1a0633,#0b0217);color:#fff;font-family:sans-serif;min-height:100vh'>
    <div style='max-width:480px;margin:0 auto;padding:14px'>
      <div style='display:flex;justify-content:space-between;align-items:center;padding-bottom:10px;border-bottom:1px solid rgba(255,215,0,.2)'>
        <button onclick='location.href="/dashboard"' style='background:none;border:none;color:#ffd700;font-size:22px;font-weight:900;cursor:pointer'>→</button>
        <b style='color:#ffd700'>PIN: {tp}</b><span style='color:#ffd700;font-weight:900'>ش</span>
      </div>
      <div id='shToast' style='display:none;margin-top:10px;padding:11px;border-radius:12px;background:rgba(255,215,0,.18);border:1px solid #ffd700;color:#ffe875;text-align:center;font-weight:800;font-size:13px'></div>
      <div style='background:radial-gradient(circle at top,#32105c,#16062b);border:1.5px solid #ffd700;border-radius:22px;padding:20px 14px;margin-top:14px;text-align:center'>
        {av_h}<h2 style='margin:10px 0 3px'>{nk}</h2>
        <div style='margin:6px 0'><span class='sh-medal-anim' style='color:#ffe875;font-size:12px;font-weight:900'>{rk}</span> <span style='color:#4ade80;font-size:12px'>• ● متصل</span></div>
        <div style='margin:8px auto 14px;padding:6px 14px;background:rgba(255,255,255,.06);border-radius:999px;display:inline-block;font-size:12px;color:#e9d5ff'>« {bio} »</div>
        <div style='display:flex;gap:10px;justify-content:center'>
          <button id='btnAdd' onclick='addFr()' style='flex:1;padding:11px;border-radius:12px;border:none;background:linear-gradient(135deg,#b88214,#ffe46b);color:#260f00;font-weight:900;cursor:pointer'>{fr_btn}</button>
          <button onclick='location.href="/dashboard?chat={tp}&nk={nk}"' style='flex:1;padding:11px;border-radius:12px;border:1.5px solid #ffd700;background:rgba(255,215,0,.14);color:#ffe875;font-weight:900;cursor:pointer'>✉️ إرسال رسالة</button>
        </div>
      </div>{body_h}
    </div>
    <script>
      function togBox(id){{var e=document.getElementById(id);if(e)e.style.display=e.style.display==="none"?"block":"none";}}
      function addFr(){{fetch("/api/social/friend/add",{{method:"POST",headers:{{"Content-Type":"application/json"}},body:JSON.stringify({{pin:"{tp}"}})}}).then(r=>r.json()).then(d=>{{var t=document.getElementById("shToast");t.innerText=d.msg||"";t.style.display="block";if(d.ok)document.getElementById("btnAdd").innerText=d.status==="accepted"?"✓ صديق معتمد":"⏳ بانتظار القبول";}});}}
    </script></body></html>"""

