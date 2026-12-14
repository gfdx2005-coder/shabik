import time, datetime, sqlite3
from flask import Blueprint, request, session, jsonify

auction_bp = Blueprint('auction', __name__)
DB = 'shabik_v2.db'

LAUNCH_TS = int(datetime.datetime(2027, 1, 28, 15, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=3))).timestamp())
END_TS = LAUNCH_TS + (12 * 3600)

def init_auction():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute('''CREATE TABLE IF NOT EXISTS royal_auction (
        id INTEGER PRIMARY KEY, title TEXT, reward_val TEXT, current_bid INTEGER,
        high_bidder_id INTEGER DEFAULT 0, high_bidder_name TEXT DEFAULT 'لا يوجد مزايد بعد',
        launch_at INTEGER, ends_at INTEGER, champion_name TEXT DEFAULT '', status TEXT DEFAULT 'countdown')''')
    cols = [r[1] for r in c.execute("PRAGMA table_info(royal_auction)").fetchall()]
    if 'champion_name' not in cols:
        c.execute("DROP TABLE royal_auction")
        c.execute('''CREATE TABLE royal_auction (
            id INTEGER PRIMARY KEY, title TEXT, reward_val TEXT, current_bid INTEGER,
            high_bidder_id INTEGER DEFAULT 0, high_bidder_name TEXT DEFAULT 'لا يوجد مزايد بعد',
            launch_at INTEGER, ends_at INTEGER, champion_name TEXT DEFAULT '', status TEXT DEFAULT 'countdown')''')
    if not c.execute("SELECT id FROM royal_auction").fetchone():
        c.execute("INSERT INTO royal_auction (id, title, reward_val, current_bid, launch_at, ends_at, status) VALUES (1,?,?,?,?,?,?)",
                  ("الرقم الملكي النادر (PIN: 777)", "777", 5000, LAUNCH_TS, END_TS, "countdown"))
    c.commit(); c.close()

init_auction()

@auction_bp.route('/auction/api', methods=['POST'])
def auction_api():
    if 'user_id' not in session: return jsonify({'error': 'login'})
    uid = session['user_id']; data = request.json or {}; act = data.get('act')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    auc = c.execute("SELECT * FROM royal_auction WHERE id=1").fetchone()
    now = int(time.time()); msg = ""

    if auc['status'] == 'countdown' and now >= auc['launch_at']:
        c.execute("UPDATE royal_auction SET status='live' WHERE id=1")
    elif act == 'open_now' and u['role'] == 'owner':
        c.execute("UPDATE royal_auction SET status='live', ends_at=? WHERE id=1", (now + 12*3600,))
        msg = "🏛️ تم افتتاح مزاد ش الملكي المباشر الآن لمدة 12 ساعة!"
    elif act == 'bid' and auc['status'] == 'live':
        step = int(data.get('step', 500))
        new_bid = auc['current_bid'] + step
        if u['gold'] >= new_bid and uid != auc['high_bidder_id']:
            if auc['high_bidder_id'] > 0:
                c.execute("UPDATE users SET gold=gold+? WHERE id=?", (auc['current_bid'], auc['high_bidder_id']))
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (new_bid, uid))
            extra = 120 if (auc['ends_at'] - now) < 300 else 0
            c.execute("UPDATE royal_auction SET current_bid=?, high_bidder_id=?, high_bidder_name=?, ends_at=ends_at+? WHERE id=1",
                      (new_bid, uid, u['nickname'], extra))
            msg = f"🔨 رفعت السوم بنجاح إلى {new_bid} ذهب!"
        else: msg = "أنت المتصدر حالياً أو رصيدك لا يكفي!"

    auc = c.execute("SELECT * FROM royal_auction WHERE id=1").fetchone()
    if auc['status'] == 'live' and now >= auc['ends_at']:
        champ = auc['high_bidder_name'] if auc['high_bidder_id'] > 0 else ''
        if auc['high_bidder_id'] > 0:
            c.execute("UPDATE users SET pin=?, topic='🏛️👑 بطل مزاد ش الملكي' WHERE id=?", (auc['reward_val'], auc['high_bidder_id']))
            c.execute("INSERT INTO messages (room_id,sender_id,nickname,gender,role,content,created_at) VALUES (1,0,'🏛️ مزاد ش الملكي','male','bot',?,?)",
                      (f"[أكشن]: 👑 تُوّج القائد {champ} بطلاً لمزاد ش الملكي وحاز على (PIN: 777) مقابل {auc['current_bid']} ذهب!", time.strftime("%H:%M")))
        c.execute("UPDATE royal_auction SET status='ended', champion_name=? WHERE id=1", (champ,))
        auc = c.execute("SELECT * FROM royal_auction WHERE id=1").fetchone()

    u = c.execute("SELECT gold, role FROM users WHERE id=?", (uid,)).fetchone()
    c.commit(); c.close()
    return jsonify({'gold': u['gold'], 'is_owner': u['role']=='owner', 'title': auc['title'], 'bid': auc['current_bid'], 'bidder': auc['high_bidder_name'], 'status': auc['status'], 'launch_at': auc['launch_at'], 'ends_at': auc['ends_at'], 'champion': auc['champion_name'], 'msg': msg})
