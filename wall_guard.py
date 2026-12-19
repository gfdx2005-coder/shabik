import db_cloud

import os, subprocess, shutil
def _trim_tiktok(fp):
    if not shutil.which("ffmpeg"): return
    try:
        d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",fp]).decode().strip())
        if d>5.0:
            t=fp+"_sh.mp4"
            subprocess.run(["ffmpeg","-y","-i",fp,"-t",str(round(d-2.5,2)),"-c","copy",t],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            if os.path.exists(t) and os.path.getsize(t)>1000: os.replace(t,fp)
    except Exception: pass
import os, time, sqlite3, subprocess
from PIL import Image
from flask import Blueprint, request, session, jsonify

wall_bp = Blueprint('wall_guard', __name__)
DB = 'shabik_v2.db'
os.makedirs('static/wall', exist_ok=True)

BAD_WORDS = ["سكس", "اباح", "إباح", "نيك", "طيز", "شرموط", "قحب", "عاهر", "كسم", "لعن", "خنزير", "كلب", "porn", "sex", "nude", "xxx"]

def init_wall_db():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS wall (id INTEGER PRIMARY KEY, user_id INTEGER, nickname TEXT, content TEXT, created_at TEXT)"); c.execute("CREATE TABLE IF NOT EXISTS wall_bans (user_id INTEGER PRIMARY KEY, ban_until INTEGER)")
    cols = [r[1] for r in c.execute("PRAGMA table_info(wall)").fetchall()]
    if 'media_url' not in cols:
        c.execute("ALTER TABLE wall ADD COLUMN media_url TEXT DEFAULT ''")
    if 'media_type' not in cols:
        c.execute("ALTER TABLE wall ADD COLUMN media_type TEXT DEFAULT 'text'")
    if 'likes' not in cols:
        c.execute("ALTER TABLE wall ADD COLUMN likes INTEGER DEFAULT 0")
    c.commit(); c.close()

init_wall_db()

def ai_scan_image(path):
    try:
        im = Image.open(path).convert("RGB").resize((120, 120))
        px = list(im.getdata())
        skin = sum(1 for r, g, b in px if r > 95 and g > 40 and b > 20 and r > g and r > b and abs(r - g) > 15)
        return (skin / len(px)) < 0.62
    except Exception:
        return True

def ai_scan_media(path, mtype):
    if mtype == 'image':
        return ai_scan_image(path)
    elif mtype == 'video':
        frame = path + "_f.jpg"
        subprocess.run(["ffmpeg", "-y", "-i", path, "-ss", "00:00:01", "-vframes", "1", frame], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(frame):
            ok = ai_scan_image(frame)
            os.remove(frame)
            return ok
    return True

@wall_bp.route('/wall/feed', methods=['GET'])
def get_wall_feed():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS sh_cmts2(id INTEGER PRIMARY KEY AUTOINCREMENT,pid INTEGER,nick TEXT,txt TEXT,img TEXT,likes INTEGER DEFAULT 0)")
    posts = [dict(r) for r in c.execute("SELECT w.*, u.role, u.gender, COALESCE(u.avatar,'') AS avatar, COALESCE(u.pin,'111') AS pin, (SELECT COUNT(*) FROM sh_cmts2 WHERE pid=w.id) AS cmt_cnt FROM wall w LEFT JOIN users u ON w.user_id=u.id ORDER BY w.id DESC LIMIT 30").fetchall()]
    c.close()
    for _p in posts:
        _c = _p.get('content') or ''
        if _c.startswith('REPOST_OF:'):
            _pts = _c.split('|', 2)
            _on = _pts[1] if len(_pts) > 1 else 'عضو'
            _rt = _pts[2] if len(_pts) > 2 else ''
            _p['content'] = f'<span style="font-size:11.5px;color:#d4af37;opacity:0.9;">🔄 أعاد تدوين منشور @{_on}</span>' + (f'<br>{_rt}' if _rt else '')
    return jsonify({'posts': posts})

@wall_bp.route('/wall/post', methods=['POST'])
def create_wall_post():
    if 'user_id' not in session: return jsonify({'ok': False, 'msg': 'يرجى تسجيل الدخول'})
    uid = session['user_id']; now = int(time.time())
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    ban = c.execute("SELECT ban_until FROM wall_bans WHERE user_id=?", (uid,)).fetchone()
    if ban and ban['ban_until'] > now:
        mins = max(1, (ban['ban_until'] - now) // 60)
        c.close()
        return jsonify({'ok': False, 'msg': f"🛡️ بوت الرقابة: أنت محظور من النشر لمدة {mins} دقيقة لمخالفة القوانين!"})

    text = (request.form.get('text') or '').strip()
    file = request.files.get('media')
    if any(w in text.lower() for w in BAD_WORDS) or (file and any(w in file.filename.lower() for w in BAD_WORDS)):
        c.execute("INSERT OR REPLACE INTO wall_bans (user_id, ban_until) VALUES (?,?)", (uid, now + 3600))
        c.commit(); c.close()
        return jsonify({'ok': False, 'msg': "🛡️ بوت الرقابة الذكي: تم رفض المحتوى وحظرك من النشر لمدة ساعة (60 دقيقة)!"})

    m_url, m_type = "", "text"
    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.webp', '.gif']: m_type = 'image'
        elif ext in ['.mp4', '.webm', '.mov']: m_type = 'video'
        else: c.close(); return jsonify({'ok': False, 'msg': 'صيغة الملف غير مدعومة!'})
        fname = f"w_{uid}_{now}{ext}"
        fpath = f"static/wall/{fname}"
        file.save(fpath)
        if not ai_scan_media(fpath, m_type):
            os.remove(fpath)
            c.execute("INSERT OR REPLACE INTO wall_bans (user_id, ban_until) VALUES (?,?)", (uid, now + 3600))
            c.commit(); c.close()
            return jsonify({'ok': False, 'msg': "🛡️ بوت الرقابة الذكي: تم اكتشاف محتوى غير لائق! حُذف الملف وتم حظرك ساعة كاملة."})
        pass
    m_url = "/" + fpath if "fpath" in locals() and fpath else ""

    if not text and not m_url:
        c.close(); return jsonify({'ok': False, 'msg': 'اكتب نصاً أو اختر صورة/فيديو أولاً'})

    u = c.execute("SELECT nickname,avatar FROM users WHERE id=?", (uid,)).fetchone()
    c.execute("INSERT INTO wall (user_id, nickname, content, media_url, media_type, likes, created_at) VALUES (?,?,?,?,?,0,?)",
              (uid, u['nickname'], text, m_url, m_type, time.strftime("%H:%M")))
    today_str = time.strftime("%Y-%m-%d")
    limits = {"video": (2, 400), "image": (2, 200), "text": (1, 90)}
    max_c, w_gain = limits.get(m_type, (3, 90))
    day_c = c.execute("SELECT COUNT(*) FROM wall WHERE user_id=? AND substr(created_at,1,10)=?", (uid, today_str)).fetchone()[0]
    if day_c > 8: w_gain = 0
    c.execute("UPDATE users SET points=COALESCE(points,0)+? WHERE id=?", (w_gain, uid))
    c.commit(); c.close()
    msg_ok = f"✦ تم نشر إبداعك! ربحت +{w_gain} وَهَج ش ✦" if w_gain > 0 else "✦ تم نشر إبداعك بنجاح! (بلغت الحد اليومي للوَهَج)"
    return jsonify({"ok": True, "msg": msg_ok})

@wall_bp.route("/wall/like/<int:pid>", methods=["POST"])
def wall_like_fair(pid):
    uid = session.get("user_id")
    if not uid: return jsonify({"ok": False})
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS wall_likes (user_id INTEGER, post_id INTEGER, PRIMARY KEY(user_id, post_id))")
    ex = c.execute("SELECT 1 FROM wall_likes WHERE user_id=? AND post_id=?", (uid, pid)).fetchone()
    if ex:
        c.execute("DELETE FROM wall_likes WHERE user_id=? AND post_id=?", (uid, pid))
    else:
        c.execute("INSERT INTO wall_likes (user_id, post_id) VALUES (?,?)", (uid, pid))
    cnt = c.execute("SELECT COUNT(*) FROM wall_likes WHERE post_id=?", (pid,)).fetchone()[0]
    c.execute("UPDATE wall SET likes=? WHERE id=?", (cnt, pid))
    c.commit(); c.close()
    return jsonify({"ok": True, "likes": cnt})


@wall_bp.route("/wall/cmt/<int:pid>", methods=["GET", "POST"])
def sh_cmt(pid):
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS sh_cmts2(id INTEGER PRIMARY KEY AUTOINCREMENT,pid INTEGER,nick TEXT,txt TEXT,img TEXT,likes INTEGER DEFAULT 0)")
    if request.method == "POST":
        b = (request.form.get("body") or (request.get_json(silent=True) or {}).get("body") or "").strip()
        u = session.get("user_id")
        row = c.execute("SELECT nickname FROM users WHERE id=?", (u,)).fetchone() if u else None
        im = ""
        f = request.files.get("img")
        if f and f.filename:
            fn = f"cmt_{int(time.time()*1000)}.jpg"
            fp = os.path.join("static", "uploads", "wall", fn)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            f.save(fp)
            im = "/" + fp
        if b or im:
            c.execute("INSERT INTO sh_cmts2(pid,nick,txt,img,likes) VALUES(?,?,?,?,0)", (pid, row[0] if row else "عضو ش ✦", b, im))
            c.commit()
    rows = c.execute("SELECT c.id,c.nick,c.txt,c.img,c.likes,u.avatar FROM sh_cmts2 c LEFT JOIN users u ON TRIM(c.nick)=TRIM(u.nickname) WHERE c.pid=? ORDER BY c.id DESC LIMIT 40", (pid,)).fetchall()
    c.close()
    return jsonify({"ok": True, "count": len(rows), "comments": [{"id": r[0], "n": r[1], "b": r[2], "img": r[3], "lk": r[4], "av": r[5] or ""} for r in rows]})

@wall_bp.route("/wall/cmt_like/<int:cid>", methods=["POST"])
def sh_cmt_lk(cid):
    c = sqlite3.connect(DB)
    try:
        c.execute("ALTER TABLE sh_cmts2 ADD COLUMN likes INTEGER DEFAULT 0")
    except Exception:
        pass
    c.execute("CREATE TABLE IF NOT EXISTS sh_cmt_likes(uid INTEGER,cid INTEGER,PRIMARY KEY(uid,cid))")
    u = session.get("user_id") or 0
    if u:
        ex = c.execute("SELECT 1 FROM sh_cmt_likes WHERE uid=? AND cid=?", (u, cid)).fetchone()
        if ex:
            c.execute("DELETE FROM sh_cmt_likes WHERE uid=? AND cid=?", (u, cid))
        else:
            c.execute("INSERT INTO sh_cmt_likes(uid,cid) VALUES(?,?)", (u, cid))
        cnt = c.execute("SELECT COUNT(*) FROM sh_cmt_likes WHERE cid=?", (cid,)).fetchone()[0]
        c.execute("UPDATE sh_cmts2 SET likes=? WHERE id=?", (cnt, cid))
        c.commit()
    c.close()
    return jsonify({"ok": True, "likes": cnt})

@wall_bp.route("/wall/user/<nick>")
def wall_uinfo(nick):
    c = sqlite3.connect(DB)
    u = c.execute("SELECT id,nickname,pin,points,avatar FROM users WHERE TRIM(nickname)=TRIM(?)", (nick,)).fetchone()
    if not u:
        c.close()
        return jsonify({"ok": False})
    posts = c.execute("SELECT id,content,media_url,media_type,likes FROM wall WHERE user_id=? ORDER BY id DESC LIMIT 20", (u[0],)).fetchall()
    c.close()
    return jsonify({"ok": True, "id": u[0], "nick": u[1], "pin": u[2], "pts": u[3] or 0, "av": u[4] or "", "posts": [{"id": p[0], "txt": p[1], "url": p[2], "type": p[3], "lk": p[4] or 0} for p in posts]})

@wall_bp.route("/wall/story/<int:uid>", methods=["GET", "POST"])
def sh_story(uid):
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS sh_stories(id INTEGER PRIMARY KEY AUTOINCREMENT,uid INTEGER,url TEXT,mtype TEXT,exp REAL)")
    now = time.time()
    c.execute("DELETE FROM sh_stories WHERE exp<?", (now,))
    if request.method == "POST" and session.get("user_id") == uid:
        f = request.files.get("media")
        if f and f.filename:
            ext = os.path.splitext(f.filename)[1].lower() or ".mp4"
            mt = "video" if ext in [".mp4", ".mov", ".webm"] else "image"
            fn = f"st_{uid}_{int(now)}{ext}"
            fp = os.path.join("static", "uploads", "wall", fn)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            f.save(fp)
            c.execute("INSERT INTO sh_stories(uid,url,mtype,exp) VALUES(?,?,?,?)", (uid, "/" + fp, mt, now + 86400))
    c.commit()
    rows = c.execute("SELECT id,url,mtype FROM sh_stories WHERE uid=? AND exp>=? ORDER BY id DESC", (uid, now)).fetchall()
    c.close()
    return jsonify({"ok": True, "stories": [{"id": r[0], "url": r[1], "type": r[2]} for r in rows]})


@wall_bp.route("/wall/delete/<int:pid>", methods=["POST"])
def wall_del_post(pid):
    u = session.get("user_id")
    if not u:
        return jsonify({"ok": False}), 401
    c = sqlite3.connect(DB)
    row = c.execute("SELECT user_id, media_url FROM wall WHERE id=?", (pid,)).fetchone()
    if row and (row[0] == u or u == 1):
        c.execute("DELETE FROM wall WHERE id=?", (pid,))
        c.execute("DELETE FROM sh_cmts2 WHERE pid=?", (pid,))
        c.commit()
    c.close()
    return jsonify({"ok": True})


@wall_bp.route("/wall/wahaj_coin", methods=["GET", "POST"])
def sh_wahaj_coin():
    import base64
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS sh_cfg(k TEXT PRIMARY KEY, v TEXT)")
    if request.method == "POST" and session.get("user_id"):
        f = request.files.get("coin")
        if f and f.filename:
            raw = f.read()
            os.makedirs("static", exist_ok=True)
            with open("static/wahaj_coin.png", "wb") as out:
                out.write(raw)
            b64 = "data:image/png;base64," + base64.b64encode(raw).decode()
            c.execute("INSERT OR REPLACE INTO sh_cfg(k,v) VALUES('coin',?)", (b64,))
            c.commit()
    row = c.execute("SELECT v FROM sh_cfg WHERE k='coin'").fetchone()
    c.close()
    url = row[0] if (row and row[0]) else ("/static/wahaj_coin.png" if os.path.exists("static/wahaj_coin.png") else "")
    return jsonify({"ok": True, "url": url})



@wall_bp.route("/wall/repost/<int:pid>", methods=["POST"])
def wall_repost(pid):
    u = session.get("user_id")
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    o = c.execute("SELECT * FROM wall WHERE id=?", (pid,)).fetchone()
    reposted = False
    if u and o:
        me = c.execute("SELECT nickname FROM users WHERE id=?", (u,)).fetchone()
        orig_id = pid
        old_c = o["content"] or ""
        if old_c.startswith("REPOST_OF:"):
            parts = old_c.split("|", 2)
            orig_id = int(parts[0].split(":")[1])
            orig_nick = parts[1]
            clean_txt = parts[2] if len(parts) > 2 else ""
        else:
            orig_nick = o["nickname"] or "عضو"
            clean_txt = old_c
        ex = c.execute("SELECT id FROM wall WHERE user_id=? AND content LIKE ?", (u, f"REPOST_OF:{orig_id}|%")).fetchone()
        if ex:
            c.execute("DELETE FROM wall WHERE id=?", (ex["id"],))
            reposted = False
        else:
            new_content = f"REPOST_OF:{orig_id}|{orig_nick}|{clean_txt}"
            import time
            c.execute("INSERT INTO wall (user_id, nickname, content, media_url, media_type, likes, created_at) VALUES (?,?,?,?,?,0,?)",
                      (u, me["nickname"] if me else "عضو", new_content, o["media_url"], o["media_type"], time.strftime("%Y-%m-%d %H:%M")))
            reposted = True
        c.commit()
    c.close()
    return jsonify({"ok": True, "reposted": reposted})

@wall_bp.route("/wall/save/<int:pid>", methods=["POST"])
def wall_save(pid):
    u = session.get("user_id")
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS sh_saved_posts(uid INTEGER, pid INTEGER, PRIMARY KEY(uid, pid))")
    sv = False
    if u:
        ex = c.execute("SELECT 1 FROM sh_saved_posts WHERE uid=? AND pid=?", (u, pid)).fetchone()
        if ex: c.execute("DELETE FROM sh_saved_posts WHERE uid=? AND pid=?", (u, pid))
        else: c.execute("INSERT INTO sh_saved_posts VALUES(?,?)", (u, pid)); sv = True
        c.commit()
    c.close()
    return jsonify({"ok": True, "saved": sv})

@wall_bp.route("/wall/reel_meta/<int:pid>")
def wall_reel_meta(pid):
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    p = c.execute("SELECT w.*, u.avatar AS u_av, u.pin AS u_pin FROM wall w LEFT JOIN users u ON w.user_id=u.id WHERE w.id=?", (pid,)).fetchone()
    if not p:
        c.close()
        return jsonify({"ok": False})
    cnt = p["content"] or ""
    base_id = pid
    reposter = None
    orig_nick = p["nickname"]
    orig_av = p["u_av"] or ""
    orig_pin = p["u_pin"] or ""
    clean_txt = cnt
    if cnt.startswith("REPOST_OF:"):
        parts = cnt.split("|", 2)
        base_id = int(parts[0].split(":")[1])
        orig_nick = parts[1]
        clean_txt = parts[2] if len(parts) > 2 else ""
        reposter = p["nickname"]
        bp = c.execute("SELECT w.likes, u.avatar, u.pin FROM wall w LEFT JOIN users u ON w.user_id=u.id WHERE w.id=?", (base_id,)).fetchone()
        likes = bp["likes"] if bp else p["likes"]
        if bp and bp["avatar"]: orig_av = bp["avatar"]
        if bp and bp["pin"]: orig_pin = bp["pin"]
    else:
        likes = p["likes"] or 0
    cmts = c.execute("SELECT c.id, c.nick, c.txt, COALESCE(c.likes,0) AS likes, u.avatar FROM sh_cmts2 c LEFT JOIN users u ON TRIM(c.nick)=TRIM(u.nickname) WHERE c.pid=? ORDER BY c.id DESC LIMIT 50", (base_id,)).fetchall()
    c.close()
    return jsonify({
        "ok": True, "id": pid, "base_id": base_id, "likes": likes,
        "nickname": orig_nick, "avatar": orig_av, "pin": orig_pin,
        "reposter": reposter, "text": clean_txt,
        "comments": [{"id": r["id"], "u": r["nick"], "b": r["txt"], "lk": r["likes"] or 0, "av": r["avatar"] or ""} for r in cmts]
    })


@wall_bp.route("/wall/memories", methods=["GET", "POST"])
def wall_memories():
    u = session.get("user_id")
    if not u: return jsonify({"ok": False, "items": []})
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS sh_memories (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, media_url TEXT, media_type TEXT, caption TEXT, created_at TEXT)")
    if request.method == "POST":
        f = request.files.get("media")
        cap = (request.form.get("caption") or "").strip()
        m_type = request.form.get("media_type") or "image"
        if f and f.filename:
            ext = os.path.splitext(f.filename)[1].lower() or (".webm" if m_type == "video" else ".jpg")
            fname = f"mem_{u}_{int(time.time())}{ext}"
            fpath = os.path.join("static/wall", fname)
            f.save(fpath)
            c.execute("INSERT INTO sh_memories (user_id, media_url, media_type, caption, created_at) VALUES (?,?,?,?,?)",
                      (u, "/" + fpath, m_type, cap, time.strftime("%Y-%m-%d %H:%M")))
            c.commit()
        c.close()
        return jsonify({"ok": True})
    rows = [dict(r) for r in c.execute("SELECT * FROM sh_memories WHERE user_id=? ORDER BY id DESC", (u,)).fetchall()]
    c.close()
    return jsonify({"ok": True, "items": rows})

@wall_bp.route("/wall/memories/publish/<int:mid>", methods=["POST"])
def wall_memory_publish(mid):
    u = session.get("user_id")
    if not u: return jsonify({"ok": False})
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    m = c.execute("SELECT * FROM sh_memories WHERE id=? AND user_id=?", (mid, u)).fetchone()
    me = c.execute("SELECT nickname FROM users WHERE id=?", (u,)).fetchone()
    if m and me:
        c.execute("INSERT INTO wall (user_id, nickname, content, media_url, media_type, likes, created_at) VALUES (?,?,?,?,?,0,?)",
                  (u, me["nickname"], m["caption"] or "", m["media_url"], m["media_type"], time.strftime("%Y-%m-%d %H:%M")))
        c.commit()
    c.close()
    return jsonify({"ok": True, "msg": "✦ تم نشر ذكراك في النشرة العامة بنجاح! ✦"})

@wall_bp.route("/wall/memories/delete/<int:mid>", methods=["POST"])
def wall_memory_delete(mid):
    u = session.get("user_id")
    if not u: return jsonify({"ok": False})
    c = sqlite3.connect(DB)
    c.execute("DELETE FROM sh_memories WHERE id=? AND user_id=?", (mid, u))
    c.commit()
    c.close()
    return jsonify({"ok": True})
