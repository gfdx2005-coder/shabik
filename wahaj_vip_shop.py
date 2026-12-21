from flask import Blueprint, request, jsonify, session
import sqlite3, datetime

vip_bp = Blueprint("vip_bp", __name__)
DB = "shabik.db"
BUNDLES = {
    "launch": {"name": "باقة الانطلاقة 🚀", "price": "19 ر.س", "wahaj": 2000, "points": 200, "pins": 0, "badge": ""},
    "glow":   {"name": "باقة التوهّج 🔥", "price": "59 ر.س", "wahaj": 7500, "points": 600, "pins": 2, "badge": "⭐ نجم ش"},
    "royal":  {"name": "باقة النخبة الملكية 👑", "price": "119 ر.س", "wahaj": 20000, "points": 1500, "pins": 3, "badge": "👑 نخبة ش"},
    "legend": {"name": "صندوق المؤسسين الأسطوري 🏆", "price": "299 ر.س", "wahaj": 60000, "points": 20000, "pins": 5, "badge": "🏆 داعم ملكي"}
}

with sqlite3.connect(DB) as _c:
    _c.execute("CREATE TABLE IF NOT EXISTS sh_charge_orders (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, pin TEXT, nickname TEXT, bundle_key TEXT, bundle_name TEXT, price TEXT, wahaj INTEGER, points INTEGER, pins INTEGER, badge TEXT, status TEXT DEFAULT 'pending', created_at TEXT)")
    _c.execute("CREATE TABLE IF NOT EXISTS sh_pinned_posts (pid INTEGER PRIMARY KEY, uid INTEGER, pinned_at TEXT)")
    _c.execute("CREATE TABLE IF NOT EXISTS sh_user_perks (uid INTEGER PRIMARY KEY, pins_left INTEGER DEFAULT 0, vip_badge TEXT DEFAULT '')")
    _c.commit()

@vip_bp.route("/vip/order", methods=["POST"])
def create_charge_order():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False, "msg": "سجّل الدخول أولاً"}), 401
    bkey = ((request.get_json(silent=True) or {}).get("bundle") or request.form.get("bundle") or "").strip()
    b = BUNDLES.get(bkey)
    if not b: return jsonify({"ok": False, "msg": "باقة غير صالحة"}), 400
    with sqlite3.connect(DB) as c:
        u = c.execute("SELECT pin, nickname FROM users WHERE id=?", (uid,)).fetchone()
        pin, nick = (u[0], u[1]) if u else (str(uid), "عضو")
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO sh_charge_orders (uid, pin, nickname, bundle_key, bundle_name, price, wahaj, points, pins, badge, status, created_at) VALUES (?,?,?,?,?,?,?,?,?,?, 'pending', ?)",
                  (uid, pin, nick, bkey, b["name"], b["price"], b["wahaj"], b["points"], b["pins"], b["badge"], now))
        c.commit()
    return jsonify({"ok": True, "msg": f"تم إرسال طلب ({b['name']}) بنجاح لحسابك PIN: {pin}"})

@vip_bp.route("/vip/orders")
def list_charge_orders():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False, "orders": []})
    with sqlite3.connect(DB) as c:
        u = c.execute("SELECT pin FROM users WHERE id=?", (uid,)).fetchone()
        adm = (u and str(u[0]) == "111")
        rows = c.execute("SELECT id,pin,nickname,bundle_name,price,wahaj,status FROM sh_charge_orders ORDER BY id DESC LIMIT 25").fetchall() if adm else c.execute("SELECT id,pin,nickname,bundle_name,price,wahaj,status FROM sh_charge_orders WHERE uid=? ORDER BY id DESC LIMIT 15", (uid,)).fetchall()
        pk = c.execute("SELECT pins_left, vip_badge FROM sh_user_perks WHERE uid=?", (uid,)).fetchone()
    return jsonify({"ok": True, "is_admin": adm, "orders": [{"id":r[0],"pin":r[1],"nickname":r[2],"bundle":r[3],"price":r[4],"wahaj":r[5],"status":r[6]} for r in rows], "pins_left": (999 if adm else (pk[0] if pk else 0)), "badge": (pk[1] if pk else "")})

