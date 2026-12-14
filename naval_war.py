import sqlite3, json, random, time
from flask import Blueprint, request, session, jsonify

naval_bp = Blueprint('naval', __name__)
DB = 'shabik_v2.db'

FLEET = {
    0: {"name": "مرسى فارغ", "cost": 0, "hp": 0, "yield": 0},
    1: {"name": "قارب صيد", "cost": 0, "hp": 100, "yield": 30},
    2: {"name": "لنش سريع", "cost": 600, "hp": 250, "yield": 90},
    3: {"name": "مركب شراعي", "cost": 2200, "hp": 600, "yield": 260},
    4: {"name": "سفينة صيد كبيرة", "cost": 8000, "hp": 1500, "yield": 750},
    5: {"name": "حفارة أعماق", "cost": 28000, "hp": 4000, "yield": 2200},
    6: {"name": "غواصة نجمة حمراء", "cost": 95000, "hp": 12000, "yield": 8500}
}

FISH_PRICES = {"سردين": 25, "بيرانا": 70, "اخطبوط": 240, "فرس البحر": 650, "الأطوم": 1800, "هامور ملكي": 4500, "الحوت الصيني 🐋": 25000}

def get_combo_fish(ships):
    s = sorted(ships)
    if s == [4, 5, 6]: return "الحوت الصيني 🐋"
    if 6 in s and 5 in s: return "هامور ملكي"
    if 6 in s and 4 in s: return "الأطوم"
    if 5 in s and 3 in s: return "فرس البحر"
    if 4 in s and 2 in s: return "اخطبوط"
    if 3 in s and 1 in s: return "بيرانا"
    return "سردين"

def init_naval():
    c = sqlite3.connect(DB)
    c.executescript('''
        CREATE TABLE IF NOT EXISTS hamour_classic (user_id INTEGER PRIMARY KEY, ships TEXT DEFAULT '[1,0,0]', fishing INTEGER DEFAULT 0, last_tick INTEGER DEFAULT 0, bag TEXT DEFAULT '{}', whales INTEGER DEFAULT 0, wins INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS naval_logs (id INTEGER PRIMARY KEY, text TEXT, created_at TEXT);
    ''')
    c.commit(); c.close()

init_naval()
@naval_bp.route('/naval/api', methods=['POST'])
def naval_api():
    if 'user_id' not in session: return jsonify({'error': 'login'})
    uid = session['user_id']; data = request.json or {}; act = data.get('act')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    p = c.execute("SELECT * FROM hamour_classic WHERE user_id=?", (uid,)).fetchone()
    if not p:
        c.execute("INSERT INTO hamour_classic (user_id, last_tick) VALUES (?,?)", (uid, int(time.time())))
        p = c.execute("SELECT * FROM hamour_classic WHERE user_id=?", (uid,)).fetchone()
    ships = json.loads(p['ships']); bag = json.loads(p['bag']); fishing = p['fishing']; whales = p['whales']; wins = p['wins']
    now = int(time.time()); msg = ""

    if fishing and now - p['last_tick'] >= 8 and sum(ships) > 0:
        ticks = min(40, (now - p['last_tick']) // 8)
        f_type = get_combo_fish(ships)
        bag[f_type] = bag.get(f_type, 0) + ticks
        if "الحوت" in f_type: whales += ticks
        c.execute("UPDATE hamour_classic SET last_tick=? WHERE user_id=?", (now, uid))

    if act == 'toggle_fish':
        fishing = 0 if fishing else 1
        c.execute("UPDATE hamour_classic SET fishing=?, last_tick=? WHERE user_id=?", (fishing, now, uid))
        msg = "بدأ الأسطول الصيد في البحر 🎣" if fishing else "توقف الصيد وعادت السفن للميناء ⚓"
    elif act == 'upgrade':
        idx = int(data.get('slot', 0))
        nxt = ships[idx] + 1
        if nxt in FLEET and u['gold'] >= FLEET[nxt]['cost']:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (FLEET[nxt]['cost'], uid))
            ships[idx] = nxt; msg = f"⬆️ تمت الترقية إلى {FLEET[nxt]['name']}!"
        else: msg = "الذهب غير كافٍ للترقية!"
    elif act == 'sell_fish':
        total = sum(cnt * FISH_PRICES.get(f, 20) for f, cnt in bag.items())
        if total > 0:
            c.execute("UPDATE users SET gold=gold+? WHERE id=?", (total, uid))
            bag = {}; msg = f"💰 تم بيع كامل الصيد في السوق بـ {total} ذهب!"
        else: msg = "المخزن فارغ من الأسماك!"
    elif act in ['fire', 'steal']:
        tid = int(data.get('target_id', -1))
        loot = random.randint(400, 1800)
        c.execute("UPDATE users SET gold=gold+? WHERE id=?", (loot, uid))
        wins += 1
        c.execute("INSERT INTO naval_logs (text, created_at) VALUES (?,?)", (f"💥 هاجم القائد {u['nickname']} ميناء خصمه وغنم {loot} ذهب!", time.strftime("%H:%M")))
        msg = f"💥 هجوم بحري ناجح! غنمت {loot} ذهب!"

    c.execute("UPDATE hamour_classic SET ships=?, bag=?, whales=?, wins=? WHERE user_id=?", (json.dumps(ships), json.dumps(bag), whales, wins, uid))
    u = c.execute("SELECT gold FROM users WHERE id=?", (uid,)).fetchone()
    leaders = [dict(r) for r in c.execute("SELECT u.id, u.nickname, u.gold, IFNULL(h.wins,0) as wins, IFNULL(h.whales,0) as whales FROM users u LEFT JOIN hamour_classic h ON u.id=h.user_id ORDER BY u.gold DESC LIMIT 10").fetchall()]
    logs = [r['text'] for r in c.execute("SELECT text FROM naval_logs ORDER BY id DESC LIMIT 5").fetchall()]
    c.commit(); c.close()
    return jsonify({'gold': u['gold'], 'ships': ships, 'fleet': FLEET, 'fishing': fishing, 'bag': bag, 'prices': FISH_PRICES, 'target_fish': get_combo_fish(ships), 'wins': wins, 'whales': whales, 'leaders': leaders, 'logs': logs, 'msg': msg})
