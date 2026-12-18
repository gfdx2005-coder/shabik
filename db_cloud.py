import os, sqlite3, re

class _PgCursorWrap:
    def __init__(self, cur):
        self._cur = cur
        self.lastrowid = None
    def execute(self, sql, params=()):
        s = sql.strip()
        up = s.upper()
        if "SQLITE_MASTER" in up:
            s = "SELECT table_name AS name FROM information_schema.tables WHERE table_schema='public'"
            params = ()
        elif up.startswith("PRAGMA TABLE_INFO"):
            m = re.search(r"TABLE_INFO\s*\(\s*([A-Za-z0-9_]+)\s*\)", s, re.I)
            tname = m.group(1).lower() if m else ""
            s = "SELECT ordinal_position-1 AS cid, column_name AS name, data_type AS type, 0 AS notnull, column_default AS dflt_value, 0 AS pk FROM information_schema.columns WHERE table_name=%s"
            params = (tname,)
        else:
            s = re.sub(r"INTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT", "SERIAL PRIMARY KEY", s, flags=re.I)
            s = re.sub(r"INSERT\s+OR\s+IGNORE\s+INTO", "INSERT INTO", s, flags=re.I)
            s = re.sub(r"INSERT\s+OR\s+REPLACE\s+INTO", "INSERT INTO", s, flags=re.I)
            s = s.replace("?", "%s")
            if "INSERT OR IGNORE" in sql.upper() and "ON CONFLICT" not in up:
                s += " ON CONFLICT DO NOTHING"
        self._cur.execute(s, params or ())
        return self
    def fetchone(self):
        return self._cur.fetchone()
    def fetchall(self):
        return self._cur.fetchall()

class _PgConnWrap:
    def __init__(self, conn):
        self._conn = conn
        self.row_factory = None
    def cursor(self):
        import psycopg2.extras
        return _PgCursorWrap(self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor))
    def execute(self, sql, params=()):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur
    def commit(self):
        self._conn.commit()
    def close(self):
        self._conn.close()

_orig_connect = sqlite3.connect

def smart_connect(db_path, *args, **kwargs):
    url = os.environ.get("DATABASE_URL", "").strip()
    if url.startswith("postgres"):
        import psycopg2
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://"):]
        return _PgConnWrap(psycopg2.connect(url))
    return _orig_connect(db_path, *args, **kwargs)

sqlite3.connect = smart_connect
