
import os, subprocess, shutil
def _trim_tiktok(fp):
 try:
  import imageio_ffmpeg,subprocess,os
  ff=imageio_ffmpeg.get_ffmpeg_exe()
  t=fp+"_sh.mp4"
  subprocess.run([ff,"-y","-i",fp,"-vf","crop=iw*0.86:ih*0.86","-c:a","copy",t],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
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
    posts = [dict(r) for r in c.execute("SELECT w.*, u.role, u.gender FROM wall w LEFT JOIN users u ON w.user_id=u.id ORDER BY w.id DESC LIMIT 30").fetchall()]
    c.close()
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
        raw_head = f.read(65536).lower()
    f.seek(0)
    fn_low = (f.filename or "").lower()
    if any(k in fn_low or k.encode() in raw_head for k in ["tiktok","snaptik","ssstik","douyin","musical.ly"]):
        return jsonify({"ok": False, "msg": "⚠️ عذراً، لا يُسمح بنشر المقاطع التي تحتوي على علامة تيك توك المائية. يرجى رفع مقطع أصلي نظيف بدون شعارات خارجية."})
    m_url = "/" + fpath

    if not text and not m_url:
        c.close(); return jsonify({'ok': False, 'msg': 'اكتب نصاً أو اختر صورة/فيديو أولاً'})

    u = c.execute("SELECT nickname FROM users WHERE id=?", (uid,)).fetchone()
    c.execute("INSERT INTO wall (user_id, nickname, content, media_url, media_type, likes, created_at) VALUES (?,?,?,?,?,0,?)",
              (uid, u['nickname'], text, m_url, m_type, time.strftime("%H:%M")))
    today_str = time.strftime("%Y-%m-%d")
    limits = {"video": (2, 400), "image": (3, 200), "text": (3, 90)}
    max_c, w_gain = limits.get(m_type, (3, 90))
    day_c = c.execute("SELECT COUNT(*) FROM wall WHERE user_id=? AND substr(created_at,1,10)=?", (uid, today_str)).fetchone()[0]
    if day_c > 8: w_gain = 0
    c.execute("UPDATE users SET points=COALESCE(points,0)+? WHERE id=?", (w_gain, uid))
    c.commit(); c.close()
    msg_ok = f"✦ تم نشر إبداعك! ربحت +{w_gain} وَهَج ش ✦" if w_gain > 0 else "✦ تم نشر إبداعك بنجاح! (بلغت الحد اليومي للوَهَج)"
    return jsonify({"ok": True, "msg": msg_ok})

@wall_bp.route('/wall/like/<int:pid>', methods=['POST'])
def like_wall_post(pid):
    c = sqlite3.connect(DB)
    c.execute("UPDATE wall SET likes=likes+1 WHERE id=?", (pid,))
    c.commit(); c.close()
    return jsonify({'ok': True})

@wall_bp.route("/wall/comment/<int:pid>",methods=["GET","POST"])
def wc(pid):
 c=sqlite3.connect(DB);c.execute("CREATE TABLE IF NOT EXISTS wall_comments(id INTEGER PRIMARY KEY AUTOINCREMENT,post_id INTEGER,nickname TEXT,body TEXT)")
 if request.method=="POST":
  u=session.get("user_id");b=(request.json.get("body") or "").strip()
  if u and b:n=c.execute("SELECT nickname FROM users WHERE id=?",(u,)).fetchone()[0];c.execute("INSERT INTO wall_comments(post_id,nickname,body) VALUES(?,?,?)",(pid,n,b));c.commit()
 r=c.execute("SELECT nickname,body FROM wall_comments WHERE post_id=? ORDER BY id DESC LIMIT 20",(pid,)).fetchall();c.close();return jsonify({"ok":True,"comments":[{"n":x[0],"b":x[1]} for x in r]})
@wall_bp.route("/wall/repost/<int:pid>",methods=["POST"])
def wr(pid):
 u=session.get("user_id");c=sqlite3.connect(DB);o=c.execute("SELECT w.text,w.media_url,w.media_type,u.nickname,u.pin FROM wall w JOIN users u ON w.user_id=u.id WHERE w.id=?",(pid,)).fetchone()
 if u and o:c.execute("INSERT INTO wall(user_id,text,media_url,media_type,likes,created_at) VALUES(?,?,?,?,0,?)",(u,f"🔁 تدوين من {o[3]} (PIN:{o[4]})",o[1],o[2],time.strftime("%Y-%m-%d %H:%M")));c.commit()
 c.close();return jsonify({"ok":True})
