import sqlite3, json, random, time
from flask import Blueprint, request, session, jsonify

hamour_bp = Blueprint('hamour', __name__)
DB = 'shabik_v2.db'

BOATS = {
    0: ("فارغ", 0), 1: ("قارب صيد", 0), 2: ("لنش سريع", 500), 3: ("مركب شراعي", 2000),
    4: ("سفينة صيد كبيرة", 8000), 5: ("كمين بحري", 25000), 6: ("حفارة أعماق", 70000),
    7: ("يخت ملكي", 180000), 8: ("مركز أبحاث", 450000), 9: ("معرض البحرية", 1200000),
    10: ("غواصة نجمة حمراء", 3500000)
}

FISH_BASE = {
    "سردين": 15, "بيرانا": 45, "ماكريل": 90, "سمك موسى": 180, "دولفين": 400,
    "فرس البحر": 850, "اخطبوط": 1800, "هامور ملكي": 4500, "الأطوم": 12000, "الحوت الصيني 🐋": 50000
}

def init_hamour():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute('''CREATE TABLE IF NOT EXISTS hamour_state (
        user_id INTEGER PRIMARY KEY, ships TEXT DEFAULT '[1,0,0]', fishing INTEGER DEFAULT 0,
        last_tick INTEGER DEFAULT 0, bag TEXT DEFAULT '{}', chinese_whales INTEGER DEFAULT 0)''')
    c.commit(); c.close()

init_hamour()
def get_caught_fish(ships):
    s = sorted(ships)
    if s == [8, 9, 10]: return "الحوت الصيني 🐋"
    if 10 in s and 4 in s: return "الأطوم"
    if 9 in s and 6 in s: return "هامور ملكي"
    if 8 in s and 6 in s: return "اخطبوط"
    if 8 in s and 2 in s: return "فرس البحر"
    if 9 in s and 5 in s: return "دولفين"
    if 6 in s and 4 in s: return "سمك موسى"
    if 6 in s and 3 in s: return "ماكريل"
    if 5 in s and 2 in s: return "بيرانا"
    return "سردين"

