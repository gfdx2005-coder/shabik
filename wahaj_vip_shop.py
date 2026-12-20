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
