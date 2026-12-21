import os
import sqlite3, datetime
from flask import Blueprint, request, jsonify, session
social_bp = Blueprint("social_bp", __name__)
DB = "shabik.db"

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
            c.execute("INSERT OR IGNORE INTO users (pin,nickname,password,points,gold,level,role,banned) VALUES ('111','مغلق س','founder111',3000000,3000000,100,'founder',0)")
            c.execute("INSERT OR IGNORE INTO users (pin,nickname,password,points,gold,level,role,banned) VALUES ('10','نائب ش','deputy10',2500000,2500000,85,'admin',0)")
            c.commit()
    except Exception: pass

@social_bp.route("/api/social/users")
def s_users():
    q = (request.args.get("q") or "").strip()
    if not q: return jsonify({"ok": True, "users": [], "empty_query": True})
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS sh_privacy (pin TEXT PRIMARY KEY, pm_mode TEXT DEFAULT 'all')")
        _, mp, _, _ = _me(c)
        rows = c.execute("SELECT pin,nickname,COALESCE(level,1),COALESCE(points,0) FROM users WHERE pin!=? AND (pin LIKE ? OR nickname LIKE ?) LIMIT 25", (mp, f"%{q}%", f"%{q}%")).fetchall()
        res = []
        for r in rows:
            tp = str(r[0])
            pr = c.execute("SELECT pm_mode FROM sh_privacy WHERE pin=?", (tp,)).fetchone()
            fr = c.execute("SELECT status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
            res.append({"pin":tp,"nickname":r[1] or "عضو","level":int(r[2] or 1),"points":int(r[3] or 0),"pm_mode":pr[0] if pr else "all","friend_status":fr[0] if fr else "none"})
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
    return jsonify({"ok": True, "pin": tp, "nickname": u[1] or f"PIN {tp}", "level": int(u[2] or 1), "points": int(u[3] or 0), "status": fr[0] if fr else "none"})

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
            c.execute("UPDATE sh_friends SET status='accepted' WHERE id=?", (ex[0],))
            c.commit()
            return jsonify({"ok": True, "msg": f"أصبح {u[1]} صديقك المعتمد الآن ✓"})
        c.execute("INSERT INTO sh_friends (p1,p2,status) VALUES (?,?,'pending')", (mp, tp))
        c.commit()
    return jsonify({"ok": True, "msg": f"تم إرسال طلب الصداقة والتنبيه إلى {u[1]} ✓"})

@social_bp.route("/api/social/friend/rej", methods=["POST"])
def s_frej():
    tp = str((request.get_json(silent=True) or {}).get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        c.execute("DELETE FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp))
        c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/threads")
def s_threads():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _me(c)
        rows = c.execute("SELECT id,from_pin,from_nick,to_pin,to_nick,body,is_read,created_at FROM sh_private_msgs WHERE to_pin=? OR from_pin=? ORDER BY id DESC LIMIT 100", (mp, mp)).fetchall()
        seen, threads, unread = {}, [], 0
        for r in rows:
            inc = (str(r[3]) == mp)
            if inc and r[6] == 0: unread += 1
            op, on = (str(r[1]), r[2]) if inc else (str(r[3]), r[4])
            if op not in seen:
                seen[op] = True
                u2 = c.execute("SELECT COALESCE(level,1) FROM users WHERE pin=?", (op,)).fetchone()
                threads.append({"pin": op, "nickname": on, "level": int(u2[0]) if u2 else 1, "last": r[5], "time": r[7], "unread": 1 if (inc and r[6] == 0) else 0})
        fr = c.execute("SELECT p1,p2,status FROM sh_friends WHERE p1=? OR p2=?", (mp, mp)).fetchall()
        friends, reqs = [], []
        for a, b, st in fr:
            op = str(b) if str(a) == mp else str(a)
            u = c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin=?", (op,)).fetchone()
            nk, lv = (u[1], int(u[2])) if u else (f"PIN {op}", 1)
            if st == "accepted": friends.append({"pin": op, "nickname": nk, "level": lv})
            elif st == "pending" and str(b) == mp: reqs.append({"pin": op, "nickname": nk, "level": lv})
    return jsonify({"ok": True, "threads": threads, "friends": friends, "requests": reqs, "unread": unread})

@social_bp.route("/api/social/chat/<op>")
def s_chat(op):
    with sqlite3.connect(DB) as c:
        try: c.execute("ALTER TABLE sh_private_msgs ADD COLUMN media_url TEXT DEFAULT ''")
        except Exception: pass
        try: c.execute("ALTER TABLE sh_private_msgs ADD COLUMN media_type TEXT DEFAULT ''")
        except Exception: pass
        _, mp, _, _ = _me(c)
        c.execute("UPDATE sh_private_msgs SET is_read=1 WHERE to_pin=? AND from_pin=?", (mp, str(op)))
        c.commit()
        cols = [r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()]
        av_c = "avatar" if "avatar" in cols else ("photo" if "photo" in cols else "''")
        u2 = c.execute(f"SELECT nickname, COALESCE(level,1), COALESCE({av_c},'') FROM users WHERE pin=?", (str(op),)).fetchone()
        peer = {"pin": str(op), "nickname": u2[0] if u2 else f"PIN {op}", "level": int(u2[1]) if u2 else 1, "avatar": u2[2] if u2 else ""}
        rows = c.execute("SELECT from_pin,body,COALESCE(media_url,''),COALESCE(media_type,''),created_at FROM sh_private_msgs WHERE (from_pin=? AND to_pin=?) OR (from_pin=? AND to_pin=?) ORDER BY id ASC LIMIT 80", (mp, str(op), str(op), mp)).fetchall()
        u1 = c.execute(f"SELECT nickname, COALESCE(level,1), COALESCE({av_c},'') FROM users WHERE pin=?", (mp,)).fetchone()
        me_info = {"pin": mp, "nickname": u1[0] if u1 else f"PIN {mp}", "level": int(u1[1]) if u1 else 1, "avatar": u1[2] if u1 else ""}
    return jsonify({"ok": True, "me": me_info, "peer": peer, "msgs": [{"mine":(str(r[0])==mp),"body":r[1],"media_url":r[2],"media_type":r[3],"time":r[4]} for r in rows]})

@social_bp.route("/api/social/send_media", methods=["POST"])
def s_send_media():
    to = str(request.form.get("to") or "").strip()
    body = str(request.form.get("body") or "").strip()
    f = request.files.get("file")
    if not to or not f: return jsonify({"ok": False, "msg": "اختر صورة أو فيديو أولاً"})
    ext = os.path.splitext(f.filename or "")[1].lower()
    mtype = "video" if ext in (".mp4", ".webm", ".mov", ".mkv") else "image"
    fname = f"sh_{datetime.datetime.now().strftime('%Y%m%d%H%M%S%f')}{ext or '.jpg'}"
    fpath = os.path.join("static/chat_media", fname)
    f.save(fpath)
    murl = "/" + fpath
    with sqlite3.connect(DB) as c:
        fu, fp, fn, _ = _me(c)
        tu = c.execute("SELECT id,pin,nickname FROM users WHERE pin=? OR nickname=?", (to, to)).fetchone()
        if not tu: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        pr = c.execute("SELECT pm_mode FROM sh_privacy WHERE pin=?", (str(tu[1]),)).fetchone()
        if pr and pr[0] == "friends":
            fr = c.execute("SELECT status FROM sh_friends WHERE ((p1=? AND p2=?) OR (p1=? AND p2=?)) AND status='accepted'", (fp, str(tu[1]), str(tu[1]), fp)).fetchone()
            if not fr: return jsonify({"ok": False, "msg": "🛡️ هذا العضو حصر الرسائل للأصدقاء المعتمدين فقط"})
        now = datetime.datetime.now().strftime("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,media_url,media_type,is_read,created_at) VALUES (?,?,?,?,?,?,?,?,?,0,?)", (fu, fp, fn, str(tu[0]), str(tu[1]), tu[2], body, murl, mtype, now))
        c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/send", methods=["POST"])
def s_send():
    d = request.get_json(silent=True) or {}
    to, body = str(d.get("to") or "").strip(), str(d.get("body") or "").strip()
    if not to or not body: return jsonify({"ok": False, "msg": "اكتب الرسالة أولاً"})
    with sqlite3.connect(DB) as c:
        fu, fp, fn, _ = _me(c)
        c.execute("CREATE TABLE IF NOT EXISTS sh_privacy (pin TEXT PRIMARY KEY, pm_mode TEXT DEFAULT 'all')")
        tu = c.execute("SELECT id,pin,nickname FROM users WHERE pin=? OR nickname=?", (to, to)).fetchone()
        if not tu: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        pr = c.execute("SELECT pm_mode FROM sh_privacy WHERE pin=?", (str(tu[1]),)).fetchone()
        if pr and pr[0] == "friends":
            fr = c.execute("SELECT status FROM sh_friends WHERE ((p1=? AND p2=?) OR (p1=? AND p2=?)) AND status='accepted'", (fp, str(tu[1]), str(tu[1]), fp)).fetchone()
            if not fr:
                return jsonify({"ok": False, "locked": True, "pin": str(tu[1]), "nickname": tu[2], "msg": f"🛡️ {tu[2]} فعّل خصوصية الرسائل للأصدقاء المعتمدين فقط — أرسل له طلب صداقة أولاً!"})
        now = datetime.datetime.now().strftime("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,is_read,created_at) VALUES (?,?,?,?,?,?,?,0,?)", (fu, fp, fn, str(tu[0]), str(tu[1]), tu[2], body, now))
        c.commit()
    return jsonify({"ok": True})

@social_bp.route("/api/social/privacy", methods=["GET", "POST"])
def s_privacy():
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS sh_privacy (pin TEXT PRIMARY KEY, pm_mode TEXT DEFAULT 'all')")
        _, mp, _, _ = _me(c)
        if request.method == "POST":
            mode = (request.get_json(silent=True) or {}).get("pm_mode", "all")
            if mode not in ("all", "friends"): mode = "all"
            c.execute("INSERT OR REPLACE INTO sh_privacy (pin, pm_mode) VALUES (?, ?)", (mp, mode))
            c.commit()
            return jsonify({"ok": True, "pm_mode": mode})
        pr = c.execute("SELECT pm_mode FROM sh_privacy WHERE pin=?", (mp,)).fetchone()
    return jsonify({"ok": True, "pm_mode": pr[0] if pr else "all"})
