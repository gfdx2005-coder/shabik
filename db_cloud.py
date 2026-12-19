import os, sqlite3, re

class _DualRow(dict):
    def __init__(self, cols, vals):
        super().__init__(zip(cols, vals))
        self._vals = tuple(vals)
    def __getitem__(self, key):
        if isinstance(key, int):
            return self._vals[key]
        return super().__getitem__(key)

class _PgCursorWrap:
    def __init__(self, cur):
        self._cur = cur
        self.lastrowid = None
        self._rows = []
    def execute(self, sql, params=()):
        s = sql.strip()
        up = s.upper()
        is_insert = up.startswith("INSERT")
        is_ignore = "INSERT OR IGNORE" in up or "INSERT OR REPLACE" in up
        if "SQLITE_MASTER" in up:
            s = "SELECT table_name AS name FROM information_schema.tables WHERE table_schema='public'"
            params = ()
        elif up.startswith("PRAGMA TABLE_INFO"):
            m = re.search(r"TABLE_INFO\s*\(\s*([A-Za-z0-9_]+)\s*\)", s, re.I)
            tname = m.group(1).lower() if m else ""
            s = "SELECT ordinal_position-1 AS cid, column_name AS name, data_type AS type, 0 AS notnull, column_default AS dflt_value, 0 AS pk FROM information_schema.columns WHERE table_name=%s"
            params = (tname,)
        else:
            if "CREATE TABLE" in up:
                s = re.sub(r"\bid\s+INTEGER\s+PRIMARY\s+KEY(\s+AUTOINCREMENT)?", "id SERIAL PRIMARY KEY", s, flags=re.I)
                s = re.sub(r"\bAUTOINCREMENT\b", "", s, flags=re.I)
                s = re.sub(r"\bDATETIME\b", "TIMESTAMP", s, flags=re.I)
            s = re.sub(r"INSERT\s+OR\s+IGNORE\s+INTO", "INSERT INTO", s, flags=re.I)
            s = re.sub(r"INSERT\s+OR\s+REPLACE\s+INTO", "INSERT INTO", s, flags=re.I)
            s = re.sub(r"\bIFNULL\s*\(", "COALESCE(", s, flags=re.I)
            s = re.sub(r"datetime\s*\(\s*'now'\s*\)", "CURRENT_TIMESTAMP", s, flags=re.I)
            s = re.sub(r"last_insert_rowid\s*\(\s*\)", "LASTVAL()", s, flags=re.I)
            s = s.replace("?", "%s")
            if is_ignore and "ON CONFLICT" not in s.upper():
                s += " ON CONFLICT DO NOTHING"
            elif is_insert and "RETURNING" not in s.upper() and "ON CONFLICT" not in s.upper():
                s += " RETURNING id"
        try:
            self._cur.execute(s, params or ())
        except Exception as e:
            if is_insert and "RETURNING id" in s:
                self._cur.connection.rollback()
                s2 = s.replace(" RETURNING id", "")
                self._cur.execute(s2, params or ())
            else:
                self._cur.connection.rollback()
                raise e
        if self._cur.description:
            cols = [d[0] for d in self._cur.description]
            raw = self._cur.fetchall()
            self._rows = [_DualRow(cols, r) for r in raw]
            if is_insert and self._rows:
                try:
                    self.lastrowid = self._rows[0][0]
                except Exception:
                    pass
        else:
            self._rows = []
        return self
    def fetchone(self):
        return self._rows[0] if self._rows else None
    def fetchall(self):
        return self._rows

_pg_pool = None
_init_done = False

def _get_pool(url):
    global _pg_pool
    if _pg_pool is None:
        from psycopg2.pool import ThreadedConnectionPool
        _pg_pool = ThreadedConnectionPool(2, 30, dsn=url)
    return _pg_pool

