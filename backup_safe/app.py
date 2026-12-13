import os, random, sqlite3
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_socketio import SocketIO, emit, join_room
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__); app.config['PROPAGATE_EXCEPTIONS'] = False
app.config['SECRET_KEY'] = 'shabik_classic_kali_final_2026'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
socketio = SocketIO(app, cors_allowed_origins="*")

DB_NAME = "shabik_classic.db"
BANNED_WORDS = ['اباحي', 'سكس', 'كلب', 'حمار', 'لعن', 'كفر', 'يهود', 'نصارى', 'شيعي', 'سني']

def is_clean_name(name):
    return not any(w in name.lower() for w in BANNED_WORDS)

def generate_pin(conn):
    c = conn.cursor()
    while True:
        pin = str(random.randint(100000, 999999))
        c.execute("SELECT id FROM users WHERE pin = ?", (pin,))
        if not c.fetchone():
            return pin

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, pin TEXT UNIQUE NOT NULL, pin_updated_at TEXT NOT NULL,
        nickname TEXT UNIQUE NOT NULL, password TEXT NOT NULL, gender TEXT DEFAULT 'male',
        topic TEXT DEFAULT 'متواجد في شابك', status TEXT DEFAULT 'متصل', avatar TEXT DEFAULT 'default.png',
        cover_img TEXT DEFAULT '', role TEXT DEFAULT 'member', is_banned INTEGER DEFAULT 0,
        points INTEGER DEFAULT 10, gold INTEGER DEFAULT 10000, ship_level INTEGER DEFAULT 1, weapon_power INTEGER DEFAULT 10
    )''')
    c.execute('CREATE TABLE IF NOT EXISTS friends (user_id INTEGER, friend_id INTEGER, UNIQUE(user_id, friend_id))')
    c.execute('CREATE TABLE IF NOT EXISTS wall_posts (id INTEGER PRIMARY KEY AUTOINCREMENT, profile_id INTEGER, author_name TEXT, content TEXT, created_at TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS private_msgs (id INTEGER PRIMARY KEY AUTOINCREMENT, sender_id INTEGER, receiver_id INTEGER, sender_name TEXT, content TEXT, timestamp TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT, room_id INTEGER, nickname TEXT, gender TEXT, role TEXT, points INTEGER, content TEXT, timestamp TEXT)')
    c.execute("SELECT id FROM users WHERE nickname = 'مغلق س'")
    if not c.fetchone():
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("INSERT INTO users (pin, pin_updated_at, nickname, password, gender, topic, role, points, gold, ship_level, weapon_power) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  ('111', now_str, 'مغلق س', generate_password_hash('Ff12234456'), 'male', 'المؤسس والمالك الرسمي', 'owner', 999999, 999999999, 7, 999))
    conn.commit()
    conn.close()

init_db()

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

SHIPS = {
    1: {"name": "قارب صيد", "cost": 0, "income": 1500, "icon": "🛶"},
    2: {"name": "مركب متقدم", "cost": 1000000, "income": 35000, "icon": "🛥️"},
    3: {"name": "مركب ثلجي", "cost": 2500000, "income": 90000, "icon": "🚢"},
    4: {"name": "حفارة", "cost": 4000000, "income": 180000, "icon": "⛴️"},
    5: {"name": "معرض البحرية", "cost": 10000000, "income": 500000, "icon": "🛳️"},
    6: {"name": "مركز أبحاث السفن", "cost": 60000000, "income": 2500000, "icon": "🛰️"},
    7: {"name": "غواصة", "cost": 80000000, "income": 6000000, "icon": "🚤"}
}

@app.route('/')
def index():
    return redirect(url_for('dashboard')) if 'user_id' in session else render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    nickname = request.form.get('nickname', '').strip()
    password = request.form.get('password', '')
    gender = request.form.get('gender', 'male')
    if not nickname or not password or nickname == 'مغلق س' or len(nickname) < 2 or not is_clean_name(nickname):
        flash('الاسم غير صالح أو محجوز')
        return redirect(url_for('index'))
    conn = get_db()
    pin = generate_pin(conn)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.execute("INSERT INTO users (pin, pin_updated_at, nickname, password, gender) VALUES (?, ?, ?, ?, ?)",
                     (pin, now_str, nickname, generate_password_hash(password), gender))
        conn.commit()
        flash(f'تم التسجيل! رمز PIN الخاص بك هو: {pin}')
    except sqlite3.IntegrityError:
        flash('هذا الاسم مسجل مسبقاً')
    finally:
        conn.close()
    return redirect(url_for('index'))

@app.route('/login', methods=['POST'])
def login():
    identifier = request.form.get('identifier', '').strip()
    password = request.form.get('password', '')
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE nickname = ? OR pin = ?", (identifier, identifier)).fetchone()
    conn.close()
    if user and check_password_hash(user['password'], password):
        if user['is_banned'] == 1:
            flash('هذا الحساب محظور')
            return redirect(url_for('index'))
        session.update({'user_id': user['id'], 'nickname': user['nickname'], 'gender': user['gender'], 'role': user['role']})
        return redirect(url_for('dashboard'))
    flash('بيانات الدخول غير صحيحة')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('index'))
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    if not user:
        conn.close()
        session.clear()
        return redirect('/')
    friends = conn.execute("SELECT u.* FROM users u JOIN friends f ON u.id = f.friend_id WHERE f.user_id = ?", (session['user_id'],)).fetchall()
    wall = conn.execute("SELECT * FROM wall_posts WHERE profile_id = ? ORDER BY id DESC LIMIT 15", (session['user_id'],)).fetchall()
    pms = conn.execute("SELECT * FROM private_msgs WHERE receiver_id = ? OR sender_id = ? ORDER BY id DESC LIMIT 30", (session['user_id'], session['user_id'])).fetchall()
    players = conn.execute("SELECT id, nickname, pin, gender, gold, ship_level, weapon_power, is_banned FROM users WHERE id != ?", (session['user_id'],)).fetchall()
    conn.close()
    rooms = [
    {"id": 1, "name": "ديوان جيل الطيبين", "desc": "ملتقى الأوفياء وذاكرة الأيام الجميلة", "bg": "linear-gradient(135deg, #1a1a2e, #16213e)", "border": "#ffd700", "svg": "emblem"},
    {"id": 2, "name": "أهل الشمال", "desc": "نارهم حيّة ودلالهم مبهرة للضيف قبل النداء", "bg": "linear-gradient(135deg, #3b0d11, #6a1b1a)", "border": "#ff9f1c", "svg": "north"},
    {"id": 3, "name": "أهل الجنوب", "desc": "فزعتهم سابقة وعهدهم وثيق لا يلين", "bg": "linear-gradient(135deg, #0b3d2e, #145a32)", "border": "#52b788", "svg": "south"},
    {"id": 4, "name": "أهل الغربية", "desc": "ترحيبهم يأسر الخاطر ومجالسهم عامرة بالأنس", "bg": "linear-gradient(135deg, #03045e, #0077b6)", "border": "#90e0ef", "svg": "west"},
    {"id": 5, "name": "أهل الشرقية", "desc": "أياديهم ممدودة بالسخاء وصدورهم أوسع من البحر", "bg": "linear-gradient(135deg, #003554, #006494)", "border": "#00b4d8", "svg": "east"},
    {"id": 6, "name": "أهل الوسطى", "desc": "كلمتهم سيف ومجلسهم عامر بالعز والمهابة", "bg": "linear-gradient(135deg, #1b4332, #2d6a4f)", "border": "#d4af37", "svg": "center"},
    {"id": 7, "name": "شعر وخواطر", "desc": "واحة القوافي وبوح المشاعر الأصيلة", "bg": "linear-gradient(135deg, #240046, #3c096c)", "border": "#e0aaff", "svg": "poem"},
    {"id": 8, "name": "سوالف", "desc": "سمر النشامى وأطيب العلوم بلا تكلف", "bg": "linear-gradient(135deg, #3d2616, #5c3a21)", "border": "#ddb892", "svg": "coffee"},
    {"id": 9, "name": "روم الأسرع", "desc": "تحدي الكتابة السريعة مع البوت لجمع النقاط", "bg": "linear-gradient(135deg, #370617, #6a040f)", "border": "#ffba08", "svg": "bolt"},
    {"id": 10, "name": "السهرانين", "desc": "لمة حبايب آخر الليل وسكون السهر", "bg": "linear-gradient(135deg, #0d1b2a, #1b263b)", "border": "#e0e1dd", "svg": "night"},
    {"id": 11, "name": "شبة الضو", "desc": "سوالف السمر وعبق القهوة والهيل", "bg": "linear-gradient(135deg, #4a151b, #7f2529)", "border": "#f48c06", "svg": "fire"},
    {"id": 12, "name": "روم الألغاز والذكاء", "desc": "ألغاز وأسئلة البوت لمضاعفة رصيدك", "bg": "linear-gradient(135deg, #10002b, #240046)", "border": "#c77dff", "svg": "bulb"},
    {"id": 13, "name": "روم الحظ والمضاعفة", "desc": "تحديات الأرقام السريعة لرفع أوسمتك", "bg": "linear-gradient(135deg, #2b193d, #482866)", "border": "#ffd166", "svg": "star"},
    {"id": 14, "name": "همس المشاعر", "desc": "مساحة هادئة للكلمات الراقية", "bg": "linear-gradient(135deg, #3c1642, #591f61)", "border": "#ff85a1", "svg": "heart"},
    {"id": 15, "name": "ديوانية القمة", "desc": "مجلس النخبة وكبار الشخصيات", "bg": "linear-gradient(135deg, #141414, #2b2b2b)", "border": "#ffd700", "svg": "crown"}
]
    return render_template('dashboard.html', user=user, friends=friends, wall=wall, pms=pms, rooms=rooms, ships=SHIPS, players=players)

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session: return redirect(url_for('index'))
    new_nick = request.form.get('nickname', '').strip()
    new_topic = request.form.get('topic', '').strip()[:60]
    new_status = request.form.get('status', 'متصل')
    new_gender = request.form.get('gender', 'male')
    conn = get_db()
    if session['role'] != 'owner' and new_nick and new_nick != 'مغلق س' and is_clean_name(new_nick):
        try:
            conn.execute("UPDATE users SET nickname = ? WHERE id = ?", (new_nick, session['user_id']))
            session['nickname'] = new_nick
        except sqlite3.IntegrityError: flash('الاسم مستخدم مسبقاً')
    conn.execute("UPDATE users SET topic = ?, status = ?, gender = ? WHERE id = ?", (new_topic, new_status, new_gender, session['user_id']))
    session['gender'] = new_gender
    for key, col in [('avatar', 'avatar'), ('cover_img', 'cover_img')]:
        f = request.files.get(key)
        if f and f.filename:
            fname = secure_filename(f"{key}_{session['user_id']}_{f.filename}")
            f.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))
            conn.execute(f"UPDATE users SET {col} = ? WHERE id = ?", (fname, session['user_id']))
    conn.commit()
    conn.close()
    flash('تم تحديث الملف الشخصي')
    return redirect(url_for('dashboard'))

@app.route('/change_pin', methods=['POST'])
def change_pin():
    if 'user_id' not in session or session['role'] == 'owner': return redirect(url_for('dashboard'))
    desired = request.form.get('new_pin', '').strip()
    if not desired.isdigit() or not (4 <= len(desired) <= 8):
        flash('ممنوع الرموز الثنائية أو الثلاثية! (4-8 أرقام فقط)')
        return redirect(url_for('dashboard'))
    conn = get_db()
    last = datetime.strptime(conn.execute("SELECT pin_updated_at FROM users WHERE id = ?", (session['user_id'],)).fetchone()['pin_updated_at'], "%Y-%m-%d %H:%M:%S")
    if datetime.now() - last < timedelta(days=90):
        flash(f'لا يمكن تغيير PIN إلا كل 3 أشهر. المتبقي: {90 - (datetime.now() - last).days} يوماً')
        conn.close()
        return redirect(url_for('dashboard'))
    try:
        conn.execute("UPDATE users SET pin = ?, pin_updated_at = ? WHERE id = ?", (desired, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), session['user_id']))
        conn.commit()
        flash(f'تم تغيير PIN إلى {desired}')
    except sqlite3.IntegrityError: flash('الرمز مستخدم مسبقاً')
    finally: conn.close()
    return redirect(url_for('dashboard'))

@app.route('/add_friend', methods=['POST'])
def add_friend():
    if 'user_id' not in session: return redirect(url_for('index'))
    conn = get_db()
    target = conn.execute("SELECT id, nickname FROM users WHERE pin = ?", (request.form.get('pin', '').strip(),)).fetchone()
    if target and target['id'] != session['user_id']:
        try:
            conn.execute("INSERT INTO friends VALUES (?, ?)", (session['user_id'], target['id']))
            conn.commit()
            flash(f"تمت إضافة {target['nickname']}")
        except sqlite3.IntegrityError: flash('موجود مسبقاً')
    else: flash('PIN غير صحيح')
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/post_wall', methods=['POST'])
def post_wall():
    if 'user_id' in session and request.form.get('content', '').strip():
        conn = get_db()
        conn.execute("INSERT INTO wall_posts (profile_id, author_name, content, created_at) VALUES (?, ?, ?, ?)",
                     (session['user_id'], session['nickname'], request.form.get('content').strip()[:150], datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
        conn.close()
    return redirect(url_for('dashboard'))

@app.route('/send_pm', methods=['POST'])
def send_pm():
    if 'user_id' in session and request.form.get('content', '').strip():
        conn = get_db()
        conn.execute("INSERT INTO private_msgs (sender_id, receiver_id, sender_name, content, timestamp) VALUES (?, ?, ?, ?, ?)",
                     (session['user_id'], request.form.get('receiver_id'), session['nickname'], request.form.get('content').strip(), datetime.now().strftime("%H:%M")))
        conn.commit()
        conn.close()
        flash('تم إرسال الرسالة الخاصة')
    return redirect(url_for('dashboard'))

@app.route('/hamoor/sail', methods=['POST'])
def hamoor_sail():
    conn = get_db()
    u = conn.execute("SELECT gold, ship_level FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    new_gold = u['gold'] + SHIPS[u['ship_level']]['income']
    conn.execute("UPDATE users SET gold = ? WHERE id = ?", (new_gold, session['user_id']))
    conn.commit()
    conn.close()
    return jsonify({"gold": new_gold})

@app.route('/hamoor/buy_ship/<int:lvl>', methods=['POST'])
def buy_ship(lvl):
    conn = get_db()
    u = conn.execute("SELECT gold, ship_level FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    if lvl in SHIPS and u['gold'] >= SHIPS[lvl]['cost'] and lvl > u['ship_level']:
        new_gold = u['gold'] - SHIPS[lvl]['cost']
        conn.execute("UPDATE users SET gold = ?, ship_level = ? WHERE id = ?", (new_gold, lvl, session['user_id']))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "gold": new_gold, "ship": SHIPS[lvl]})
    conn.close()
    return jsonify({"success": False, "msg": "الذهب غير كافٍ"})

@app.route('/hamoor/sell_ship', methods=['POST'])
def sell_ship():
    conn = get_db()
    u = conn.execute("SELECT gold, ship_level FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    if u['ship_level'] > 1:
        refund = int(SHIPS[u['ship_level']]['cost'] * 0.6)
        new_gold = u['gold'] + refund
        new_lvl = u['ship_level'] - 1
        conn.execute("UPDATE users SET gold = ?, ship_level = ? WHERE id = ?", (new_gold, new_lvl, session['user_id']))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "gold": new_gold, "ship": SHIPS[new_lvl], "refund": refund})
    conn.close()
    return jsonify({"success": False, "msg": "لا يمكن بيع قارب البداية"})

@app.route('/hamoor/attack/<int:tid>', methods=['POST'])
def attack_player(tid):
    conn = get_db()
    me = conn.execute("SELECT gold, ship_level, weapon_power FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    en = conn.execute("SELECT nickname, gold, ship_level, weapon_power FROM users WHERE id = ?", (tid,)).fetchone()
    if (me['ship_level']*20 + me['weapon_power'] + random.randint(1,30)) >= (en['ship_level']*20 + en['weapon_power'] + random.randint(1,30)):
        loot = int(en['gold'] * 0.15)
        conn.execute("UPDATE users SET gold = gold + ? WHERE id = ?", (loot, session['user_id']))
        conn.execute("UPDATE users SET gold = gold - ? WHERE id = ?", (loot, tid))
        conn.commit()
        conn.close()
        return jsonify({"msg": f"انتصرت على {en['nickname']} وغنمت {loot} ذهب!"})
    loss = int(me['gold'] * 0.05)
    conn.execute("UPDATE users SET gold = gold - ? WHERE id = ?", (loss, session['user_id']))
    conn.commit()
    conn.close()
    return jsonify({"msg": f"خسرت أمام {en['nickname']} وفقدت {loss} ذهب!"})

@app.route('/owner/action', methods=['POST'])
def owner_action():
    if session.get('role') == 'owner':
        val = 1 if request.form.get('action') == 'ban' else 0
        conn = get_db()
        conn.execute("UPDATE users SET is_banned = ? WHERE id = ?", (val, request.form.get('target_id')))
        conn.commit()
        conn.close()
        flash('تم تنفيذ أمر المالك')
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

room_counts = {i: 0 for i in range(1, 16)}

BOT_CHALLENGES = {
    9: [("اكتب بسرعة: سبحان الله وبحمده", "سبحان الله وبحمده"), ("اكتب بسرعة: ديوان جيل الطيبين", "ديوان جيل الطيبين"), ("اكتب بسرعة: أهل الكرم والجود", "أهل الكرم والجود"), ("اكتب بسرعة: لا إله إلا الله", "لا إله إلا الله")],
    12: [("لغز: شيء له أسنان ولا يعض؟", "المشط"), ("لغز: يسير بلا رجلين ولا يدخل إلا بالأذنين؟", "الصوت"), ("لغز: كلما أخذت منه كبر؟", "الحفرة"), ("عاصمة المملكة العربية السعودية؟", "الرياض")],
    13: [("احسب بسرعة: 25 + 37 = ؟", "62"), ("احسب بسرعة: 15 × 4 = ؟", "60"), ("احسب بسرعة: 100 - 38 = ؟", "62"), ("احسب بسرعة: 12 × 5 = ؟", "60")]
}
active_q = {}

def ask_bot(room):
    if room in BOT_CHALLENGES:
        q, a = random.choice(BOT_CHALLENGES[room])
        active_q[room] = (q, a)
        emit('incoming_msg', {'nickname': '🤖 بوت شابك', 'gender': 'male', 'role': 'owner', 'points': 999999, 'content': f"🎯 تحدي جديد (+25 نقطة): {q}", 'timestamp': datetime.now().strftime("%H:%M")}, room=str(room))
    if room in active_q and text == active_q[room][1]:
        conn2 = get_db()
        conn2.execute("UPDATE users SET points = points + 25 WHERE id = ?", (session['user_id'],))
        conn2.commit()
        conn2.close()
        emit('incoming_msg', {'nickname': '🤖 بوت شابك', 'gender': 'male', 'role': 'owner', 'points': 999999, 'content': f"🎉 كفو يا {session['nickname']}! إجابة صحيحة وحصلت على +25 نقطة!", 'timestamp': now}, room=str(room))
        ask_bot(room)



@socketio.on('join_room_event')
def handle_join(data):
    room = int(data.get('room', 1))
    if room_counts.get(room, 0) >= 100: return
    join_room(str(room))
    room_counts[room] = room_counts.get(room, 0) + 1
    conn = get_db()
    msgs = [dict(r) for r in conn.execute("SELECT * FROM messages WHERE room_id = ? ORDER BY id DESC LIMIT 40", (room,)).fetchall()][::-1]
    conn.close()
    emit('chat_history', msgs)
    if room in BOT_CHALLENGES and room not in active_q: ask_bot(room)

@socketio.on('send_chat_msg')
def handle_chat(data):
    if 'user_id' not in session: return
    room, text = int(data.get('room', 1)), data.get('text', '').strip()
    if not text: return
    now = datetime.now().strftime("%H:%M")
    conn = get_db()
    conn.execute("UPDATE users SET points = points + 3 WHERE id = ?", (session['user_id'],))
    row = conn.execute("SELECT points, gender FROM users WHERE id = ?", (session['user_id'],)).fetchone()
    conn.execute("INSERT INTO messages (room_id, nickname, gender, role, points, content, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (room, session['nickname'], row['gender'], session['role'], row['points'], text, now))
    conn.commit()
    conn.close()

    emit('incoming_msg', {'nickname': session['nickname'], 'gender': row['gender'], 'role': session['role'], 'points': row['points'], 'content': text, 'timestamp': now}, room=str(room))
    if room in active_q and text == active_q[room][1]:
        conn2 = get_db()
        conn2.execute("UPDATE users SET points = points + 25 WHERE id = ?", (session['user_id'],))
        conn2.commit()
        conn2.close()
        emit('incoming_msg', {'nickname': '🤖 بوت شابك', 'gender': 'male', 'role': 'owner', 'points': 999999, 'content': f"🎉 كفو يا {session['nickname']}! إجابة صحيحة وحصلت على +25 نقطة!", 'timestamp': now}, room=str(room))
        ask_bot(room)


@socketio.on('owner_broadcast')
def handle_broadcast(data):
    if session.get('role') == 'owner' and data.get('text', '').strip():
        for r in range(1, 16):
            emit('incoming_msg', {'nickname': 'إذاعة المالك (مغلق س)', 'gender': 'male', 'role': 'owner', 'points': 999999, 'content': data.get('text').strip(), 'timestamp': datetime.now().strftime("%H:%M")}, room=str(r))

init_db()
@app.errorhandler(500)
def err500(e):
    import traceback
    return "<pre>" + traceback.format_exc() + "</pre>", 500

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
