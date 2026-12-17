lines = open("templates/dashboard.html", encoding="utf-8").readlines()
for i, l in enumerate(lines):
    if "m.created_at" in l and "background:#1c1d22" in l:
        p1 = l.find('<div style="width:36px')
        p2 = l.find('<div style="background:#1c1d22')
        assert p1 != -1 and p2 != -1
        av = '<div onclick="openShUserCard(\'${m.nickname}\')" style="width:38px;height:38px;border-radius:50%;border:1.5px solid #ffd700;background:#1b1b29;color:#ffd700;display:flex;align-items:center;justify-content:center;font-weight:bold;flex-shrink:0;overflow:hidden;cursor:pointer;">${(m.avatar&&!m.avatar.includes("default"))?`<img src="${m.avatar}" style="width:100%;height:100%;object-fit:cover;">`:`ش`}</div>'
        lines[i] = l[:p1] + av + l[p2:]
        print("FIXED_LINE_NUM:", i + 1)
open("templates/dashboard.html", "w", encoding="utf-8").writelines(lines)
