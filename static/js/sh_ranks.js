const SH_TIERS = [
    {lv:1, name:"بداية المسيرة", min:0, c1:"#cbd5e1", c2:"#64748b", glow:"rgba(203,213,225,0.3)"},
    {lv:2, name:"رتبة الفارس", min:1000, c1:"#d97706", c2:"#78350f", glow:"rgba(217,119,6,0.4)"},
    {lv:3, name:"رتبة النشاط", min:5000, c1:"#f8fafc", c2:"#94a3b8", glow:"rgba(56,189,248,0.45)"},
    {lv:4, name:"رتبة الوفاء", min:15000, c1:"#fcd34d", c2:"#b45309", glow:"rgba(252,211,77,0.5)"},
    {lv:5, name:"رتبة التميز", min:40000, c1:"#fda4af", c2:"#be123c", glow:"rgba(244,63,94,0.55)"},
    {lv:6, name:"رتبة النخبة", min:100000, c1:"#fde047", c2:"#ca8a04", glow:"rgba(250,204,21,0.6)"},
    {lv:7, name:"رتبة الشرف", min:220000, c1:"#e2e8f0", c2:"#eab308", glow:"rgba(234,179,8,0.65)"},
    {lv:8, name:"رتبة المجد", min:450000, c1:"#38bdf8", c2:"#f59e0b", glow:"rgba(56,189,248,0.75)"},
    {lv:9, name:"رتبة السيادة", min:750000, c1:"#ffd700", c2:"#b45309", glow:"rgba(255,215,0,0.85)"},
    {lv:10, name:"قمة ش", min:1000000, c1:"#ffd700", c2:"#0284c7", glow:"rgba(255,215,0,1)"}
];

function getShTier(pts) {
    let cur = SH_TIERS[0];
    for(let t of SH_TIERS) { if(pts >= t.min) cur = t; }
    return cur;
}

