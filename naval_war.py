import sqlite3, json, random, time
from flask import Blueprint, request, session, jsonify

naval_bp = Blueprint('naval', __name__)
DB = 'shabik_v2.db'

FLEET = {
    1: {"name": "زورق دورية", "cost": 0, "atk": 15, "hp": 100, "yield": 80},
    2: {"name": "فرقاطة شبحية", "cost": 2500, "atk": 45, "hp": 300, "yield": 320},
    3: {"name": "مدمرة صواريخ", "cost": 15000, "atk": 120, "hp": 850, "yield": 1400},
    4: {"name": "غواصة نووية", "cost": 80000, "atk": 320, "hp": 2200, "yield": 6500},
    5: {"name": "حاملة طائرات", "cost": 400000, "atk": 850, "hp": 6000, "yield": 28000},
    6: {"name": "الأسطول الإمبراطوري", "cost": 2000000, "atk": 2500, "hp": 18000, "yield": 120000}
}

def init_naval():
    c = sqlite3.connect(DB)
    c.executescript('''
        CREATE TABLE IF NOT EXISTS naval_players (user_id INTEGER PRIMARY KEY, tier INTEGER DEFAULT 1, hp INTEGER DEFAULT 100, shield INTEGER DEFAULT 100, wins INTEGER DEFAULT 0, whales INTEGER DEFAULT 0, mission_end INTEGER DEFAULT 0, mission_type TEXT DEFAULT '');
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
    p = c.execute("SELECT * FROM naval_players WHERE user_id=?", (uid,)).fetchone()
    if not p:
        c.execute("INSERT INTO naval_players (user_id) VALUES (?)", (uid,))
        p = c.execute("SELECT * FROM naval_players WHERE user_id=?", (uid,)).fetchone()
    tier, hp, shield, wins, whales = p['tier'], p['hp'], p['shield'], p['wins'], p['whales']
    m_end, m_type = p['mission_end'], p['mission_type']
    now = int(time.time()); msg = ""

    if m_end > 0 and now >= m_end:
        reward = FLEET[tier]['yield'] * (3 if m_type == 'deep' else 1)
        if m_type == 'deep' and tier >= 4 and random.random() < 0.35:
            whales += 1; reward += 25000; msg = f"🐋 إنجاز أسطوري! اصطاد أسطولك الحوت الصيني وغنم {reward} ذهب!"
        else:
            msg = f"⚓ عاد الأسطول من المهمة محمّلاً بغنائم قيمتها {reward} ذهب!"
        c.execute("UPDATE users SET gold=gold+? WHERE id=?", (reward, uid))
        m_end = 0; m_type = ''

    if act == 'mission' and m_end == 0:
        m_type = data.get('kind', 'patrol')
        m_end = now + (25 if m_type == 'deep' else 12)
        msg = "📡 انطلق الأسطول إلى أعماق المحيط... راقب الرادار!"
    elif act == 'upgrade':
        nxt = tier + 1
        if nxt in FLEET and u['gold'] >= FLEET[nxt]['cost']:
            c.execute("UPDATE users SET gold=gold-? WHERE id=?", (FLEET[nxt]['cost'], uid))
            tier = nxt; hp = FLEET[tier]['hp']; shield = 100
            msg = f"⬆️ تمت ترقية الأسطول إلى: {FLEET[tier]['name']}!"
        else: msg = "الذهب غير كافٍ للترقية!"
    elif act == 'repair':
        if u['gold'] >= 400:
            c.execute("UPDATE users SET gold=gold-400 WHERE id=?", (uid,))
            hp = FLEET[tier]['hp']; shield = 100; msg = "🛡️ تم إصلاح الهيكل وشحن الدروع 100%!"
        else: msg = "تحتاج 400 ذهب للإصلاح!"
    elif act == 'strike':
        tid = int(data.get('target_id', 0))
        tu = c.execute("SELECT * FROM users WHERE id=?", (tid,)).fetchone()
        tp = c.execute("SELECT * FROM naval_players WHERE user_id=?", (tid,)).fetchone()
        if tu and tid != uid:
            dmg = FLEET[tier]['atk'] + random.randint(10, 50)
            t_sh = tp['shield'] if tp else 100
            t_hp = tp['hp'] if tp else 100
            if t_sh > 0: t_sh = max(0, t_sh - 40)
            else: t_hp = max(0, t_hp - dmg)
            loot = min(tu['gold'] // 5, FLEET[tier]['yield'] * 2)
            c.execute("UPDATE users SET gold=gold+? WHERE id=?", (loot, uid))
            if loot > 0: c.execute("UPDATE users SET gold=gold-? WHERE id=?", (loot, tid))
            if t_hp == 0:
                wins += 1; t_hp = 100
                c.execute("INSERT INTO naval_logs (text, created_at) VALUES (?,?)", (f"🔥 القائد {u['nickname']} دمّر أسطول {tu['nickname']} وغنم {loot} ذهب!", time.strftime("%H:%M")))
                msg = f"💥 تدمير كامل لأسطول {tu['nickname']}! غنمت {loot} ذهب!"
            else:
                msg = f"🚀 ضربة صاروخية ناجحة على {tu['nickname']} (-{dmg} ضرر) وغنمت {loot} ذهب!"
            c.execute("INSERT OR REPLACE INTO naval_players (user_id,tier,hp,shield,wins,whales,mission_end,mission_type) VALUES (?,?,?,?,?,?,?,?)",
                      (tid, tp['tier'] if tp else 1, t_hp, t_sh, tp['wins'] if tp else 0, tp['whales'] if tp else 0, tp['mission_end'] if tp else 0, tp['mission_type'] if tp else ''))

    c.execute("UPDATE naval_players SET tier=?, hp=?, shield=?, wins=?, whales=?, mission_end=?, mission_type=? WHERE user_id=?", (tier, hp, shield, wins, whales, m_end, m_type, uid))
    u = c.execute("SELECT gold FROM users WHERE id=?", (uid,)).fetchone()
    leaders = [dict(r) for r in c.execute("SELECT u.id, u.nickname, u.gold, IFNULL(n.tier,1) as tier, IFNULL(n.wins,0) as wins, IFNULL(n.whales,0) as whales, IFNULL(n.shield,100) as shield FROM users u LEFT JOIN naval_players n ON u.id=n.user_id ORDER BY n.wins DESC, u.gold DESC LIMIT 10").fetchall()]
    logs = [r['text'] for r in c.execute("SELECT text FROM naval_logs ORDER BY id DESC LIMIT 5").fetchall()]
    c.commit(); c.close()
    return jsonify({'gold': u['gold'], 'tier': tier, 'fleet': FLEET, 'hp': hp, 'max_hp': FLEET[tier]['hp'], 'shield': shield, 'wins': wins, 'whales': whales, 'rem': max(0, m_end - now), 'leaders': leaders, 'logs': logs, 'msg': msg})
