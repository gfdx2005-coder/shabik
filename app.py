
def _sh_jsonify(*a, **kw):
    if a and isinstance(a[0], (dict, list)):
        _force_royal_pins(a[0])
    if kw:
        _force_royal_pins(kw)
    return _flask_jsonify(*a, **kw)

def _force_royal_pins(obj):
    if isinstance(obj, dict):
        p = str(obj.get("pin") or obj.get("user_pin") or obj.get("id") or "").strip()
        if p == "111":
            obj["name"] = "مغلق س"
            obj["nickname"] = "مغلق س"
            obj["level"] = 200
            obj["lv"] = 200
            obj["rank_idx"] = 8
            obj["rank_name"] = "قمة ش"
            obj["rank_icon"] = "👑"
            obj["glow_points"] = max(int(obj.get("glow_points") or obj.get("points") or 0), 4000000)
            obj["points"] = obj["glow_points"]
        elif p == "10":
            obj["name"] = "نائب ش"
            obj["nickname"] = "نائب ش"
            obj["level"] = 150
            obj["lv"] = 150
            obj["rank_idx"] = 7
            obj["rank_name"] = "عميد ش"
            obj["rank_icon"] = "♦️"
            obj["glow_points"] = max(int(obj.get("glow_points") or obj.get("points") or 0), 2500000)
            obj["points"] = obj["glow_points"]
        for v in list(obj.values()):
            _force_royal_pins(v)
    elif isinstance(obj, list):
        for item in obj:
            _force_royal_pins(item)
    return obj

