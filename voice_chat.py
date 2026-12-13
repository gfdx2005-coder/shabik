import os, time, base64, sqlite3
from flask import Blueprint, request, session, jsonify

voice_bp = Blueprint('voice', __name__)
DB = 'shabik_v2.db'
os.makedirs('static/voice', exist_ok=True)

# تخزين المقاعد الصوتية (5 مقاعد لكل روم) وأحدث بث صوتي حي
stage_mics = {}
live_audio_feed = {}

@voice_bp.route('/voice/stage/<int:rid>', methods=['POST'])
def manage_stage(rid):
    if 'user_id' not in session: return jsonify({'ok': False})
    uid = session['user_id']; act = (request.json or {}).get('act')
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone(); c.close()
    mics = stage_mics.setdefault(rid, {})
    if act == 'toggle_mic':
        if uid in mics:
            mics[uid]['muted'] = not mics[uid]['muted']
        else:
            if len(mics) < 5:
                mics[uid] = {'id': uid, 'nickname': u['nickname'], 'role': u['role'], 'muted': False}
    elif act == 'leave_mic':
        mics.pop(uid, None)
    return jsonify({'mics': list(mics.values())})

@voice_bp.route('/voice/stream/<int:rid>', methods=['POST'])
def stream_audio(rid):
    if 'user_id' not in session: return jsonify({'ok': False})
    uid = session['user_id']; b64 = (request.json or {}).get('audio', '')
    if b64 and uid in stage_mics.get(rid, {}) and not stage_mics[rid][uid]['muted']:
        live_audio_feed[rid] = {'ts': time.time(), 'uid': uid, 'audio': b64}
    return jsonify({'ok': True})

@voice_bp.route('/voice/upload/<int:rid>', methods=['POST'])
def upload_voice_note(rid):
    if 'user_id' not in session: return jsonify({'ok': False})
    uid = session['user_id']; data = request.json or {}
    b64 = data.get('audio', ''); dur = data.get('dur', '00:05')
    if ',' in b64: b64 = b64.split(',')[1]
    fname = f"vn_{rid}_{uid}_{int(time.time())}.webm"
    with open(f"static/voice/{fname}", "wb") as f:
        f.write(base64.b64decode(b64))
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    now = time.strftime("%H:%M")
    c.execute("INSERT INTO messages (room_id,sender_id,nickname,gender,role,content,created_at) VALUES (?,?,?,?,?,?,?)",
              (rid, uid, u['nickname'], u['gender'], u['role'], f"[صوت|{dur}|/static/voice/{fname}]", now))
    c.commit(); c.close()
    return jsonify({'ok': True})