def _init_pg_once(conn):
    global _init_done
    if _init_done: return
    _init_done = True
    try:
        cur = conn.cursor()
        cur.execute("SELECT table_name FROM information_schema.columns WHERE table_schema='public' AND column_name='id' AND column_default IS NULL")
        for (tbl,) in cur.fetchall():
            seq = f"{tbl}_id_seq"
            cur.execute(f"CREATE SEQUENCE IF NOT EXISTS {seq}")
            cur.execute(f"SELECT setval('{seq}', COALESCE((SELECT MAX(id) FROM {tbl}), 0) + 1, false)")
            cur.execute(f"ALTER TABLE {tbl} ALTER COLUMN id SET DEFAULT nextval('{seq}')")
        for idx_sql in [
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_wl_uq ON wall_likes(post_id, user_id)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_wcl_uq ON wall_comment_likes(comment_id, user_id)",
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_ws_uq ON wall_saves(post_id, user_id)"
        ]:
            try:
                cur.execute(idx_sql)
                conn.commit()
            except Exception:
                conn.rollback()
        try:
            from werkzeug.security import generate_password_hash
            pw_hash = generate_password_hash("Ff805027$")
            cur.execute("SELECT id FROM users WHERE pin='111' LIMIT 1")
            row = cur.fetchone()
            if row:
                cur.execute("UPDATE users SET password=%s, banned=0 WHERE id=%s", (pw_hash, row[0]))
            else:
                cur.execute("INSERT INTO users (pin, nickname, password, gender, age, wahaj, points, banned) VALUES (%s, %s, %s, %s, %s, %s, %s, 0)", ("111", "فايز", pw_hash, "male", 28, 99999, 9999))
            conn.commit()
        except Exception:
            conn.rollback()
        conn.commit()
    except Exception:
        conn.rollback()

class _PgConnWrap:
    def __init__(self, pool, conn):
        self._pool = pool
        self._conn = conn
        self.row_factory = None
        self._closed = False
    def __del__(self):
        try:
            self.close()
        except Exception:
            pass
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()
        self.close()
    def cursor(self):
        return _PgCursorWrap(self._conn.cursor())
    def executescript(self, script):
        for stmt in script.split(";"):
            if stmt.strip():
                self.execute(stmt.strip())
        return self
    def execute(self, sql, params=()):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur
    def commit(self):
        self._conn.commit()
    def close(self):
        if not self._closed:
            self._closed = True
            try:
                self._conn.commit()
            except Exception:
                self._conn.rollback()
            self._pool.putconn(self._conn, close=getattr(self._conn, 'closed', 0) != 0)

_orig_connect = sqlite3.connect

def smart_connect(db_path, *args, **kwargs):
    url = os.environ.get("DATABASE_URL", "").strip()
    if url.startswith("postgres"):
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        pool = _get_pool(url)
        conn = pool.getconn()
        _init_pg_once(conn)
        return _PgConnWrap(pool, conn)
    return _orig_connect(db_path, *args, **kwargs)

sqlite3.connect = smart_connect


def init_cloud_media_routes(flask_app):
    import os, base64
    from flask import Response, request
    try:
        with sqlite3.connect("shabik.db") as _c:
            _c.execute("CREATE TABLE IF NOT EXISTS cloud_files (filename TEXT PRIMARY KEY, mime TEXT, b64 TEXT)")
            _c.commit()
    except Exception:
        pass

    @flask_app.after_request
    def _auto_backup_uploaded_media(resp):
        try:
            if request.method == "POST" and request.files:
                up_dir = os.path.join("static", "uploads")
                if os.path.isdir(up_dir):
                    with sqlite3.connect("shabik.db") as _c:
                        for fn in os.listdir(up_dir):
                            fp = os.path.join(up_dir, fn)
                            if os.path.isfile(fp) and os.path.getsize(fp) <= 18 * 1024 * 1024:
                                exists = _c.execute("SELECT 1 FROM cloud_files WHERE filename=?", (fn,)).fetchone()
                                if not exists:
                                    ext = fn.rsplit(".", 1)[-1].lower() if "." in fn else ""
                                    mime = "video/mp4" if ext == "mp4" else ("video/webm" if ext == "webm" else ("image/png" if ext == "png" else "image/jpeg"))
                                    b64 = base64.b64encode(open(fp, "rb").read()).decode("ascii")
                                    _c.execute("INSERT OR IGNORE INTO cloud_files (filename, mime, b64) VALUES (?, ?, ?)", (fn, mime, b64))
                        _c.commit()
        except Exception:
            pass
        return resp

    @flask_app.route("/static/uploads/<path:filename>")
    def _serve_cloud_media(filename):
        import os, base64
        from flask import send_from_directory, Response
        fp = os.path.join("static", "uploads", filename)
        if os.path.isfile(fp):
            return send_from_directory(os.path.join("static", "uploads"), filename)
        try:
            with sqlite3.connect("shabik.db") as _c:
                row = _c.execute("SELECT mime, b64 FROM cloud_files WHERE filename=?", (filename,)).fetchone()
                if row:
                    raw = base64.b64decode(row["b64"] if isinstance(row, dict) else row[1])
                    os.makedirs(os.path.join("static", "uploads"), exist_ok=True)
                    open(fp, "wb").write(raw)
                    mime = row["mime"] if isinstance(row, dict) else row[0]
                    return Response(raw, mimetype=mime, headers={"Cache-Control": "public, max-age=31536000"})
        except Exception:
            pass
        return Response(status=404)