@vip_bp.route("/vip/approve/<int:oid>", methods=["POST"])
def approve_charge_order(oid):
    uid = session.get("user_id")
    with sqlite3.connect(DB) as c:
        u = c.execute("SELECT pin FROM users WHERE id=?", (uid,)).fetchone() if uid else None
        if not u or str(u[0]) != "111": return jsonify({"ok": False, "msg": "للمؤسس فقط"}), 403
        o = c.execute("SELECT uid,wahaj,points,pins,badge,status,nickname FROM sh_charge_orders WHERE id=?", (oid,)).fetchone()
        if not o or o[5] == "approved": return jsonify({"ok": False, "msg": "معتمد مسبقاً"})
        try: c.execute("UPDATE users SET wahaj=COALESCE(wahaj,0)+?, points=COALESCE(points,0)+? WHERE id=?", (o[1], o[2], o[0]))
        except Exception: pass
        cp = c.execute("SELECT pins_left,vip_badge FROM sh_user_perks WHERE uid=?", (o[0],)).fetchone()
        c.execute("INSERT OR REPLACE INTO sh_user_perks (uid,pins_left,vip_badge) VALUES (?,?,?)", (o[0], (cp[0] if cp else 0)+o[3], o[4] or (cp[1] if cp else "")))
        c.execute("UPDATE sh_charge_orders SET status='approved' WHERE id=?", (oid,))
        c.commit()
    return jsonify({"ok": True, "msg": f"تم شحن {o[1]} وَهَج ش لـ {o[6]} بنجاح!"})

@vip_bp.route("/vip/pins")
def get_pinned_posts():
    with sqlite3.connect(DB) as c:
        return jsonify({"ok": True, "pinned": [r[0] for r in c.execute("SELECT pid FROM sh_pinned_posts ORDER BY pinned_at DESC").fetchall()]})

