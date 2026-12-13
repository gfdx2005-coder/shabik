import sqlite3, random, time
from flask import Blueprint, request, session, jsonify

naval_bp = Blueprint('naval', __name__)
DB = 'shabik_v2.db'

FLEET = {
    1: {"name": "زورق دورية مدرع", "cost": 0, "hp": 150, "yield": 120},
    2: {"name": "فرقاطة شبحية", "cost": 2500, "hp": 450, "yield": 450},
    3: {"name": "مدمرة صواريخ", "cost": 15000, "hp": 1200, "yield": 1800},
    4: {"name": "غواصة نووية", "cost": 80000, "hp": 3500, "yield": 7500},
    5: {"name": "حاملة طائرات", "cost": 400000, "hp": 9000, "yield": 32000},
    6: {"name": "الأسطول الإمبراطوري", "cost": 2000000, "hp": 25000, "yield": 140000}
}

WEAPONS = {
    "harpoon": {"name": "هاربون التكتيكي", "cost": 300, "dmg": 80, "sh_dmg": 30, "loot": 600},
    "inferno": {"name": "الجحيم الحارق", "cost": 900, "dmg": 220, "sh_dmg": 50, "loot": 1800},
    "emp": {"name": "النبضة الكهرومغناطيسية", "cost": 1800, "dmg": 100, "sh_dmg": 100, "loot": 3200},
    "hypersonic": {"name": "الإعصار الفرط صوتي", "cost": 4500, "dmg": 650, "sh_dmg": 80, "loot": 8500},
    "nuclear": {"name": "القنبلة الذرية المشتعلة", "cost": 15000, "dmg": 3000, "sh_dmg": 100, "loot": 30000}
}

BOTS = [
    {"id": -1, "nickname": "🏴‍☠️ بارجة القرصان الأسود", "gold": 45000, "shield": 100, "wins": 12},
    {"id": -2, "nickname": "☠️ مدمرة الشبح المدرعة", "gold": 120000, "shield": 100, "wins": 28},
    {"id": -3, "nickname": "👑 أسطول الكنز الملكي", "gold": 500000, "shield": 100, "wins": 65}
]

def init_naval():
    c = sqlite3.connect(DB)
    c.executescript('''
        CREATE TABLE IF NOT EXISTS naval_players (user_id INTEGER PRIMARY KEY, tier INTEGER DEFAULT 1, hp INTEGER DEFAULT 150, shield INTEGER DEFAULT 100, wins INTEGER DEFAULT 0, whales INTEGER DEFAULT 0, sector TEXT DEFAULT 'الميناء الملكي', mission_end INTEGER DEFAULT 0, mission_type TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS naval_logs (id INTEGER PRIMARY KEY, text TEXT, created_at TEXT);
    ''')
    c.commit(); c.close()

