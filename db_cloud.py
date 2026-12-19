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

class _PgConnWrap:
    def __init__(self, conn):
        self._conn = conn
        self.row_factory = None
    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()
        self._conn.close()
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
        self._conn.close()

_seq_done = False
def _ensure_pg_sequences(conn):
    global _seq_done
    if _seq_done: return
    _seq_done = True
    try:
        cur = conn.cursor()
        cur.execute("SELECT table_name FROM information_schema.columns WHERE table_schema='public' AND column_name='id' AND column_default IS NULL")
        for (tbl,) in cur.fetchall():
            seq = f"{tbl}_id_seq"
            cur.execute(f"CREATE SEQUENCE IF NOT EXISTS {seq}")
            cur.execute(f"SELECT setval('{seq}', COALESCE((SELECT MAX(id) FROM {tbl}), 0) + 1, false)")
            cur.execute(f"ALTER TABLE {tbl} ALTER COLUMN id SET DEFAULT nextval('{seq}')")
        conn.commit()
    except Exception:
        conn.rollback()

_orig_connect = sqlite3.connect

def smart_connect(db_path, *args, **kwargs):
    url = os.environ.get("DATABASE_URL", "").strip()
    if url.startswith("postgres"):
        import psycopg2
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        c = psycopg2.connect(url); _ensure_pg_sequences(c); return _PgConnWrap(c)
    return _orig_connect(db_path, *args, **kwargs)

sqlite3.connect = smart_connect