@vip_bp.route("/vip/pin/<int:pid>", methods=["POST"])
def toggle_pin_post(pid):
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False, "msg": "سجّل الدخول أولاً"}), 401
    with sqlite3.connect(DB) as c:
        u = c.execute("SELECT pin FROM users WHERE id=?", (uid,)).fetchone()
        adm = (u and str(u[0]) == "111")
        if c.execute("SELECT 1 FROM sh_pinned_posts WHERE pid=?", (pid,)).fetchone():
            c.execute("DELETE FROM sh_pinned_posts WHERE pid=?", (pid,))
            c.commit()
            return jsonify({"ok": True, "pinned": False, "msg": "تم إلغاء التثبيت"})
        if not adm:
            pk = c.execute("SELECT pins_left FROM sh_user_perks WHERE uid=?", (uid,)).fetchone()
            if not pk or pk[0] <= 0: return jsonify({"ok": False, "msg": "اشحن باقة التوهّج 🔥 أو النخبة 👑 لتثبيت المنشورات في القمة!"})
            c.execute("UPDATE sh_user_perks SET pins_left=pins_left-1 WHERE uid=?", (uid,))
        c.execute("INSERT OR REPLACE INTO sh_pinned_posts (pid,uid,pinned_at) VALUES (?,?,?)", (pid, uid, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        c.commit()
    return jsonify({"ok": True, "pinned": True, "msg": "تم تثبيت المنشور في القمة بإطار ذهبي متوهج! 📌✨"})

@vip_bp.route("/vip/leaderboard")
def vip_lb():
 with sqlite3.connect(DB) as c:
  rows=c.execute("SELECT pin,nickname,COALESCE(points,0) FROM users ORDER BY COALESCE(points,0) DESC LIMIT 25").fetchall()
 out=[{"pin":str(r[0]),"nickname":r[1] or "عضو","points":(3000000 if str(r[0])=="111" else int(r[2] or 0)),"level":(100 if str(r[0])=="111" else min(100,max(1,(int(r[2] or 0)//30000)+1)))} for r in rows]
 out.sort(key=lambda x:x["points"],reverse=True)
 return jsonify({"ok":True,"leaders":out})

@vip_bp.route("/vip/me")
def vip_me():
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False})
    with sqlite3.connect(DB) as c:
        r = c.execute("SELECT pin, COALESCE(points, 0), COALESCE(wahaj, 0) FROM users WHERE id=?", (uid,)).fetchone()
    if not r: return jsonify({"ok": False})
    pin_s = str(r[0])
    pts = 3000000 if pin_s == "111" else int(r[1] or 0)
    wj = 3000000 if pin_s == "111" else int(r[2] or 0)
    lv = 100 if pin_s == "111" else min(100, max(1, (pts // 30000) + 1))
    return jsonify({"ok": True, "pin": pin_s, "points": pts, "wahaj": wj, "level": lv})

with sqlite3.connect(DB) as _c2:
    _c2.execute("CREATE TABLE IF NOT EXISTS sh_private_msgs (id INTEGER PRIMARY KEY AUTOINCREMENT, from_uid INTEGER, from_pin TEXT, from_nick TEXT, to_uid INTEGER, to_pin TEXT, to_nick TEXT, body TEXT, is_read INTEGER DEFAULT 0, created_at TEXT)")
    _c2.commit()



def _cur_me(c):
    mp = str(session.get("pin") or "").strip()
    uid = session.get("user_id")
    if mp:
        u = c.execute("SELECT id, pin, nickname, COALESCE(level,1) FROM users WHERE pin=?", (mp,)).fetchone()
        if u: return str(u[0]), str(u[1]), u[2] or f"PIN {mp}", int(u[3] or 1)
    if uid:
        u = c.execute("SELECT id, pin, nickname, COALESCE(level,1) FROM users WHERE id=?", (uid,)).fetchone()
        if u: return str(u[0]), str(u[1]), u[2] or f"PIN {u[1]}", int(u[3] or 1)
    return "", mp, str(session.get("nickname") or "عضو"), 1

@vip_bp.before_app_request
def _boot_sh_tables():
    try:
        with sqlite3.connect(DB) as c:
            c.execute("CREATE TABLE IF NOT EXISTS sh_private_msgs (id INTEGER PRIMARY KEY AUTOINCREMENT, from_uid TEXT, from_pin TEXT, from_nick TEXT, to_uid TEXT, to_pin TEXT, to_nick TEXT, body TEXT, is_read INTEGER DEFAULT 0, created_at TEXT)")
            c.execute("CREATE TABLE IF NOT EXISTS sh_friends (id INTEGER PRIMARY KEY AUTOINCREMENT, p1 TEXT, p2 TEXT, status TEXT DEFAULT 'pending', UNIQUE(p1,p2))")
            c.execute("INSERT OR IGNORE INTO users (pin,nickname,password,points,gold,level,role,banned) VALUES ('111','مغلق س','founder111',3000000,3000000,100,'founder',0)")
            c.execute("UPDATE users SET nickname='مغلق س',points=3000000,gold=3000000,level=100,role='founder',banned=0 WHERE pin='111'")
            c.commit()
    except Exception: pass

@vip_bp.route("/vip/pm/unread")
def pm_unread():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        if not mp: return jsonify({"ok": True, "unread": 0, "reqs": 0})
        u_cnt = c.execute("SELECT COUNT(*) FROM sh_private_msgs WHERE to_pin=? AND is_read=0", (mp,)).fetchone()[0]
        r_cnt = c.execute("SELECT COUNT(*) FROM sh_friends WHERE p2=? AND status='pending'", (mp,)).fetchone()[0]
    return jsonify({"ok": True, "unread": int(u_cnt or 0), "reqs": int(r_cnt or 0)})

@vip_bp.route("/vip/pm/send", methods=["POST"])
def pm_send():
    d = request.get_json(silent=True) or request.form
    to = str(d.get("to") or "").strip()
    body = str(d.get("body") or "").strip()
    if not to or not body: return jsonify({"ok": False, "msg": "اكتب رقم PIN أو اسم المستلم ونص الرسالة"})
    with sqlite3.connect(DB) as c:
        f_uid, f_pin, f_nick, _ = _cur_me(c)
        if not f_pin: return jsonify({"ok": False, "msg": "سجّل الدخول أولاً"}), 401
        tu = c.execute("SELECT id, pin, nickname FROM users WHERE pin=? OR nickname=? OR nickname LIKE ?", (to, to, f"%{to}%")).fetchone()
        if not tu: return jsonify({"ok": False, "msg": f"العضو غير موجود: {to}"})
        now = datetime.datetime.now().strftime("%H:%M")
        c.execute("INSERT INTO sh_private_msgs (from_uid,from_pin,from_nick,to_uid,to_pin,to_nick,body,is_read,created_at) VALUES (?,?,?,?,?,?,?,0,?)",
                  (f_uid, f_pin, f_nick, str(tu[0]), str(tu[1]), tu[2], body, now))
        c.commit()
    return jsonify({"ok": True, "msg": "تم الإرسال ✓"})

@vip_bp.route("/vip/pm/threads")
def pm_threads():
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        if not mp: return jsonify({"ok": False, "threads": [], "friends": [], "requests": [], "unread": 0})
        rows = c.execute("SELECT id,from_pin,from_nick,to_pin,to_nick,body,is_read,created_at FROM sh_private_msgs WHERE to_pin=? OR from_pin=? ORDER BY id DESC LIMIT 120", (mp, mp)).fetchall()
        seen, threads, unread = {}, [], 0
        for r in rows:
            inc = (str(r[3]) == mp)
            if inc and r[6] == 0: unread += 1
            opin = str(r[1]) if inc else str(r[3])
            onick = r[2] if inc else r[4]
            if opin not in seen:
                seen[opin] = True
                u2 = c.execute("SELECT COALESCE(level,1), COALESCE(role,'user') FROM users WHERE pin=?", (opin,)).fetchone()
                lv = int(u2[0]) if u2 else 1
                threads.append({"pin": opin, "nickname": onick, "level": lv, "last": r[5], "time": r[7], "unread": 1 if (inc and r[6] == 0) else 0})
        fr = c.execute("SELECT p1,p2,status FROM sh_friends WHERE p1=? OR p2=?", (mp, mp)).fetchall()
        friends, reqs = [], []
        for a, b, st in fr:
            op = str(b) if str(a) == mp else str(a)
            u = c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin=?", (op,)).fetchone()
            nk = u[1] if u else f"PIN {op}"
            lv = int(u[2]) if u else 1
            if st == "accepted": friends.append({"pin": op, "nickname": nk, "level": lv})
            elif st == "pending" and str(b) == mp: reqs.append({"pin": op, "nickname": nk, "level": lv})
    return jsonify({"ok": True, "threads": threads, "friends": friends, "requests": reqs, "unread": unread, "mypin": mp})

@vip_bp.route("/vip/pm/thread/<opin>")
def pm_thread(opin):
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        if not mp: return jsonify({"ok": False, "msgs": []})
        c.execute("UPDATE sh_private_msgs SET is_read=1 WHERE to_pin=? AND from_pin=?", (mp, str(opin)))
        c.commit()
        rows = c.execute("SELECT id,from_pin,from_nick,body,created_at FROM sh_private_msgs WHERE (from_pin=? AND to_pin=?) OR (from_pin=? AND to_pin=?) ORDER BY id ASC LIMIT 80", (mp, str(opin), str(opin), mp)).fetchall()
    return jsonify({"ok": True, "msgs": [{"id":r[0],"mine":(str(r[1])==mp),"nick":r[2],"body":r[3],"time":r[4]} for r in rows]})

@vip_bp.route("/vip/friend/add", methods=["POST"])
def vip_friend_add():
    d = request.get_json(silent=True) or {}
    tp = str(d.get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        if not mp or not tp or tp == mp: return jsonify({"ok": False, "msg": "رقم PIN غير صالح"})
        u = c.execute("SELECT pin,nickname FROM users WHERE pin=? OR nickname=?", (tp, tp)).fetchone()
        if not u: return jsonify({"ok": False, "msg": "العضو غير موجود"})
        tp = str(u[0])
        ex = c.execute("SELECT id,status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
        if ex:
            c.execute("UPDATE sh_friends SET status='accepted' WHERE id=?", (ex[0],))
            c.commit()
            return jsonify({"ok": True, "msg": f"أصبح {u[1]} صديقك الآن ويظهر في المحادثات ✓"})
        c.execute("INSERT INTO sh_friends (p1,p2,status) VALUES (?,?,'pending')", (mp, tp))
        c.commit()
    return jsonify({"ok": True, "msg": f"تم إرسال طلب صداقة إلى {u[1]} (PIN:{tp}) ✓"})

@vip_bp.route("/vip/friend/reject", methods=["POST"])
def vip_friend_reject():
    d = request.get_json(silent=True) or {}
    tp = str(d.get("pin") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        c.execute("DELETE FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp))
        c.commit()
    return jsonify({"ok": True})

@vip_bp.route("/vip/users/search")
def vip_us():
    q = (request.args.get("q") or "").strip()
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        rows = c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin!=? AND (pin LIKE ? OR nickname LIKE ?) LIMIT 30", (mp, f"%{q}%", f"%{q}%")).fetchall() if q else c.execute("SELECT pin,nickname,COALESCE(level,1) FROM users WHERE pin!=? ORDER BY id DESC LIMIT 30", (mp,)).fetchall()
    return jsonify({"ok": True, "users": [{"pin":str(r[0]),"nickname":r[1] or "عضو","level":int(r[2] or 1)} for r in rows]})

@vip_bp.route("/vip/user/card/<qpin>")
def vip_user_card(qpin):
    q = str(qpin or "").strip()
    if not q: return jsonify({"ok": False})
    with sqlite3.connect(DB) as c:
        _, mp, _, _ = _cur_me(c)
        cols = [r[1] for r in c.execute("PRAGMA table_info(users)").fetchall()]
        av_col = "avatar" if "avatar" in cols else ("photo" if "photo" in cols else "''")
        u = c.execute(f"SELECT pin, nickname, COALESCE(level,1), COALESCE(points,0), COALESCE({av_col},'') FROM users WHERE pin=? OR nickname=?", (q, q)).fetchone()
        if not u: return jsonify({"ok": False})
        tp = str(u[0])
        fr = c.execute("SELECT status FROM sh_friends WHERE (p1=? AND p2=?) OR (p1=? AND p2=?)", (mp, tp, tp, mp)).fetchone()
        st = fr[0] if fr else "none"
    return jsonify({"ok": True, "pin": tp, "nickname": u[1] or f"PIN {tp}", "level": int(u[2] or 1), "points": int(u[3] or 0), "avatar": u[4] or "", "friend_status": st, "is_me": (tp == mp)})
