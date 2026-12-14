import random, time, sqlite3
from flask import Blueprint, request, session, jsonify

apps_bp = Blueprint('apps', __name__)
DB = 'shabik_v2.db'

QUIZ = [
    ("ما هي عاصمة الأردن؟", "عمان"), ("كم عدد أركان الإسلام؟", "5"),
    ("ما هو أسرع حيوان بري؟", "الفهد"), ("كم عدد سور القرآن الكريم؟", "114"),
    ("ما هو أكبر كوكب في المجموعة الشمسية؟", "المشتري"), ("ما هو أطول نهر في العالم؟", "النيل")
]

@apps_bp.route('/apps/api', methods=['POST'])
def apps_api():
    if 'user_id' not in session: return jsonify({'error': 'login'})
    uid = session['user_id']; data = request.json or {}; act = data.get('act')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    msg = ""; win = False

    if act == 'box':
        bet = int(data.get('bet', 200))
        if u['gold'] >= bet and bet > 0:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (bet, uid))
            outcome = random.choice(['win3', 'win2', 'bomb'])
            if outcome == 'win3':
                prize = bet * 3; c.execute("UPDATE users SET gold=gold+? WHERE id=?", (prize, uid))
                msg = f"🎉 مبروك! وجدت الكنز الأسطوري وربحت {prize} ذهب!"; win = True
            elif outcome == 'win2':
                prize = bet * 2; c.execute("UPDATE users SET gold=gold+? WHERE id=?", (prize, uid))
                msg = f"✨ رائع! ضاعفت رهانك وربحت {prize} ذهب!"; win = True
            else:
                msg = f"💣 للأسف! انفجر الصندوق وخسرت {bet} ذهب."
        else: msg = "الذهب غير كافٍ للرهان!"

    elif act == 'dice':
        bet = int(data.get('bet', 300))
        if u['gold'] >= bet and bet > 0:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (bet, uid))
            d1, d2 = random.randint(1, 6), random.randint(1, 6)
            if d1 > d2:
                prize = bet * 2; c.execute("UPDATE users SET gold=gold+? WHERE id=?", (prize, uid))
                msg = f"🎲 رقمك ({d1}) أعلى من الخصم ({d2})! ربحت {prize} ذهب!"; win = True
            else:
                msg = f"🎲 رقمك ({d1}) ضد ({d2}) — حظاً أوفر في المرة القادمة!"
        else: msg = "الذهب غير كافٍ للرهان!"

    elif act == 'buy_vip':
        item = data.get('item', ''); cost = int(data.get('cost', 1000))
        if u['gold'] >= cost:
            c.execute("UPDATE users SET gold=gold-?, topic=? WHERE id=?", (cost, f"👑 {item}", uid))
            msg = f"👑 تم تفعيل لقب ({item}) على حسابك بنجاح!"; win = True
        else: msg = "الذهب غير كافٍ لشراء هذا اللقب!"

    elif act == 'bot_quiz':
        rid = int(data.get('room_id', 1))
        q, a = random.choice(QUIZ)
        now = time.strftime("%H:%M")
        c.execute("INSERT INTO messages (room_id,sender_id,nickname,gender,role,content,created_at) VALUES (?,?,?,?,?,?,?)",
                  (rid, 0, "🤖 بوت المسابقات", "male", "bot", f"[أكشن]: 🧠 سؤال السرعة: {q} (الجائزة 500 ذهب!)", now))
        msg = "🤖 تم إرسال سؤال المسابقة إلى غرفة الشات!"

    u = c.execute("SELECT gold, topic FROM users WHERE id=?", (uid,)).fetchone()
    c.commit(); c.close()
    return jsonify({'gold': u['gold'], 'topic': u['topic'], 'msg': msg, 'win': win})