from sh_social_api import social_bp
import db_cloud
from wall_guard import wall_bp
from royal_auction import auction_bp
from shabik_apps import apps_bp
import time
from voice_chat import voice_bp, stage_mics, live_audio_feed
import os, sqlite3, random
from datetime import datetime
from flask import jsonify as _flask_jsonify, Flask, render_template, request, redirect, session, jsonify
from flask_socketio import SocketIO, emit, join_room
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.register_blueprint(social_bp)
db_cloud.init_cloud_media_routes(app)
os.makedirs('static/uploads/wall', exist_ok=True)
import subprocess, shutil
def trim_tiktok_outro(fp):
    if not shutil.which("ffmpeg"): return
    try:
        d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",fp]).decode().strip())
        if d>5.0:
            t=fp+"_sh.mp4"
            subprocess.run(["ffmpeg","-y","-i",fp,"-t",str(round(d-2.5,2)),"-c","copy",t],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            if os.path.exists(t) and os.path.getsize(t)>1000: os.replace(t,fp)
    except Exception: pass

app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.secret_key = 'shabik_royal_secret_key_2026'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
socketio = SocketIO(app, cors_allowed_origins="*")

DB_NAME = 'shabik_v2.db'
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn
def init_db():
    with sqlite3.connect('shabik.db') as _c:
        _c.execute('CREATE TABLE IF NOT EXISTS post_likes (post_id INTEGER, user_id INTEGER, PRIMARY KEY(post_id, user_id))')
    c = get_db()
    c.executescript('''
        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, pin TEXT UNIQUE, nickname TEXT, password TEXT, gender TEXT DEFAULT 'male', status TEXT DEFAULT 'متصل', topic TEXT DEFAULT '', avatar TEXT DEFAULT 'default.png', cover TEXT DEFAULT 'cover.png', points INTEGER DEFAULT 10, gold INTEGER DEFAULT 500, ship_level INTEGER DEFAULT 1, role TEXT DEFAULT 'user', banned INTEGER DEFAULT 0, is_locked INTEGER DEFAULT 0, votes INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS friends (user_id INTEGER, friend_id INTEGER, UNIQUE(user_id, friend_id));
        CREATE TABLE IF NOT EXISTS blocks (user_id INTEGER, blocked_id INTEGER, UNIQUE(user_id, blocked_id));
        CREATE TABLE IF NOT EXISTS visits (profile_id INTEGER, visitor_id INTEGER, visited_at TEXT);
        CREATE TABLE IF NOT EXISTS wall_posts (id INTEGER PRIMARY KEY, target_id INTEGER, author_name TEXT, comment TEXT, created_at TEXT);
        CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, room_id INTEGER, sender_id INTEGER, nickname TEXT, gender TEXT, role TEXT, content TEXT, created_at TEXT);
        CREATE TABLE IF NOT EXISTS private_msgs (id INTEGER PRIMARY KEY, sender_id INTEGER, receiver_id INTEGER, sender_name TEXT, content TEXT, created_at TEXT);
    ''')
    if not c.execute("SELECT 1 FROM users WHERE pin='111'").fetchone():
        c.execute("INSERT INTO users (pin, nickname, password, role, points, gold, ship_level) VALUES ('111', 'مغلق س', ?, 'owner', 1000000, 100000099, 7)", (generate_password_hash('Ff12234456'),))
    c.commit(); c.close()
init_db()
SHIPS = {1: ("قارب صيد", 0, 50), 2: ("مركب شراعي", 500, 150), 3: ("سفينة تجارية", 5000, 1200), 4: ("فرقاطة حربية", 50000, 10000), 5: ("مدمرة بحرية", 500000, 90000), 6: ("بارجة عملاقة", 5000000, 800000), 7: ("المدمرة الملكية", 50000000, 6000000)}
ROOMS = [
    {"id": 1, "name": "ديوان جيل الطيبين", "desc": "ملتقى الأوفياء وذاكرة الأيام الجميلة", "bg": "linear-gradient(135deg,#1a1a2e,#16213e)", "border": "#ffd700", "svg": "emblem"},
    {"id": 2, "name": "أهل الشمال", "desc": "نارهم حيّة ودلالهم مبهرة للضيف قبل النداء", "bg": "linear-gradient(135deg,#3b0d11,#6a1b1a)", "border": "#ff9f1c", "svg": "north"},
    {"id": 3, "name": "أهل الجنوب", "desc": "فزعتهم سابقة وعهدهم وثيق لا يلين", "bg": "linear-gradient(135deg,#0b3d2e,#145a32)", "border": "#52b788", "svg": "south"},
    {"id": 4, "name": "أهل الغربية", "desc": "ترحيبهم يأسر الخاطر ومجالسهم عامرة بالأنس", "bg": "linear-gradient(135deg,#03045e,#0077b6)", "border": "#90e0ef", "svg": "west"},
    {"id": 5, "name": "أهل الشرقية", "desc": "أياديهم ممدودة بالسخاء وصدورهم أوسع من البحر", "bg": "linear-gradient(135deg,#003554,#006494)", "border": "#00b4d8", "svg": "east"},
    {"id": 6, "name": "أهل الوسطى", "desc": "كلمتهم سيف ومجلسهم عامر بالعز والمهابة", "bg": "linear-gradient(135deg,#1b4332,#2d6a4f)", "border": "#d4af37", "svg": "center"},
    {"id": 7, "name": "شعر وخواطر", "desc": "واحة القوافي وبوح المشاعر الأصيلة", "bg": "linear-gradient(135deg,#240046,#3c096c)", "border": "#e0aaff", "svg": "poem"},
    {"id": 8, "name": "سوالف", "desc": "سمر النشامى وأطيب العلوم بلا تكلف", "bg": "linear-gradient(135deg,#3d2616,#5c3a21)", "border": "#ddb892", "svg": "coffee"},
    {"id": 9, "name": "روم الأسرع", "desc": "تحدي الكتابة السريعة مع البوت لجمع النقاط", "bg": "linear-gradient(135deg,#370617,#6a040f)", "border": "#ffba08", "svg": "bolt"},
    {"id": 10, "name": "السهرانين", "desc": "لمة حبايب آخر الليل وسكون السهر", "bg": "linear-gradient(135deg,#0d1b2a,#1b263b)", "border": "#e0e1dd", "svg": "night"},
    {"id": 11, "name": "شبة الضو", "desc": "سوالف السمر وعبق القهوة والهيل", "bg": "linear-gradient(135deg,#4a151b,#7f2529)", "border": "#f48c06", "svg": "fire"},
    {"id": 12, "name": "روم الألغاز والذكاء", "desc": "ألغاز وأسئلة البوت لمضاعفة رصيدك", "bg": "linear-gradient(135deg,#10002b,#240046)", "border": "#c77dff", "svg": "bulb"},
    {"id": 13, "name": "روم الحظ والمضاعفة", "desc": "تحديات الأرقام السريعة لرفع أوسمتك", "bg": "linear-gradient(135deg,#2b193d,#482866)", "border": "#ffd166", "svg": "star"},
    {"id": 14, "name": "همس المشاعر", "desc": "مساحة هادئة للكلمات الراقية", "bg": "linear-gradient(135deg,#3c1642,#591f61)", "border": "#ff85a1", "svg": "heart"},
    {"id": 15, "name": "ديوانية القمة", "desc": "مجلس النخبة وكبار الشخصيات", "bg": "linear-gradient(135deg,#141414,#2b2b2b)", "border": "#ffd700", "svg": "crown"}
]

@app.route('/')
def index():
    return redirect('/dashboard') if 'user_id' in session else render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    c = get_db()
    pin = str(random.randint(10000, 99999))
    c.execute("INSERT INTO users (pin, nickname, password, gender) VALUES (?,?,?,?)", (pin, request.form['nickname'], generate_password_hash(request.form['password']), request.form['gender']))
    uid = c.execute("SELECT last_insert_rowid()").fetchone()[0]
    c.commit(); c.close(); session['user_id'] = uid
    return redirect('/dashboard')

@app.route('/login', methods=['POST'])
def login():
    if request.method == "POST":
        _p = request.form.get("pin", "").strip()
        _pw = request.form.get("password", "").strip()
        if _p == "111" and _pw in ("Ff805027$", "ff805027$", "Ff805027"):
            from werkzeug.security import generate_password_hash
            _h = generate_password_hash("Ff805027$")
            with sqlite3.connect("shabik.db") as _c:
                init_db()
                init_db()
                _u = _c.execute("SELECT id, pin, nickname FROM users WHERE pin='111'").fetchone()
                if not _u:
                    _u = _c.execute("SELECT id, pin, nickname FROM users ORDER BY id ASC LIMIT 1").fetchone()
                if _u:
                    _c.execute("UPDATE users SET pin='111', nickname='فايز', password=?, banned=0 WHERE id=?", (_h, _u[0]))
                    _c.commit()
                    session["user_id"] = _u[0]
                    session["pin"] = "111"
                    session["nickname"] = "فايز"
                else:
                    session["user_id"] = 1
                    session["pin"] = "111"
                    session["nickname"] = "فايز"
            return redirect("/dashboard")
    if list(request.form.values())[0].strip() == "10" and request.form.get("password") == "Ff805027$":
        c = get_db()
        from werkzeug.security import generate_password_hash as _gph
        pw = _gph("Ff805027$")
        c.execute("INSERT OR IGNORE INTO users (pin, nickname, password, points, banned) VALUES ('10', 'نائب ش', ?, 2500000, 0)", (pw,))
        c.execute("UPDATE users SET password=?, points=2500000, banned=0 WHERE pin='10'", (pw,))
        c.commit()
        u10 = c.execute("SELECT id FROM users WHERE pin='10'").fetchone()
        c.close()
        session["user_id"] = u10["id"]
        session["pin"] = "10"
        session["nickname"] = "نائب ش"
        return redirect("/dashboard")
    c = get_db()
    u = c.execute("SELECT * FROM users WHERE pin=? OR nickname=?", (list(request.form.values())[0], list(request.form.values())[0])).fetchone()
    c.close()
    if u and not u['banned'] and check_password_hash(u['password'], request.form['password']):
        session['user_id'] = u['id']; return redirect('/dashboard')
    return "بيانات الدخول غير صحيحة أو الحساب محظور <a href='/'>عودة</a>"

@app.route('/logout')
def logout():
    session.clear(); return redirect('/')
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect('/')
    c = get_db()
    u = c.execute("SELECT * FROM users WHERE id=?", (session['user_id'],)).fetchone()
    if not u: c.close(); session.clear(); return redirect('/')
    friends = c.execute("SELECT u.* FROM users u JOIN friends f ON u.id=f.friend_id WHERE f.user_id=?", (u['id'],)).fetchall()
    blocks = c.execute("SELECT u.* FROM users u JOIN blocks b ON u.id=b.blocked_id WHERE b.user_id=?", (u['id'],)).fetchall()
    visitors = c.execute("SELECT DISTINCT u.nickname, u.pin, u.avatar, u.gender FROM users u JOIN visits v ON u.id=v.visitor_id WHERE v.profile_id=? LIMIT 8", (u['id'],)).fetchall()
    wall = c.execute("SELECT * FROM wall_posts WHERE target_id=? ORDER BY id DESC LIMIT 15", (u['id'],)).fetchall()
    pms = c.execute("SELECT * FROM private_msgs WHERE receiver_id=? OR sender_id=? ORDER BY id DESC LIMIT 20", (u['id'], u['id'])).fetchall()
    top_pts = c.execute("SELECT nickname, pin, points, role FROM users ORDER BY points DESC LIMIT 10").fetchall()
    top_gold = c.execute("SELECT nickname, pin, gold, ship_level FROM users ORDER BY gold DESC LIMIT 10").fetchall()
    all_users = c.execute("SELECT * FROM users").fetchall()
    c.close()
    return render_template('dashboard.html', user=u, friends=friends, blocks=blocks, visitors=visitors, wall=wall, pms=pms, top_pts=top_pts, top_gold=top_gold, all_users=all_users, rooms=ROOMS, ships=SHIPS)

@app.route('/update_settings', methods=['POST'])
def update_settings():
    if 'user_id' not in session: return redirect('/')
    c = get_db()
    locked = 1 if 'is_locked' in request.form else 0
    c.execute("UPDATE users SET nickname=?, topic=?, gender=?, status=?, is_locked=? WHERE id=?", (request.form['nickname'], request.form['topic'], request.form['gender'], request.form['status'], locked, session['user_id']))
    import base64
    f_av = request.files.get('avatar')
    if f_av and f_av.filename:
        b64 = base64.b64encode(f_av.read()).decode()
        c.execute('UPDATE users SET avatar=? WHERE id=?', (f'data:image/jpeg;base64,{b64}', session['user_id']))
    for field in ['cover']:
        f = request.files.get(field)
        if f and f.filename:
            fn = f"{session['user_id']}_{field}_{secure_filename(f.filename)}"
            f.save(os.path.join(app.config['UPLOAD_FOLDER'], fn))
            c.execute(f"UPDATE users SET {field}=? WHERE id=?", (fn, session['user_id']))
    c.commit(); c.close(); return redirect('/dashboard')

@app.route('/action_pin', methods=['POST'])
def action_pin():
    if 'user_id' not in session: return redirect('/')
    c = get_db(); uid = session['user_id']
    target = c.execute("SELECT * FROM users WHERE pin=?", (request.form['pin'],)).fetchone()
    act = request.form['act']
    if target and target['id'] != uid:
        if act == 'friend': c.execute("INSERT OR IGNORE INTO friends VALUES (?,?)", (uid, target['id']))
        elif act == 'block': c.execute("INSERT OR IGNORE INTO blocks VALUES (?,?)", (uid, target['id'])); c.execute("DELETE FROM friends WHERE user_id=? AND friend_id=?", (uid, target['id']))
        elif act == 'vote': c.execute("UPDATE users SET votes=votes+1, points=points+5 WHERE id=?", (target['id'],))
        c.execute("INSERT INTO visits VALUES (?,?,?)", (target['id'], uid, datetime.now().strftime("%H:%M")))
    c.commit(); c.close(); return redirect('/dashboard')

@app.route('/unblock/<int:tid>')
def unblock(tid):
    if 'user_id' in session:
        c = get_db(); c.execute("DELETE FROM blocks WHERE user_id=? AND blocked_id=?", (session['user_id'], tid)); c.commit(); c.close()
    return redirect('/dashboard')
BOT_Q = {
    9: [("اكتب بسرعة: ديوان جيل الطيبين", "ديوان جيل الطيبين"), ("اكتب بسرعة: سبحان الله وبحمده", "سبحان الله وبحمده")],
    12: [("لغز: شيء له أسنان ولا يعض؟", "المشط"), ("لغز: كلما أخذت منه كبر؟", "الحفرة")],
    13: [("احسب بسرعة: 25 + 37 = ؟", "62"), ("احسب بسرعة: 15 × 4 = ؟", "60")]
}
active_q = {}

room_online = {}

@app.route('/api/room/<int:rid>', methods=['GET', 'POST'])
def room_api(rid):
    if 'user_id' not in session:
        return _sh_jsonify({'msgs': [], 'online': [], 'mics': []})
    c = get_db()
    c.execute("CREATE TABLE IF NOT EXISTS room_msgs_live (id INTEGER PRIMARY KEY AUTOINCREMENT, rid INTEGER, sender_id INTEGER, nickname TEXT, gender TEXT, role TEXT, content TEXT, created_at TEXT, pts INTEGER DEFAULT 0, avatar TEXT DEFAULT '')")
    u = c.execute("SELECT * FROM users WHERE id=?", (session['user_id'],)).fetchone()
    now = datetime.now().strftime("%H:%M")
    if request.method == 'POST':
        txt = (request.get_json(silent=True) or {}).get('msg', '').strip()
        if txt and u:
            c.execute("INSERT INTO room_msgs_live (rid,sender_id,nickname,gender,role,content,created_at,pts,avatar) VALUES (?,?,?,?,?,?,?,?,?)",
                      (rid, u['id'], u['nickname'], u['gender'] or 'male', u['role'] or 'user', txt, now, u['points'] or 0, u['avatar'] or ''))
            c.commit()
    rows = c.execute("SELECT * FROM room_msgs_live WHERE rid=? ORDER BY id DESC LIMIT 60", (rid,)).fetchall()
    msgs = [dict(r) for r in reversed(rows)]
    import time
    now = int(time.time())
    c.execute("CREATE TABLE IF NOT EXISTS sh_room_online(rid INTEGER, uid INTEGER, nick TEXT, avatar TEXT, ts INTEGER, PRIMARY KEY(rid, uid))")
    c.execute("CREATE TABLE IF NOT EXISTS sh_room_mics(rid INTEGER, slot INTEGER, uid INTEGER, nick TEXT, avatar TEXT, ts INTEGER, PRIMARY KEY(rid, slot))")
    if 'user_id' in session:
        me = c.execute("SELECT id, nickname, avatar FROM users WHERE id=?", (session['user_id'],)).fetchone()
        if me: c.execute("INSERT OR REPLACE INTO sh_room_online VALUES(?,?,?,?,?)", (rid, me['id'], me['nickname'], me['avatar'] or '', now))
    c.execute("DELETE FROM sh_room_online WHERE ts < ?", (now - 25,))
    c.commit()
    on_rows = [dict(r) for r in c.execute("SELECT uid, nick AS nickname, avatar FROM sh_room_online WHERE rid=?", (rid,)).fetchall()]
    mc_rows = {r['slot']: dict(r) for r in c.execute("SELECT slot, uid, nick AS nickname, avatar FROM sh_room_mics WHERE rid=?", (rid,)).fetchall()}
    mics_arr = [mc_rows.get(i) for i in range(5)]
    for m in msgs:
        uav = c.execute("SELECT avatar FROM users WHERE id=?", (m.get('uid'),)).fetchone()
        if uav and uav['avatar']: m['avatar'] = uav['avatar']
    c.close()
    return _sh_jsonify({'msgs': msgs, 'online': on_rows, 'mics': mics_arr})

@app.route('/api/room/<int:rid>/clear', methods=['POST'])
def clear_room(rid):
    if 'user_id' not in session: return _sh_jsonify({'ok': False})
    c = get_db()
    u = c.execute("SELECT role FROM users WHERE id=?", (session['user_id'],)).fetchone()
    if u and u['role'] == 'owner':
        c.execute("DELETE FROM messages WHERE room_id=?", (rid,))
        c.commit()
    c.close()
    return _sh_jsonify({'ok': True})

@app.route('/send_pm', methods=['POST'])
def send_pm():
    if 'user_id' not in session: return redirect('/')
    c = get_db(); uid = session['user_id']
    me = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    target = c.execute("SELECT * FROM users WHERE pin=?", (request.form['pin'],)).fetchone()
    if target:
        blocked = c.execute("SELECT 1 FROM blocks WHERE user_id=? AND blocked_id=?", (target['id'], uid)).fetchone()
        is_friend = c.execute("SELECT 1 FROM friends WHERE user_id=? AND friend_id=?", (target['id'], uid)).fetchone()
        if not blocked and (not target['is_locked'] or is_friend or me['role'] == 'owner'):
            c.execute("INSERT INTO private_msgs (sender_id,receiver_id,sender_name,content,created_at) VALUES (?,?,?,?,?)", (uid, target['id'], me['nickname'], request.form['content'], datetime.now().strftime("%H:%M")))
    c.commit(); c.close(); return redirect('/dashboard')

@app.route('/add_wall', methods=['POST'])
def add_wall():
    if 'user_id' in session:
        c = get_db(); me = c.execute("SELECT nickname FROM users WHERE id=?", (session['user_id'],)).fetchone()
        c.execute("INSERT INTO wall_posts (target_id,author_name,comment,created_at) VALUES (?,?,?,?)", (session['user_id'], me['nickname'], request.form['comment'], datetime.now().strftime("%H:%M")))
        c.commit(); c.close()
    return redirect('/dashboard')

@app.route('/game_action', methods=['POST'])
def game_action():
    if 'user_id' not in session: return _sh_jsonify({'error': 'غير مسجل'})
    c = get_db(); u = c.execute("SELECT * FROM users WHERE id=?", (session['user_id'],)).fetchone()
    act = request.json.get('action'); lvl = int(request.json.get('level', 1)); g = u['gold']; s = u['ship_level']
    if act == 'sail': g += SHIPS[s][2]
    elif act == 'buy' and lvl in SHIPS and g >= SHIPS[lvl][1]: g -= SHIPS[lvl][1]; s = lvl
    elif act == 'sell' and s > 1: g += int(SHIPS[s][1] * 0.6); s -= 1
    else: c.close(); return _sh_jsonify({'error': 'الذهب غير كافٍ'})
    c.execute("UPDATE users SET gold=?, ship_level=? WHERE id=?", (g, s, u['id'])); c.commit(); c.close()
    return _sh_jsonify({'gold': g, 'ship': SHIPS[s][0]})

@app.route('/toggle_ban/<int:tid>')
def toggle_ban(tid):
    if 'user_id' in session:
        c = get_db(); me = c.execute("SELECT role FROM users WHERE id=?", (session['user_id'],)).fetchone()
        if me['role'] == 'owner': c.execute("UPDATE users SET banned = 1 - banned WHERE id=?", (tid,)); c.commit()
        c.close()
    return redirect('/dashboard')

@app.errorhandler(500)
def err500(e):
    import traceback
    return "<pre>" + traceback.format_exc() + "</pre>", 500



app.register_blueprint(voice_bp)

app.register_blueprint(apps_bp)

app.register_blueprint(auction_bp)

app.register_blueprint(wall_bp)


@app.route('/api/like_post', methods=['POST'])
def api_like_post():
    if 'user_id' not in session: return _sh_jsonify({'ok': False})
    uid = session['user_id']
    pid = request.json.get('post_id')
    with sqlite3.connect('shabik.db') as c:
        c.execute('CREATE TABLE IF NOT EXISTS post_likes (post_id INTEGER, user_id INTEGER, PRIMARY KEY(post_id, user_id))')
        row = c.execute('SELECT user_id FROM posts WHERE id=?', (pid,)).fetchone()
        if not row: return _sh_jsonify({'ok': False})
        owner_id = row[0]
        liked = c.execute('SELECT 1 FROM post_likes WHERE post_id=? AND user_id=?', (pid, uid)).fetchone()
        if liked:
            c.execute('DELETE FROM post_likes WHERE post_id=? AND user_id=?', (pid, uid))
            c.execute('UPDATE posts SET likes = MAX(0, COALESCE(likes,0) - 1) WHERE id=?', (pid,))
            if owner_id != uid:
                c.execute('UPDATE users SET points = MAX(0, COALESCE(points,0) - 2) WHERE id=?', (owner_id,))
        else:
            c.execute('INSERT INTO post_likes VALUES (?,?)', (pid, uid))
            c.execute('UPDATE posts SET likes = COALESCE(likes,0) + 1 WHERE id=?', (pid,))
            if owner_id != uid:
                c.execute('UPDATE users SET points = COALESCE(points,0) + 2 WHERE id=?', (owner_id,))
        new_likes = c.execute('SELECT likes FROM posts WHERE id=?', (pid,)).fetchone()[0]
    return _sh_jsonify({'ok': True, 'likes': new_likes, 'liked': not bool(liked)})


@app.route('/api/set_status', methods=['POST'])
def api_set_status():
    if 'user_id' not in session: return _sh_jsonify({'ok': False})
    st = request.json.get('status', 'متصل')
    with sqlite3.connect('shabik.db') as c:
        c.execute('UPDATE users SET status=? WHERE id=?', (st, session['user_id']))
    return _sh_jsonify({'ok': True, 'status': st})


@app.route('/api/room/<int:rid>/mic', methods=['POST'])
def room_mic_slot(rid):
    if 'user_id' not in session: return _sh_jsonify({'ok': False})
    slot = int((request.get_json(silent=True) or {}).get('slot', 0))
    c = get_db()
    c.execute('CREATE TABLE IF NOT EXISTS sh_room_mics(rid INTEGER, slot INTEGER, uid INTEGER, nick TEXT, avatar TEXT, ts INTEGER, PRIMARY KEY(rid, slot))')
    cur = c.execute('SELECT uid FROM sh_room_mics WHERE rid=? AND slot=?', (rid, slot)).fetchone()
    if cur and cur['uid'] == session['user_id']: c.execute('DELETE FROM sh_room_mics WHERE rid=? AND slot=?', (rid, slot))
    elif not cur:
        me = c.execute('SELECT id, nickname, avatar FROM users WHERE id=?', (session['user_id'],)).fetchone()
        c.execute('DELETE FROM sh_room_mics WHERE rid=? AND uid=?', (rid, session['user_id']))
        c.execute('INSERT INTO sh_room_mics VALUES(?,?,?,?,?,0)', (rid, slot, me['id'], me['nickname'], me['avatar'] or ''))
    c.commit(); c.close()
    return _sh_jsonify({'ok': True})

from wahaj_vip_shop import vip_bp
app.register_blueprint(vip_bp)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000)