def get_market_prices():
    slot = int(time.time() // 60)
    random.seed(slot)
    prices = {k: round(v * random.uniform(0.7, 1.5), 1) for k, v in FISH_BASE.items()}
    random.seed()
    return prices

@hamour_bp.route('/hamour/api', methods=['POST'])
def hamour_api():
    if 'user_id' not in session: return jsonify({'error': 'login'})
    uid = session['user_id']; data = request.json or {}; act = data.get('act')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    st = c.execute("SELECT * FROM hamour_state WHERE user_id=?", (uid,)).fetchone()
    if not st:
        c.execute("INSERT INTO hamour_state (user_id, last_tick) VALUES (?,?)", (uid, int(time.time())))
        st = c.execute("SELECT * FROM hamour_state WHERE user_id=?", (uid,)).fetchone()
    ships = json.loads(st['ships']); bag = json.loads(st['bag']); fishing = st['fishing']; whales = st['chinese_whales']
    now = int(time.time()); msg = ""

    if fishing and now - st['last_tick'] >= 10 and sum(ships) > 0:
        ticks = min(30, (now - st['last_tick']) // 10)
        fish = get_caught_fish(ships)
        bag[fish] = bag.get(fish, 0) + ticks
        if fish == "الحوت الصيني 🐋": whales += ticks
        c.execute("UPDATE hamour_state SET last_tick=? WHERE user_id=?", (now, uid))

    if act == 'toggle_fish':
        fishing = 0 if fishing else 1
        c.execute("UPDATE hamour_state SET fishing=?, last_tick=? WHERE user_id=?", (fishing, now, uid))
        msg = "بدأ الأسطول الصيد في عرض البحر 🎣" if fishing else "توقف الصيد وعادت السفن للميناء ⚓"
    elif act == 'upgrade':
        idx = int(data.get('slot', 0))
        nxt = ships[idx] + 1
        if nxt in BOATS and u['gold'] >= BOATS[nxt][1]:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (BOATS[nxt][1], uid))
            ships[idx] = nxt; msg = f"تمت الترقية إلى {BOATS[nxt][0]}! ⬆️"
        else: msg = "الذهب غير كافٍ للترقية!"
    elif act == 'sell_boat':
        idx = int(data.get('slot', 0))
        if ships[idx] > 1 or (idx > 0 and ships[idx] > 0):
            val = int(BOATS[ships[idx]][1] * 0.6)
            c.execute("UPDATE users SET gold=gold+? WHERE id=?", (val, uid))
            ships[idx] = 1 if idx == 0 else 0; msg = f"تم بيع السفينة مقابل {val} ذهب 💰"
    elif act == 'sell_fish':
        prices = get_market_prices(); total = sum(int(cnt * prices.get(f, 10)) for f, cnt in bag.items())
        if total > 0:
            c.execute("UPDATE users SET gold=gold+? WHERE id=?", (total, uid))
            bag = {}; msg = f"تم بيع كامل الصيد في البورصة بـ {total} ذهب! 📈"
        else: msg = "المخزن فارغ من الأسماك!"
    elif act in ['missile', 'bomb']:
        cost = 500 if act == 'missile' else 200
        if u['gold'] >= cost:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (cost, uid))
            tid = int(data.get('target_id', 0))
            tst = c.execute("SELECT * FROM hamour_state WHERE user_id=?", (tid,)).fetchone()
            stolen_total = 0
            if tst:
                tbag = json.loads(tst['bag'])
                for f_name, cnt in list(tbag.items()):
                    take = max(1, cnt // 2) if cnt > 0 else 0
                    if take > 0:
                        bag[f_name] = bag.get(f_name, 0) + take
                        tbag[f_name] -= take
                        stolen_total += take
                c.execute("UPDATE hamour_state SET bag=? WHERE user_id=?", (json.dumps(tbag), tid))
            bonus = random.randint(800, 2500) if act == 'missile' else random.randint(300, 900)
            c.execute("UPDATE users SET gold=gold+? WHERE id=?", (bonus, uid))
            msg = f"🚀 إصابة مباشرة! غنمت {bonus} ذهب و {stolen_total} سمكة من الأسطول المعادي!"
        else:
            msg = "الذهب غير كافٍ لإطلاق الصواريخ!"
    elif act == 'steal':
        tid = int(data.get('target_id', 0))
        tst = c.execute("SELECT * FROM hamour_state WHERE user_id=?", (tid,)).fetchone()
        if tst:
            tbag = json.loads(tst['bag'])
            if sum(tbag.values()) > 0 and sum(ships) >= sum(json.loads(tst['ships'])):
                for f, cnt in tbag.items():
                    stolen = max(1, cnt // 2)
                    bag[f] = bag.get(f, 0) + stolen; tbag[f] -= stolen
                c.execute("UPDATE hamour_state SET bag=? WHERE user_id=?", (json.dumps(tbag), tid))
                msg = "🏴‍☠️ هجوم ناجح! سرقت نصف حمولة الأسماك من خصمك!"
            else: msg = "فشل الهجوم: أسطول الخصم أقوى أو مخزنه فارغ!"

    c.execute("UPDATE hamour_state SET ships=?, bag=?, chinese_whales=? WHERE user_id=?", (json.dumps(ships), json.dumps(bag), whales, uid))
    u = c.execute("SELECT gold FROM users WHERE id=?", (uid,)).fetchone()
    top = [dict(r) for r in c.execute("SELECT u.id, u.nickname, u.gold, IFNULL(h.chinese_whales,0) as whales, IFNULL(h.ships,'[1,0,0]') as ships FROM users u LEFT JOIN hamour_state h ON u.id=h.user_id ORDER BY u.gold DESC LIMIT 10").fetchall()]
    c.commit(); c.close()
    return jsonify({'gold': u['gold'], 'ships': ships, 'boats': BOATS, 'fishing': fishing, 'bag': bag, 'prices': get_market_prices(), 'target_fish': get_caught_fish(ships), 'top': top, 'msg': msg})