function renderShRank(pts, targetId='shRankOrbitBox', barId='shXpBarBox') {
    const box = document.getElementById(targetId);
    if(!box) return;
    const cur = getShTier(pts);
    const prevCount = cur.lv === 10 ? 10 : (cur.lv - 1);
    let orbitHtml = '';
    for(let i = 0; i < prevCount; i++) {
        const ang = (360 / prevCount) * i, t = SH_TIERS[i];
        orbitHtml += `<div style="position:absolute;top:50%;left:50%;width:22px;height:22px;margin:-11px;transform:rotate(${ang}deg) translate(46px) rotate(-${ang}deg);">
            <div class="sh-sat" style="width:22px;height:22px;border-radius:50%;background:radial-gradient(circle,${t.c1},${t.c2});border:1.5px solid #ffd700;color:#090d16;font-size:11px;font-weight:bold;display:flex;align-items:center;justify-content:center;box-shadow:0 0 8px ${t.glow};">ش</div>
        </div>`;
    }
    const wings = cur.lv >= 8 ? `<div style="position:absolute;inset:-6px;border-radius:50%;border:2px dashed #ffd700;opacity:0.65;animation:shSpin 18s linear infinite;"></div>` : '';
    const gems = cur.lv >= 8 ? `<div style="font-size:8px;letter-spacing:2px;color:#38bdf8;margin-bottom:-4px;">${cur.lv>=10?'💎💎💎':(cur.lv>=5?'💎💎':(cur.lv>=2?'💎':''))}</div>` : '';
    box.innerHTML = `<div style="position:relative;width:114px;height:114px;display:flex;align-items:center;justify-content:center;margin:0 auto;">
        ${wings}<div class="sh-orbit-ring" style="position:absolute;inset:0;">${orbitHtml}</div>
        <div style="position:relative;width:64px;height:64px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#271f14,#090807);border:2px solid ${cur.c1};box-shadow:0 0 20px ${cur.glow};display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:2;">
            ${gems}<span style="font-size:26px;font-weight:900;background:linear-gradient(180deg,#fff,${cur.c1},${cur.c2});-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.1;">ش</span>
        </div>
        <div style="position:absolute;bottom:2px;background:linear-gradient(90deg,#1a140b,#3b2b12,#1a140b);border:1px solid #ffd700;color:#ffd700;font-size:9px;font-weight:bold;padding:1px 10px;border-radius:10px;z-index:3;white-space:nowrap;">المستوى ${cur.lv} • ${cur.name}</div>
    </div>`;

    const bar = document.getElementById(barId);
    if(!bar) return;
    if(cur.lv === 10) {
        bar.innerHTML = `<div style="background:linear-gradient(90deg,#1c160b,#2b200d);border:1px solid #ffd700;border-radius:12px;padding:8px;margin-top:8px;text-align:center;">
            <div style="font-size:11px;color:#ffd700;font-weight:bold;">✦ بلغت القمة الإمبراطورية لـ ش (${pts.toLocaleString()} وَهَج ش ✦) ✦ <span style="display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;border:1.5px solid #ffd700;overflow:hidden;vertical-align:middle;margin-right:7px;background:#161029;${cur.lv>=5?'box-shadow:0 0 10px rgba(255,215,0,0.85);animation:spinSlow 12s linear infinite;':(cur.lv>=2?'box-shadow:0 0 8px rgba(220,230,255,0.75);':'')}"><img class="sh-coin-img" src="${window.SH_COIN_URL||'/static/wahaj_coin.png'}" onerror="this.style.display='none';this.parentNode.innerText='🪙'" style="width:100%;height:100%;object-fit:cover;"></span></div>
            <div style="height:6px;background:#ffd700;border-radius:6px;margin-top:5px;box-shadow:0 0 10px #ffd700;"></div>
        </div>`;
    } else {
        const nxt = SH_TIERS[cur.lv];
        const pct = Math.min(100, Math.max(3, Math.round(((pts - cur.min) / (nxt.min - cur.min)) * 100)));
        const rem = Math.max(0, nxt.min - pts);
        bar.innerHTML = `<div style="background:#100e17;border:1px solid #3f3856;border-radius:12px;padding:8px 10px;margin-top:8px;text-align:right;">
            <div style="display:flex;justify-content:space-between;font-size:10px;margin-bottom:4px;">
                <span style="color:#ffd700;font-weight:bold;">🎯 الهدف القادم: المستوى ${nxt.lv} (${nxt.name})</span>
                <span style="color:#00f5d4;">${pct}%</span>
            </div>
            <div style="height:7px;background:#1e1b29;border-radius:6px;overflow:hidden;"><div style="width:${pct}%;height:100%;background:linear-gradient(90deg,#d4af37,#ffd700);border-radius:6px;"></div></div>
            <div style="font-size:10px;color:#a8a29e;margin-top:4px;text-align:center;">رصيدك: <strong style="color:#fff;">${pts.toLocaleString()}</strong> / ${nxt.min.toLocaleString()} — متبقي <strong style="color:#fbbf24;">${rem.toLocaleString()}</strong> وَهَج ش ✦</div>
        </div>`;
    }
}

function getShMiniOrbit(pts) {
    const cur = getShTier(pts);
    const cnt = cur.lv === 10 ? 10 : (cur.lv - 1);
    let orb = '';
    for(let i = 0; i < cnt; i++) {
        const ang = (360 / cnt) * i, t = SH_TIERS[i];
        orb += `<span style="position:absolute;top:50%;left:50%;width:8px;height:8px;margin:-4px;border-radius:50%;background:${t.c1};border:1px solid #ffd700;transform:rotate(${ang}deg) translate(18px);"></span>`;
    }
    return `<div style="position:relative;width:42px;height:42px;flex-shrink:0;display:flex;align-items:center;justify-content:center;">
        <div class="sh-orbit-ring" style="position:absolute;inset:0;">${orb}</div>
        <div style="width:22px;height:22px;border-radius:50%;background:radial-gradient(circle,#271f14,#090807);border:1.5px solid ${cur.c1};color:#ffd700;font-size:11px;font-weight:bold;display:flex;align-items:center;justify-content:center;box-shadow:0 0 8px ${cur.glow};z-index:2;">ش</div>
    </div>`;
}