init_naval()
@naval_bp.route('/naval/api', methods=['POST'])
def naval_api():
    if 'user_id' not in session: return jsonify({'error': 'login'})
    uid = session['user_id']; data = request.json or {}; act = data.get('act')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    cols = [r[1] for r in c.execute("PRAGMA table_info(naval_players)").fetchall()]
    if 'sector' not in cols: c.execute("ALTER TABLE naval_players ADD COLUMN sector TEXT DEFAULT 'الميناء الملكي'")
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    p = c.execute("SELECT * FROM naval_players WHERE user_id=?", (uid,)).fetchone()
    if not p:
        c.execute("INSERT INTO naval_players (user_id) VALUES (?)", (uid,))
        p = c.execute("SELECT * FROM naval_players WHERE user_id=?", (uid,)).fetchone()
    tier, hp, shield, wins, whales = p['tier'], p['hp'], p['shield'], p['wins'], p['whales']
    sector, m_end, m_type = p['sector'] or 'الميناء الملكي', p['mission_end'], p['mission_type']
    now = int(time.time()); msg = ""

    if m_end > 0 and now >= m_end:
        mult = 4 if sector == 'خندق الأعماق' else (2 if sector == 'الخليج التجاري' else 1)
        reward = FLEET[tier]['yield'] * mult
        if sector == 'خندق الأعماق' and tier >= 3 and random.random() < 0.4:
            whales += 1; reward += 35000; msg = f"🐋 إنجاز أسطوري في خندق الأعماق! اصطدت الحوت الصيني وغنمت {reward} ذهب!"
        else:
            msg = f"⚓ عاد الأسطول من {sector} محمّلاً بغنائم قيمتها {reward} ذهب!"
        c.execute("UPDATE users SET gold=gold+? WHERE id=?", (reward, uid))
        m_end = 0; m_type = ''

    if act == 'move':
        sector = data.get('sector', 'الميناء الملكي')
        msg = f"🧭 أبحر الأسطول إلى قطاع: {sector}"
    elif act == 'mission' and m_end == 0:
        m_end = now + (20 if sector == 'خندق الأعماق' else 12)
        msg = f"📡 بدأ المسح البحري والصيد في {sector}..."
    elif act == 'upgrade':
        nxt = tier + 1
        if nxt in FLEET and u['gold'] >= FLEET[nxt]['cost']:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (FLEET[nxt]['cost'], uid))
            tier = nxt; hp = FLEET[tier]['hp']; shield = 100; msg = f"⬆️ تمت ترقية الأسطول إلى {FLEET[tier]['name']}!"
        else: msg = "الذهب غير كافٍ للترقية!"
    elif act == 'repair':
        if u['gold'] >= 400:
            c.execute("UPDATE users SET gold=gold-400 WHERE id=?", (uid,))
            hp = FLEET[tier]['hp']; shield = 100; msg = "🛡️ تم إصلاح الهيكل وشحن الدروع 100%!"
        else: msg = "تحتاج 400 ذهب للإصلاح!"
    elif act == 'fire':
        w_key = data.get('weapon', 'harpoon'); tid = int(data.get('target_id', -1))
        wp = WEAPONS.get(w_key, WEAPONS['harpoon'])
        if u['gold'] >= wp['cost']:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (wp['cost'], uid))
            bot = next((b for b in BOTS if b['id'] == tid), None)
            t_name = bot['nickname'] if bot else "الأسطول المعادي"
            if not bot:
                tu = c.execute("SELECT * FROM users WHERE id=?", (tid,)).fetchone()
                if tu: t_name = tu['nickname']
            loot = wp['loot'] + random.randint(100, 900)
            c.execute("UPDATE users SET gold=gold+? WHERE id=?", (loot, uid))
            if w_key == 'nuclear':
                wins += 1
                c.execute("INSERT INTO naval_logs (text, created_at) VALUES (?,?)", (f"☢️ إنذار نووي: القائد {u['nickname']} فجّر قنبلة ذرية مشتعلة على {t_name} وغنم {loot} ذهب!", time.strftime("%H:%M")))
                msg = f"☢️ انفجار ذري مدمر على {t_name}! غنمت {loot} ذهب!"
            else:
                if random.random() < 0.45: wins += 1
                msg = f"🚀 أصاب صاروخ {wp['name']} هدفه ({t_name}) وغنمت {loot} ذهب!"
        else: msg = f"الذهب غير كافٍ لإطلاق {wp['name']}!"

    c.execute("UPDATE naval_players SET tier=?, hp=?, shield=?, wins=?, whales=?, sector=?, mission_end=?, mission_type=? WHERE user_id=?", (tier, hp, shield, wins, whales, sector, m_end, m_type, uid))
    u = c.execute("SELECT gold FROM users WHERE id=?", (uid,)).fetchone()
    real_users = [dict(r) for r in c.execute("SELECT u.id, u.nickname, u.gold, IFNULL(n.tier,1) as tier, IFNULL(n.wins,0) as wins, IFNULL(n.whales,0) as whales, IFNULL(n.shield,100) as shield FROM users u LEFT JOIN naval_players n ON u.id=n.user_id ORDER BY n.wins DESC, u.gold DESC LIMIT 10").fetchall()]
    logs = [r['text'] for r in c.execute("SELECT text FROM naval_logs ORDER BY id DESC LIMIT 5").fetchall()]
    c.commit(); c.close()
    return jsonify({'gold': u['gold'], 'tier': tier, 'fleet': FLEET, 'weapons': WEAPONS, 'hp': hp, 'max_hp': FLEET[tier]['hp'], 'shield': shield, 'wins': wins, 'whales': whales, 'sector': sector, 'rem': max(0, m_end - now), 'targets': BOTS + [x for x in real_users if x['id'] != uid], 'leaders': real_users, 'logs': logs, 'msg': msg})
